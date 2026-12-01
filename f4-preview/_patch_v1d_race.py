# _patch_v1d_race.py -- task-21 v1d: 帧率优化(静态仪表缓存/span 道路) + DWT 性能日志 + 路边参照物
# 只改 Src/race_demo.c（RACE_DEMO 专用），默认构建不受影响。
import io, sys

P = r'E:\6_harness\car-edc\f4_vcp_dash\Src\race_demo.c'
s = io.open(P, encoding='utf-8').read()
orig = s

def rep(old, new, cnt=1):
    global s
    n = s.count(old)
    if n != cnt:
        raise SystemExit('patch anchor count %d != %d for: %r' % (n, cnt, old[:80]))
    s = s.replace(old, new)

# ---------- A. 新宏 ----------
rep('#define TITLE_MS      1000U\n',
'''#define TITLE_MS      1000U

/* ---- v1d：帧率优化 / 性能统计 ---------------------------------------------- */
#define RACE_BOTTOM_ROWS   (RH - ROAD_BOTTOM)             /* 54 行仪表台静态区 */
#define RACE_CL_X0         28
#define RACE_CL_X1         291
#define RACE_CL_W          (RACE_CL_X1 - RACE_CL_X0 + 1)  /* 264 */
#define RACE_CL_Y0         122
#define RACE_CL_Y1         171
#define RACE_CL_H          (RACE_CL_Y1 - RACE_CL_Y0 + 1)  /* 50 */
#define RACE_OBJ_MAX       16
#define RACE_POLE_SPACING  32.0f
#define RACE_POST_SPACING  15.0f
#define RACE_BUSH_SPACING  26.0f
#define RACE_GUARD_SPACING 34.0f
#define RACE_SEAM_SPACING  20.0f
#define RACE_SPEEDLINE_KMH 120.0f
''')

# ---------- B. 新配色 ----------
rep('static const uint16_t C_WHEEL_HI  = C(0x282A34);   /* 方向盘内高光 (40,42,52) */\n',
'''static const uint16_t C_WHEEL_HI  = C(0x282A34);   /* 方向盘内高光 (40,42,52) */

/* v1d：路边参照物 / 路面接缝 / 速度线 */
static const uint16_t C_POLE      = C(0x2A2C33);   /* 电线杆柱身 */
static const uint16_t C_POST      = C(0xD8D4C8);   /* 反光柱白段 */
static const uint16_t C_POST_RED  = C(0xC23A32);   /* 反光柱红段 */
static const uint16_t C_BUSH      = C(0x2C3626);   /* 灌木 */
static const uint16_t C_GUARD     = C(0x575C63);   /* 护栏/杆顶横担 */
static const uint16_t C_SEAM      = C(0x3E3E48);   /* 路面横向接缝 */
static const uint16_t C_SPEEDLINE = C(0xE8E8F0);   /* 高速近场速度线 */
''')

# ---------- C. 新状态 ----------
rep('''/* 8 行横带缓冲：320*8 像素，已做 CSW */
static uint16_t s_strip[RW * BAND_H];
''',
'''/* 8 行横带缓冲：320*8 像素，已做 CSW */
static uint16_t s_strip[RW * BAND_H];

/* v1d：仪表台静态区缓存（y=118..171 全宽）。每帧 memcpy 回填，避免重画座舱/圆表 */
static uint16_t s_bottom_bg[RACE_BOTTOM_ROWS][RW];

/* v1d：路边参照物（世界坐标滚动，环形复用，<= RACE_OBJ_MAX 个） */
enum { OBJ_POLE = 0, OBJ_POST, OBJ_BUSH, OBJ_SEAM, OBJ_GUARD };
typedef struct {
    uint8_t type;
    uint8_t side;      /* 0=左 1=右 */
    float   dist;      /* 前方距离 m */
} road_obj_t;
static road_obj_t s_objs[RACE_OBJ_MAX];
static uint8_t    s_obj_n;

/* v1d：性能统计（DWT） */
static uint8_t  s_spi_ok;          /* 最后一次 HAL_SPI_Init 返回值 */
static uint32_t s_prof_cnt;        /* 动态帧序号（前 3 帧打剖析） */
static uint32_t s_prof_frames;     /* 本秒帧数 */
static uint32_t s_prof_draw_cyc;   /* 本秒累计绘制周期 */
static uint32_t s_prof_spi_cyc;    /* 本秒累计 SPI 周期 */
static uint32_t s_prof_px;         /* 本秒累计写入像素 */
static uint32_t s_prof_bands;      /* 本秒累计横带数 */
static uint32_t s_prof_err;        /* 本秒 SPI 错误码次数 */
static uint32_t s_prof_max_ms;     /* 本秒最大帧间隔 ms（算 min fps） */
''')

