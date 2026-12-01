# -*- coding: utf-8 -*-
# task-27 v2a：碰撞 / 出界 / 护栏 + 1Hz 日志 col/off/lap/cp/state
# 目标文件：E:\6_harness\car-edc\f4_vcp_dash\Src\race_demo.c
import io

P = r'E:\6_harness\car-edc\f4_vcp_dash\Src\race_demo.c'
s = io.open(P, encoding='utf-8').read()


def rep(old, new):
    global s
    n = s.count(old)
    assert n == 1, 'count=%d for %r' % (n, old[:80])
    s = s.replace(old, new)


# 1) v2a 宏：插在 RACE_FRAME_MS 之后
rep(
"""#define RACE_FRAME_MS         30U         /* 渲染节流 ≈33fps 上限（实测受 SPI 带宽限制） */""",
"""#define RACE_FRAME_MS         30U         /* 渲染节流 ≈33fps 上限（实测受 SPI 带宽限制） */

/* ==== v2a：碰撞 / 出界 / 护栏 / 比赛状态（v2b 前的最小实现） =============== */
#define RACE_HIT_DIST_M        1.15f      /* 撞击判据：世界纵向间距 m */
#define RACE_HIT_LANE          0.55f      /* 撞击判据：横向偏移（路宽单位） */
#define RACE_HIT_COOL_MS       600U       /* 撞击日志/减速冷却，防连发 */
#define RACE_HIT_SPEED_MUL     0.68f      /* 撞车后速度保留 68%（-32%） */
#define RACE_WALL_COOL_MS      500U
#define RACE_WALL_SPEED_MUL    0.72f
#define RACE_OFF_LIMIT_MS      2000U      /* 连续出界 >2s 触发一次惩罚 */
#define RACE_OFF_MAX_MS        30.0f      /* 草地限速 108km/h */
#define RACE_OFF_DRAG_MS2      4.5f       /* 草地额外阻力 */
#define RACE_OFF_GRIP          0.55f      /* 草地抓地/加速折减 */
#define RACE_OFF_PEN_MUL       0.85f      /* 出界惩罚减速 */
#define RACE_OFF_PULL_MS       800U       /* 惩罚回正拉拽时长（渐变不瞬移） */
#define RACE_ST_MENU           0U         /* v2b 状态机预留：MENU/COUNTDOWN/RACE/FINISH */
#define RACE_ST_COUNTDOWN      1U
#define RACE_ST_RACE           2U
#define RACE_ST_FINISH         3U""")

# 2) v2a 状态：插在 HUD 值之后
rep(
"""static uint16_t s_hud_rpm;""",
"""static uint16_t s_hud_rpm;

/* v2a：碰撞 / 出界 / 抖动 / 比赛状态 */
static uint32_t s_hit_n;            /* 撞击次数 */
static uint32_t s_wall_n;           /* 护栏碰撞次数 */
static uint32_t s_off_n;            /* 出界次数（每次进入草地 +1） */
static uint32_t s_hit_last_ms;
static uint32_t s_wall_last_ms;
static uint32_t s_off_t0;           /* 本次出界起始时刻 */
static uint32_t s_off_ms;           /* 连续出界时长 */
static uint32_t s_pen_pull_ms;      /* 回正拉拽剩余 ms */
static uint8_t  s_off;              /* 1=当前在草地 */
static uint8_t  s_off_pen_done;     /* 本次出界已触发惩罚 */
static uint32_t s_shake_ms;         /* 屏幕/转向抖动剩余 ms */
static int16_t  s_view_dx;          /* 世界层水平抖动偏移 px（座舱不动） */
static uint16_t s_dust_seed;        /* 尘土粒子 LFSR 种子 */
static uint8_t  s_state;            /* v2b 状态机占位：本版恒 RACE */
static uint16_t s_lap;              /* v2b 前占位 0 */
static uint16_t s_cp;               /* v2b 前占位 0 */""")

# 3) 尘土配色：插在 C_SPEEDLINE 之后
rep(
"""static const uint16_t C_SPEEDLINE = C(0xE8E8F0);   /* 高速近场速度线 */""",
"""static const uint16_t C_SPEEDLINE = C(0xE8E8F0);   /* 高速近场速度线 */
static const uint16_t C_DUST      = C(0x8A7048);   /* v2a：出界尘土粒子 */
static const uint16_t C_DUST2     = C(0xC0A26A);   /* v2a：尘土亮斑 */""")