# ---------- D. spi_ok ----------
rep('''    if (HAL_SPI_Init(&hspi3) != HAL_OK) {
        Error_Handler();
    }
''',
'''    s_spi_ok = (uint8_t)HAL_SPI_Init(&hspi3);
    if (s_spi_ok != (uint8_t)HAL_OK) {
        Error_Handler();
    }
''')

# ---------- E. 新函数（插在 race_draw_band 之前） ----------
NEW = r'''
/* ==== v1d：性能统计 ======================================================== */
static void race_prof_init(void)
{
    CoreDebug->DEMCR |= CoreDebug_DEMCR_TRCENA_Msk;
    DWT->CYCCNT = 0U;
    DWT->CTRL |= DWT_CTRL_CYCCNTENA_Msk;
}

static uint32_t race_cyc_to_us(uint32_t cyc)
{
    return (uint32_t)(((uint64_t)cyc * 1000000ULL) / (uint64_t)SystemCoreClock);
}

/* ==== v1d：道路行 span 填充（替代逐像素判定） ============================== */
static void race_fill_span(uint16_t *dst, int x0, int x1, uint16_t col)
{
    int x;
    if (x0 < 0) x0 = 0;
    if (x1 > RW - 1) x1 = RW - 1;
    for (x = x0; x <= x1; x++) dst[x] = col;
}

static void race_road_row_fast(int y, uint16_t *dst)
{
    int i = y - HORIZON;
    int center = (int)s_row_center[i];
    int halfw  = (int)s_row_halfw[i];
    int hw2    = halfw + 4;
    uint16_t roadc  = s_row_road[i];
    uint16_t grassc = s_row_grass[i];
    uint16_t shc    = s_row_shoulder[i];
    uint8_t  dash   = s_row_dash[i];
    int x;

    for (x = 0; x < RW; x++) dst[x] = grassc;                         /* 草地打底 */
    race_fill_span(dst, center - hw2, center - halfw - 1, shc);        /* 左路肩 */
    race_fill_span(dst, center + halfw + 1, center + hw2, shc);        /* 右路肩 */
    race_fill_span(dst, center - halfw, center - halfw + 1, C_LINE);   /* 左边线 */
    race_fill_span(dst, center + halfw - 1, center + halfw, C_LINE);   /* 右边线 */
    race_fill_span(dst, center - halfw + 2, center + halfw - 2, roadc);/* 沥青 */
    if (dash != 0U) race_fill_span(dst, center - 1, center + 1, C_LINE);/* 中央虚线 3px */
}

/* A 柱叠加（道路行）：动态区不再调用 cockpit_render，这里只补两侧 A 柱 */
static void race_apillar_road(int y0, int rows)
{
    int y;
    for (y = y0; (y < y0 + rows) && (y < ROAD_BOTTOM); y++) {
        int e = 26 - (13 * y) / ROAD_BOTTOM;
        hud_rect(y0, rows, 0, y, e, 1, C_APILLAR);
        hud_span(y0, rows, e, y, 1, C_APILLAR_H);
        hud_rect(y0, rows, RW - e, y, e, 1, C_APILLAR);
        hud_span(y0, rows, RW - 1 - e, y, 1, C_APILLAR_H);
    }
}

/* ==== v1d：路边参照物（世界坐标滚动 -> 屏幕投影，近大远小） ================ */
static void race_obj_add(uint8_t type, uint8_t side, float dist)
{
    if (s_obj_n >= RACE_OBJ_MAX) return;
    s_objs[s_obj_n].type = type;
    s_objs[s_obj_n].side = side;
    s_objs[s_obj_n].dist = dist;
    s_obj_n++;
}

static void race_objs_init(void)
{
    s_obj_n = 0U;
    /* 电线杆：约 32m 一循环，左右交替 */
    race_obj_add(OBJ_POLE, 0U, 6.0f);
    race_obj_add(OBJ_POLE, 1U, 22.0f);
    /* 白红反光柱：15m 间距，两侧 */
    race_obj_add(OBJ_POST, 0U, 2.0f);
    race_obj_add(OBJ_POST, 1U, 5.0f);
    race_obj_add(OBJ_POST, 0U, 17.0f);
    race_obj_add(OBJ_POST, 1U, 20.0f);
    race_obj_add(OBJ_POST, 0U, 32.0f);
    race_obj_add(OBJ_POST, 1U, 35.0f);
    /* 灌木 / 护栏：低频 */
    race_obj_add(OBJ_BUSH, 0U, 12.0f);
    race_obj_add(OBJ_BUSH, 1U, 29.0f);
    race_obj_add(OBJ_GUARD, 0U, 18.0f);
    race_obj_add(OBJ_GUARD, 1U, 38.0f);
    /* 路面横向接缝：20m 一道 */
    race_obj_add(OBJ_SEAM, 0U, 8.0f);
    race_obj_add(OBJ_SEAM, 0U, 28.0f);
}

static void race_objs_update(float dt, float v)
{
    uint8_t i;
    float adv = v * dt;
    for (i = 0U; i < s_obj_n; i++) {
        road_obj_t *o = &s_objs[i];
        o->dist -= adv;
        if (o->dist < 0.4f) {
            switch (o->type) {
            case OBJ_POLE:  o->dist += RACE_POLE_SPACING;  o->side ^= 1U; break;
            case OBJ_POST:  o->dist += RACE_POST_SPACING;  o->side ^= 1U; break;
            case OBJ_BUSH:  o->dist += RACE_BUSH_SPACING;  o->side ^= 1U; break;
            case OBJ_GUARD: o->dist += RACE_GUARD_SPACING; o->side ^= 1U; break;
            default:        o->dist += RACE_SEAM_SPACING;  break;
            }
        }
    }
}

static void race_obj_draw_one(int y0, int rows, const road_obj_t *o)
{
    float d = o->dist;
    float t, hw;
    int yb, center, xb, w, h, k;

    if ((d < 0.35f) || (d > 46.0f)) return;
    t = 1.0f / (0.60f * d + 0.90f);
    if (t > 0.95f) t = 0.95f;
    yb = HORIZON + (int)(PERS_ROWS * t + 0.5f);
    if (yb < HORIZON) yb = HORIZON;
    if (yb > ROAD_BOTTOM - 1) yb = ROAD_BOTTOM - 1;
    hw = 6.0f + 119.0f * t * sqrtf(t);
    center = 160 + (int)(s_curve * 90.0f * (1.0f - t) * (1.0f - t) + 0.5f);
    xb = center + ((o->side != 0U) ? (int)(hw * 1.06f + 0.5f) : -(int)(hw * 1.06f + 0.5f));

    switch (o->type) {
    case OBJ_POLE:
        h = (int)(44.0f * t + 0.5f);
        if (h < 2) h = 2;
        w = (int)(2.0f * t + 1.0f);
        if (w < 1) w = 1;
        for (k = yb - h; k <= yb; k++) {
            if (k < HORIZON) break;
            hud_span(y0, rows, xb, k, w, C_POLE);
        }
        hud_span(y0, rows, xb, yb - h, w + 1, C_GUARD);   /* 杆顶横担 */
        break;
    case OBJ_POST:
        h = (int)(18.0f * t + 0.5f);
        if (h < 2) h = 2;
        w = (t > 0.22f) ? 2 : 1;
        for (k = yb - h; k <= yb; k++) {
            if (k < HORIZON) break;
            hud_span(y0, rows, xb, k, w, C_POST);
        }
        hud_span(y0, rows, xb, yb - h + 1, w, C_POST_RED); /* 红色反光段 */
        break;
    case OBJ_BUSH:
        h = (int)(12.0f * t + 1.0f);
        w = (int)(10.0f * t + 2.0f);
        for (k = 0; k < h; k++) {
            int yy = yb - h + 1 + k;
            int ww = w - (k % 3) * (w / 4);
            if (yy < HORIZON) continue;
            hud_span(y0, rows, xb - ww / 2, yy, ww, C_BUSH);
        }
        break;
    case OBJ_GUARD:
        h = (int)(9.0f * t + 1.0f);
        if (h < 1) h = 1;
        w = (int)(hw * 0.85f + 3.0f);
        {
            int gx0, gx1;
            if (o->side != 0U) { gx0 = center + (int)(hw * 0.90f); gx1 = gx0 + w; }
            else               { gx1 = center - (int)(hw * 0.90f); gx0 = gx1 - w; }
            hud_span(y0, rows, gx0, yb - h, gx1 - gx0, C_GUARD);
            hud_span(y0, rows, gx0, yb - h + 1, gx1 - gx0, C_GUARD);
        }
        break;
    default: /* OBJ_SEAM：路面横向接缝 */
        {
            int halfw = (int)s_row_halfw[yb - HORIZON];
            int x0 = center - halfw + 2;
            int x1 = center + halfw - 2;
            if (x1 > x0) hud_span(y0, rows, x0, yb, x1 - x0, C_SEAM);
        }
        break;
    }
}

static void race_objs_draw(int y0, int rows)
{
    uint8_t i;
    for (i = 0U; i < s_obj_n; i++) race_obj_draw_one(y0, rows, &s_objs[i]);
}

/* 高速近场速度线（>120km/h，左右边缘白色短线） */
static void race_speed_lines_draw(int y0, int rows)
{
    int i;
    if (s_hud_speed < RACE_SPEEDLINE_KMH) return;
    for (i = 0; i < 6; i++) {
        float ph = s_dist_m * 6.0f + (float)i * 11.7f;
        int y = 88 + (int)fmodf(ph * 3.1f, 26.0f);
        int len = 10 + (int)fmodf(ph * 5.3f, 12.0f);
        if ((i & 1) == 0) {
            int x = 2 + (int)fmodf(ph * 7.0f, 30.0f);
            hud_span(y0, rows, x, y, len, C_SPEEDLINE);
        } else {
            int x = RW - 2 - (int)fmodf(ph * 7.0f, 30.0f) - len;
            hud_span(y0, rows, x, y, len, C_SPEEDLINE);
        }
    }
}

/* ==== v1d：仪表拆分（静态进缓存 / 动态每帧重画） =========================== */
static void race_cluster_static(int y0, int rows)
{
    int i, t;
    const int cx = 86, cy = 144;
    const float d2r = 0.0174532925f;

    /* 白弧：屏幕角 237..120（经顶部扫过），半径 21..22；红区弧在左下 177..210 */
    for (i = 0; i < 360; i++) {
        int a = i;
        int is_white = ((a >= 237) || (a <= 120)) ? 1 : 0;
        int is_red = ((a >= 177) && (a <= 210)) ? 1 : 0;
        float af;
        if ((is_white == 0) && (is_red == 0)) continue;
        af = (float)a * d2r;
        for (t = 21; t <= 22; t++) {
            int px = cx + (int)((float)t * sinf(af));
            int py = cy - (int)((float)t * cosf(af));
            ck_span(y0, rows, px, py, 2, (is_white != 0) ? C_TACH_WHITE : C_TACH_RED);
        }
    }

    /* 13 个刻度：屏幕角 237+20i，半径 14..20，后 4 个红 */
    for (i = 0; i < 13; i++) {
        float a = (237.0f + 20.0f * (float)i) * d2r;
        float sx = sinf(a), sy = -cosf(a);
        uint16_t col = (i >= 9) ? C_TICK_RED : C_TICK_DIM;
        for (t = 14; t <= 20; t++) {
            int px = cx + (int)((float)t * sx);
            int py = cy + (int)((float)t * sy);
            ck_span(y0, rows, px, py, 1, col);
        }
    }

    /* 表盘中央静态 "7"（7000 rpm 上限）+ RPM / km/h / GEAR 标签 */
    hud_digit(y0, rows, cx - 8, cy - 10, 2, 7U, C_TACH_WHITE);
    small_text(y0, rows, cx - 6, cy + 4, "RPM", C_LABEL);
    small_text(y0, rows, 124, 150, "km/h", C_LABEL);
    small_text(y0, rows, 248, 150, "GEAR", C_LABEL);
}

static void race_cluster_dynamic(int y0, int rows)
{
    int i, t;
    const int cx = 86, cy = 144;
    const float d2r = 0.0174532925f;

    /* 换挡灯 6 颗：x=186+9i, y=124..126（4x3） */
    for (i = 0; i < 6; i++) {
        uint16_t col = C_LED_OFF;
        int x = 186 + i * 9;
        int y;
        if (s_hud_rpm >= SHIFT_LED_RPM[i]) {
            col = (i < 2) ? C_LED_GREEN : ((i < 4) ? C_LED_AMBER : C_LED_RED);
        }
        for (y = 124; y <= 126; y++) ck_span(y0, rows, x, y, 4, col);
    }

    /* 指针（白）+ 中心圆点 */
    {
        float ang = (237.0f + 240.0f * ((float)s_hud_rpm / 7000.0f)) * d2r;
        float sx = sinf(ang), sy = -cosf(ang);
        for (t = 5; t <= 15; t++) {
            int px = cx + (int)((float)t * sx);
            int py = cy + (int)((float)t * sy);
            ck_span(y0, rows, px, py, 1, C_TACH_WHITE);
        }
        hud_span(y0, rows, cx - 1, cy - 1, 3, C_TACH_RING);
    }

    /* 车速 3 位大字 + 挡位大字 */
    hud_digits3(y0, rows, 120, 124, 3, (uint32_t)s_hud_speed, C_TACH_WHITE, 1);
    hud_digit(y0, rows, 250, 119, 3, s_hud_gear, C_TACH_WHITE);
}

/* ==== v1d：仪表台静态区缓存（开机构建一次） ================================ */
static void race_build_bottom_cache(void)
{
    int y0, r;
    for (y0 = ROAD_BOTTOM; y0 < RH; y0 += BAND_H) {
        int rows = ((y0 + BAND_H) <= RH) ? BAND_H : (RH - y0);
        for (r = 0; r < rows; r++) race_fill_dash_row(y0 + r, &s_strip[r * RW]);
        race_cockpit_render(y0, rows);
        race_cluster_static(y0, rows);
        race_wheel_render(y0, rows);
        for (r = 0; r < rows; r++) {
            memcpy(s_bottom_bg[y0 - ROAD_BOTTOM + r], &s_strip[r * RW], (size_t)RW * 2U);
        }
    }
}

/* ==== v1d：一帧横带渲染（只填 s_strip，不推屏） ============================ */
static void race_render_band_dynamic(int y0, int rows)
{
    int r;
    for (r = 0; r < rows; r++) {
        int y = y0 + r;
        uint16_t *dst = &s_strip[r * RW];
        if (y < HORIZON) race_draw_sky_row(y, dst);
        else if (y < ROAD_BOTTOM) race_road_row_fast(y, dst);
        else memcpy(dst, s_bottom_bg[y - ROAD_BOTTOM], (size_t)RW * 2U);
    }
    if ((y0 < ROAD_BOTTOM) && ((y0 + rows) > HORIZON)) {
        race_objs_draw(y0, rows);
        race_speed_lines_draw(y0, rows);
        race_cars_overlay(y0, rows);
        race_apillar_road(y0, rows);
    }
    if ((y0 + rows) > ROAD_BOTTOM) {
        race_cluster_dynamic(y0, rows);
    }
}

/* ==== v1d：一帧横带推屏（整宽或仪表屏窗口；返回字节数） ==================== */
static uint32_t race_flush_band(int y0, int rows, int x0, int x1)
{
    uint32_t bytes;
    int r;

    if ((x0 == 0) && (x1 == RW - 1)) {
        bytes = (uint32_t)RW * (uint32_t)rows * 2U;
        lcd_set_address(s_lcd, 0, (uint16_t)y0, (uint16_t)(RW - 1), (uint16_t)(y0 + rows - 1));
        lcd_write_bulk(s_lcd->io, (uint8_t *)s_strip, bytes);
    } else {
        bytes = 0U;
        for (r = 0; r < rows; r++) {
            int y = y0 + r;
            lcd_set_address(s_lcd, (uint16_t)x0, (uint16_t)y, (uint16_t)x1, (uint16_t)y);
            lcd_write_bulk(s_lcd->io, (uint8_t *)&s_strip[r * RW + x0],
                           (uint32_t)(x1 - x0 + 1) * 2U);
            bytes += (uint32_t)(x1 - x0 + 1) * 2U;
        }
    }
    if (hspi3.ErrorCode != HAL_SPI_ERROR_NONE) {
        hspi3.ErrorCode = HAL_SPI_ERROR_NONE;
        s_prof_err++;
    }
    return bytes;
}

'''

rep('static void race_draw_band(int y0, int rows)\n{',
    NEW + '/* 标题/扫表动画用：legacy 全绘一条带（座舱+圆表+方向盘每次都画，1s 内只用一次） */\nstatic void race_draw_band(int y0, int rows)\n{')

# ---------- F. Race_Init：初始化缓存/参照物/性能计数 ----------
rep('''    race_spi_fast_init();
    race_gpio_init();
    race_build_sky();
''',
'''    race_spi_fast_init();
    race_gpio_init();
    race_build_sky();

    /* v1d：性能计数器 / 路边参照物初始世界坐标 / 仪表台静态区缓存 */
    race_prof_init();
    race_objs_init();
    race_build_bottom_cache();
''')

# ---------- G. init 日志（A0 第 1 条） ----------
rep('''    usb_printf("[RACE] demo init spi=%s presc=%d frame_ms=%d auto=%u\\r\\n",
               s_spi_label, (int)RACE_SPI_PRESC, (int)RACE_FRAME_MS, (unsigned)s_auto);
''',
'''    usb_printf("[RACE] demo init spi=%s presc=%d frame_ms=%d auto=%u\\r\\n",
               s_spi_label, (int)RACE_SPI_PRESC, (int)RACE_FRAME_MS, (unsigned)s_auto);
    {
        extern uint32_t _ebss;
        uint32_t ram_used = (uint32_t)((uintptr_t)&_ebss - (uintptr_t)0x20000000U);
        usb_printf("[RACE] init presc=%u spi_ok=%d ram=%u\\r\\n",
                   (unsigned)RACE_SPI_PRESC, (int)s_spi_ok, (unsigned)ram_used);
    }
''')