# 4) 5x7 大写字母表 + hud_text5：插在 hud_rect 之后
rep(
"""static void hud_rect(int y0, int rows, int x, int y, int w, int h, uint16_t col)
{
    int i;
    for (i = 0; i < h; i++) hud_span(y0, rows, x, y + i, w, col);
}""",
"""static void hud_rect(int y0, int rows, int x, int y, int w, int h, uint16_t col)
{
    int i;
    for (i = 0; i < h; i++) hud_span(y0, rows, x, y + i, w, col);
}

/* v2a：HUD 英文 5x7（OFF TRACK 提示）；只收本版需要的字母 */
static const uint8_t FONT5X7_UP[8][7] = {
    { 0x0E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E },  /* O */
    { 0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x10 },  /* F */
    { 0x1F, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04 },  /* T */
    { 0x1E, 0x11, 0x11, 0x1E, 0x14, 0x12, 0x11 },  /* R */
    { 0x0E, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11 },  /* A */
    { 0x0E, 0x11, 0x10, 0x10, 0x10, 0x11, 0x0E },  /* C */
    { 0x11, 0x12, 0x14, 0x18, 0x14, 0x12, 0x11 },  /* K */
    { 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00 },  /* space */
};

static int font5x7_up_index(char ch)
{
    switch (ch) {
    case 'O': return 0;
    case 'F': return 1;
    case 'T': return 2;
    case 'R': return 3;
    case 'A': return 4;
    case 'C': return 5;
    case 'K': return 6;
    default:  return 7;
    }
}

static void hud_text5(int y0, int rows, int x, int ytop, int scale,
                      const char *txt, uint16_t col)
{
    while (*txt != '\\0') {
        int ci = font5x7_up_index(*txt);
        int fr, sc, bc;
        for (fr = 0; fr < 7; fr++) {
            uint8_t bits = FONT5X7_UP[ci][fr];
            for (sc = 0; sc < scale; sc++) {
                int y = ytop + fr * scale + sc;
                for (bc = 0; bc < 5; bc++) {
                    if ((bits & (1U << (4 - bc))) != 0U) {
                        hud_span(y0, rows, x + bc * scale, y, scale, col);
                    }
                }
            }
        }
        x += 6 * scale;
        txt++;
    }
}""")

# 5) race_prep_rows：道路中心加世界抖动
rep(
"""        int   center = 160 + (int)off;""",
"""        int   center = 160 + (int)off + (int)s_view_dx;""")

# 6) AI 车碰撞逻辑（替换 v1b 的追尾块）
rep(
"""        /* 追尾：同车道且太近 -> 减速并把前车推远一点 */
        if ((s_cars[i].dist < 0.90f) && (lane_d < 0.45f)) {
            s_speed_ms *= 0.60f;
            s_cars[i].dist = 1.7f;
        }
        if (s_cars[i].dist < 0.60f) {
            s_cars[i].dist = 1.7f + 0.35f * (float)(i % 3);
        }""",
"""        /* v2a：碰撞 = 世界纵向间距 + 横向偏移；玩家减速/抖动 + AI 让位加速分离 */
        if ((s_cars[i].dist < RACE_HIT_DIST_M) && (lane_d < RACE_HIT_LANE)) {
            uint32_t hnow = HAL_GetTick();
            if ((uint32_t)(hnow - s_hit_last_ms) >= RACE_HIT_COOL_MS) {
                s_hit_last_ms = hnow;
                s_hit_n++;
                s_speed_ms *= RACE_HIT_SPEED_MUL;
                s_shake_ms = 280U;
                usb_printf("[RACE] hit car=%u gap=%u lane=%d spd=%u\\r\\n",
                           (unsigned)i, (unsigned)s_cars[i].dist,
                           (int)((s_cars[i].lane - s_car_x) * 100.0f),
                           (unsigned)(s_speed_ms * 3.6f + 0.5f));
            }
            /* AI 让位：向远离玩家的一侧变道并加速分离（无论冷却，避免重叠） */
            s_cars[i].lane += (s_cars[i].lane >= s_car_x) ? 0.28f : -0.28f;
            if (s_cars[i].lane > 0.70f) s_cars[i].lane = 0.70f;
            if (s_cars[i].lane < -0.70f) s_cars[i].lane = -0.70f;
            s_cars[i].speed += 2.0f;
            if (s_cars[i].speed > 26.0f) s_cars[i].speed = 26.0f;
            s_cars[i].dist = RACE_HIT_DIST_M + 0.25f + 0.10f * (float)i;
        }
        if (s_cars[i].dist < 0.60f) {
            s_cars[i].dist = 1.7f + 0.35f * (float)(i % 3);
        }""")

# 7) AI 车投影：加世界抖动
rep(
"""            xc = 160.0f + off + s_cars[i].lane * hw;""",
"""            xc = 160.0f + off + s_cars[i].lane * hw + (float)s_view_dx;""")