# ---------- H. Race_Loop 动态帧：新渲染/推屏 + 性能累计 ----------
rep('''    {
        float dt = (float)(now - s_last_frame) * 0.001f;
        int y0;

        s_last_frame = now;
        if (dt > 0.10f) dt = 0.10f;

        race_update(dt);
        race_prep_rows();

        /* 只重画 y>=HORIZON 的动态区：108 行 = 14 条横带 */
        for (y0 = HORIZON; y0 < RH; y0 += BAND_H) {
            int rows = ((y0 + BAND_H) <= RH) ? BAND_H : (RH - y0);
            race_draw_band(y0, rows);
            race_poll_inputs();          /* 每条横带后补采一次输入 */
        }
        s_frame_cnt++;
    }
''',
'''    {
        float dt = (float)(now - s_last_frame) * 0.001f;
        uint32_t raw_ms = now - s_last_frame;
        uint32_t draw_cyc = 0U, spi_cyc = 0U, px = 0U, bands = 0U;
        int y0b;

        s_last_frame = now;
        if (dt > 0.10f) dt = 0.10f;

        race_update(dt);
        race_prep_rows();
        race_objs_update(dt, s_speed_ms);

        /* v1d：道路区整宽横带（y=64..117）+ 仪表屏窗口横带（y=118..171, x=28..291） */
        for (y0b = HORIZON; y0b < ROAD_BOTTOM; y0b += BAND_H) {
            int rows = ((y0b + BAND_H) <= ROAD_BOTTOM) ? BAND_H : (ROAD_BOTTOM - y0b);
            uint32_t t0;
            bands++;
            t0 = DWT->CYCCNT;
            race_render_band_dynamic(y0b, rows);
            draw_cyc += DWT->CYCCNT - t0;
            t0 = DWT->CYCCNT;
            px += race_flush_band(y0b, rows, 0, RW - 1) / 2U;
            spi_cyc += DWT->CYCCNT - t0;
            race_poll_inputs();
        }
        for (y0b = ROAD_BOTTOM; y0b < RH; y0b += BAND_H) {
            int rows = ((y0b + BAND_H) <= RH) ? BAND_H : (RH - y0b);
            uint32_t t0;
            bands++;
            t0 = DWT->CYCCNT;
            race_render_band_dynamic(y0b, rows);
            draw_cyc += DWT->CYCCNT - t0;
            t0 = DWT->CYCCNT;
            px += race_flush_band(y0b, rows, RACE_CL_X0, RACE_CL_X1) / 2U;
            spi_cyc += DWT->CYCCNT - t0;
            race_poll_inputs();
        }
        s_frame_cnt++;

        /* A0：累计本秒性能数据；上电后头 3 帧逐帧剖析 */
        s_prof_cnt++;
        s_prof_frames++;
        s_prof_draw_cyc += draw_cyc;
        s_prof_spi_cyc  += spi_cyc;
        s_prof_px       += px;
        s_prof_bands    += bands;
        if (raw_ms > s_prof_max_ms) s_prof_max_ms = raw_ms;
        if (s_prof_cnt <= 3U) {
            uint32_t du = race_cyc_to_us(draw_cyc);
            uint32_t su = race_cyc_to_us(spi_cyc);
            usb_printf("[RACE] prof f=%lu draw=%lu spi=%lu tot=%lu bands=%lu\\r\\n",
                       (unsigned long)s_prof_cnt, (unsigned long)du, (unsigned long)su,
                       (unsigned long)(du + su), (unsigned long)bands);
        }
    }
''')