# 8) race_update：油门抓地折减 + 横向抓地折减
rep(
"""    if (thr != 0U) acc += RACE_ACCEL_MS2;""",
"""    if (thr != 0U) acc += RACE_ACCEL_MS2 * ((s_off != 0U) ? RACE_OFF_GRIP : 1.0f);""")

rep(
"""    s_car_x += (s_steer_s / 180.0f) * (s_speed_ms / 18.0f) * 1.10f * dt;""",
"""    s_car_x += (s_steer_s / 180.0f) * (s_speed_ms / 18.0f) * 1.10f * dt *
               ((s_off != 0U) ? RACE_OFF_GRIP : 1.0f);""")

# 9) 替换“出路面减速”为 v2a 出界/护栏/惩罚/抖动逻辑
rep(
"""    /* 出路面减速 */
    if (fabsf(s_car_x) > 1.0f) {
        s_speed_ms -= 3.5f * dt;
        if (s_speed_ms < 0.0f) s_speed_ms = 0.0f;
    }""",
"""    /* ---- v2a：护栏碰撞（到外侧极限即撞栏，反弹回内侧） ------------------ */
    if (fabsf(s_car_x) >= (RACE_CAR_HALF_LIMIT - 0.001f)) {
        uint32_t tnow = HAL_GetTick();
        if ((uint32_t)(tnow - s_wall_last_ms) >= RACE_WALL_COOL_MS) {
            s_wall_last_ms = tnow;
            s_wall_n++;
            s_speed_ms *= RACE_WALL_SPEED_MUL;
            s_car_x = (s_car_x > 0.0f) ? (RACE_CAR_HALF_LIMIT - 0.30f)
                                       : -(RACE_CAR_HALF_LIMIT - 0.30f);
            s_shake_ms = 240U;
            usb_printf("[RACE] wall side=%d spd=%u\\r\\n",
                       (s_car_x > 0.0f) ? 1 : -1,
                       (unsigned)(s_speed_ms * 3.6f + 0.5f));
        }
    }

    /* ---- v2a：出界（草地）判定：阻力/限速/抖动/惩罚 ------------------------ */
    if (fabsf(s_car_x) > 1.0f) {
        uint32_t tnow = HAL_GetTick();
        if (s_off == 0U) {
            s_off = 1U;
            s_off_t0 = tnow;
            s_off_pen_done = 0U;
            s_off_n++;
        }
        s_off_ms = (uint32_t)(tnow - s_off_t0);
        s_speed_ms -= RACE_OFF_DRAG_MS2 * dt;
        if (s_speed_ms > RACE_OFF_MAX_MS) {
            s_speed_ms -= 8.0f * dt;
            if (s_speed_ms < RACE_OFF_MAX_MS) s_speed_ms = RACE_OFF_MAX_MS;
        }
        if (s_speed_ms < 0.0f) s_speed_ms = 0.0f;
        if ((s_off_ms > RACE_OFF_LIMIT_MS) && (s_off_pen_done == 0U)) {
            s_off_pen_done = 1U;
            s_speed_ms *= RACE_OFF_PEN_MUL;
            s_pen_pull_ms = RACE_OFF_PULL_MS;
            s_shake_ms = 320U;
            usb_printf("[RACE] offpen t=%lums spd=%u\\r\\n",
                       (unsigned long)s_off_ms,
                       (unsigned)(s_speed_ms * 3.6f + 0.5f));
        }
    } else {
        s_off = 0U;
        s_off_ms = 0U;
        s_off_pen_done = 0U;
    }

    /* 惩罚回正：限速拉拽（渐变，不瞬移） */
    if (s_pen_pull_ms > 0U) {
        uint32_t pd = (uint32_t)(dt * 1000.0f);
        if (pd > s_pen_pull_ms) pd = s_pen_pull_ms;
        s_pen_pull_ms -= pd;
        s_car_x += ((s_car_x > 0.0f) ? -1.0f : 1.0f) * 0.9f * dt;
    }

    /* 屏幕/转向抖动（世界层偏移，座舱保持稳定） */
    if (s_shake_ms > 0U) {
        uint32_t sd = (uint32_t)(dt * 1000.0f);
        if (sd > s_shake_ms) sd = s_shake_ms;
        s_shake_ms -= sd;
        {
            int amp = 1 + (int)(s_shake_ms / 90U);
            if (amp > 5) amp = 5;
            s_view_dx = (int)(sinf((float)HAL_GetTick() * 0.07f) * (float)amp);
        }
    } else {
        s_view_dx = 0;
    }""")

# 10) 参照物投影：加世界抖动
rep(
"""    center = 160 + (int)(s_curve * 90.0f * (1.0f - t) * (1.0f - t) + 0.5f);""",
"""    center = 160 + (int)(s_curve * 90.0f * (1.0f - t) * (1.0f - t) + 0.5f) + (int)s_view_dx;""")

# 11) 渲染：道路区加尘土 + OFF TRACK 提示（在 A 柱之后，属于 HUD 层）
rep(
"""        if ((y0 + rows) > HORIZON) {
            race_speed_lines_draw(y0, rows);
            race_cars_overlay(y0, rows);
            race_apillar_road(y0, rows);
        }""",
"""        if ((y0 + rows) > HORIZON) {
            race_speed_lines_draw(y0, rows);
            race_cars_overlay(y0, rows);
            race_apillar_road(y0, rows);
            if (s_off != 0U) {
                race_dust_draw(y0, rows);
                race_offtrack_hud(y0, rows);
            }
        }""")

# 12) 尘土 + OFF TRACK 辅助函数：插在 race_render_band_dynamic 之前
rep(
"""/* ==== v1d：一帧横带渲染（只填 s_strip，不推屏） ============================ */""",
"""/* v2a：出界尘土粒子（HUD 层，位置由 LFSR 决定，近场散点） */
static void race_dust_draw(int y0, int rows)
{
    uint16_t sd = s_dust_seed;
    int i;

    for (i = 0; i < 18; i++) {
        int x, y, w;
        sd ^= (uint16_t)(sd << 7);
        sd ^= (uint16_t)(sd >> 9);
        sd ^= (uint16_t)(sd << 8);
        if (sd == 0U) sd = 0xACE1U;
        x = 20 + (int)(sd % 280U);
        sd ^= (uint16_t)(sd << 7);
        sd ^= (uint16_t)(sd >> 9);
        sd ^= (uint16_t)(sd << 8);
        y = HORIZON + 34 + (int)(sd % (uint32_t)(ROAD_BOTTOM - HORIZON - 34));
        w = ((i % 3) == 0) ? 2 : 1;
        hud_span(y0, rows, x, y, w, ((i & 1) != 0) ? C_DUST2 : C_DUST);
    }
    s_dust_seed = sd;
}

/* v2a：出界时 HUD 闪烁 "OFF TRACK"（2.5Hz，红色 5x7） */
static void race_offtrack_hud(int y0, int rows)
{
    if (((HAL_GetTick() / 200U) & 1U) != 0U) return;
    hud_text5(y0, rows, 133, 68, 1, "OFF TRACK", C_LED_RED);
}

/* ==== v1d：一帧横带渲染（只填 s_strip，不推屏） ============================ */""")

# 13) Race_Init：重置 v2a 状态
rep(
"""    s_curve = 0.0f;
    s_car_respawn = 0U;""",
"""    s_curve = 0.0f;
    s_car_respawn = 0U;

    /* v2a：碰撞/出界/抖动状态复位 */
    s_hit_n = 0U;
    s_wall_n = 0U;
    s_off_n = 0U;
    s_hit_last_ms = 0U;
    s_wall_last_ms = 0U;
    s_off = 0U;
    s_off_ms = 0U;
    s_off_t0 = 0U;
    s_off_pen_done = 0U;
    s_pen_pull_ms = 0U;
    s_shake_ms = 0U;
    s_view_dx = 0;
    s_dust_seed = 0xACE1U;
    s_state = RACE_ST_RACE;   /* v2b 前占位：直接处于比赛状态 */
    s_lap = 0U;
    s_cp = 0U;""")

# 14) 1Hz 日志：补 col/off/lap/cp/state
rep(
"""        usb_printf("[RACE] fps=%lu min=%lu draw_us=%lu spi_us=%lu wait_us=%lu bands=%lu px=%lu spi_err=%lu dma=%u presc=%u spd=%u gear=%u thr=%u brk=%u enc=%d steer=%d auto=%u\\r\\n",""",
"""        usb_printf("[RACE] fps=%lu min=%lu draw_us=%lu spi_us=%lu wait_us=%lu bands=%lu px=%lu spi_err=%lu dma=%u presc=%u spd=%u gear=%u thr=%u brk=%u enc=%d steer=%d auto=%u col=%lu off=%lu lap=%u cp=%u state=%u\\r\\n",""")

rep(
"""                   (unsigned)s_brk_held, (int)s_enc_steps, (int)s_hud_steer,
                   (unsigned)s_auto);""",
"""                   (unsigned)s_brk_held, (int)s_enc_steps, (int)s_hud_steer,
                   (unsigned)s_auto, (unsigned long)s_hit_n, (unsigned long)s_off_n,
                   (unsigned)s_lap, (unsigned)s_cp, (unsigned)s_state);""")

io.open(P, 'w', encoding='utf-8', newline='').write(s)
print('patched v2a OK, bytes=%d' % len(s))