# ---------- I. 1Hz 汇总日志（A0 第 3 条） ----------
rep('''    /* --- 1Hz 状态日志 --- */
    if ((uint32_t)(now - s_log_t0) >= 1000U) {
        uint32_t el = now - s_log_t0;
        uint32_t fps = (uint32_t)(((uint64_t)s_frame_cnt * 1000U) / (uint64_t)(el ? el : 1U));
        usb_printf("[RACE] fps=%lu spd=%u gear=%u thr=%u brk=%u enc=%d steer=%d auto=%u spi=%s\\r\\n",
                   (unsigned long)fps, (unsigned)s_hud_speed, (unsigned)s_hud_gear,
                   (unsigned)s_thr_held, (unsigned)s_brk_held, (int)s_enc_steps,
                   (int)s_hud_steer, (unsigned)s_auto, s_spi_label);
        s_frame_cnt = 0U;
        s_log_t0 = now;
    }
''',
'''    /* --- 1Hz 性能/状态汇总 --- */
    if ((uint32_t)(now - s_log_t0) >= 1000U) {
        uint32_t el = now - s_log_t0;
        uint32_t fps = (uint32_t)(((uint64_t)s_frame_cnt * 1000U) / (uint64_t)(el ? el : 1U));
        uint32_t frames = (s_prof_frames != 0U) ? s_prof_frames : 1U;
        uint32_t draw_us = (uint32_t)((uint64_t)race_cyc_to_us(s_prof_draw_cyc) / frames);
        uint32_t spi_us  = (uint32_t)((uint64_t)race_cyc_to_us(s_prof_spi_cyc) / frames);
        uint32_t bands   = s_prof_bands / frames;
        uint32_t px      = s_prof_px / frames;
        uint32_t minfps  = (s_prof_max_ms != 0U) ? (1000U / s_prof_max_ms) : fps;
        if (minfps > fps) minfps = fps;

        usb_printf("[RACE] fps=%lu min=%lu draw_us=%lu spi_us=%lu wait_us=%lu bands=%lu px=%lu spi_err=%lu presc=%u spd=%u gear=%u thr=%u brk=%u enc=%d steer=%d auto=%u\\r\\n",
                   (unsigned long)fps, (unsigned long)minfps, (unsigned long)draw_us,
                   (unsigned long)spi_us, 0UL, (unsigned long)bands, (unsigned long)px,
                   (unsigned long)s_prof_err, (unsigned)RACE_SPI_PRESC,
                   (unsigned)s_hud_speed, (unsigned)s_hud_gear, (unsigned)s_thr_held,
                   (unsigned)s_brk_held, (int)s_enc_steps, (int)s_hud_steer,
                   (unsigned)s_auto);
        s_frame_cnt = 0U;
        s_log_t0 = now;
        s_prof_frames = 0U;
        s_prof_draw_cyc = 0U;
        s_prof_spi_cyc = 0U;
        s_prof_px = 0U;
        s_prof_bands = 0U;
        s_prof_err = 0U;
        s_prof_max_ms = 0U;
    }
''')

io.open(P, 'w', encoding='utf-8', newline='').write(s)
print('patched %s: %d -> %d bytes' % (P, len(orig.encode('utf-8')), len(s.encode('utf-8'))))
