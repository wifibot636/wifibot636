/* dashboard.c -- 汽车仪表盘（STM32F411CEU6 + 1.47" 320x172 ST7789, SPI3）
 *
 * 显示：320x172 横屏（lcd_init_dev(..., LCD_ROTATE_90) 的逻辑坐标系）
 * 结构：
 *   1) 2.4KB 自定义字库/颜色常量
 *   2) 128x128 画布 + 基础绘图原语（像素/矩形/圆点/线/字符）
 *   3) 双圆表（速度表 / 转速表）几何预计算 + 表盘绘制 + 指针
 *   4) 脏矩形重绘（指针 bbox 并集、数字、挡位、油量、转向灯、警告灯、里程）
 *   5) 演示用车辆模型（2.0T I4 + 6MT）与 28s 循环脚本
 *
 * 说明：
 *   - 原工程的 lcd_fill 内部会做 RGB565 字节交换再 bulk 发送；
 *     画布这里统一存"已交换"的像素（CSW），最后用 lcd_write_bulk 原样发送，
 *     因此比逐像素 lcd_draw_point 快一个数量级以上。
 *   - 指针动画只重绘 union(旧指针 bbox, 新指针 bbox)，面积小，帧率高。
 */

#include "dashboard.h"
#include "rs_dash.h"
#include "lcd.h"
#include "usbd_cdc_if.h"
#include "encoder.h"
#include "lcd_port.h"
#include "main.h"
#include "board_config.h"   /* v3.0 双板配置：板型/输入映射/LED 极性/DFU 开关 */
#include "dfu.h"            /* USB-DFU 软跳系统 bootloader */
#if (BOARD_SELECT == BOARD_FORMAL)
#include "input_buttons.h"  /* 正式版 5 键输入（验证板构建不引用） */
#endif

#include <math.h>
#include <stdio.h>
#include <string.h>

/* ------------------------------------------------------------------ */
/* 常量                                                                */
/* ------------------------------------------------------------------ */
#define DASH_PERIOD_MS   40U        /* 25 fps */
#define DASH_PI          3.14159265f
#define D2R              (DASH_PI / 180.0f)

#define SCREEN_W         320
#define SCREEN_H         172

/* 本工程 lcd.h 里已经有 WHITE/BLACK/RED/... 宏；这里用独立前缀避免歧义 */
#define C_BG             0x0000u    /* 纯黑 */
#define C_RING           0x39E7u    /* 外圈灰 */
#define C_RING2          0x2104u    /* 暗灰（熄灯/装饰） */
#define C_TICK           0xFFFFu    /* 刻度白 */
#define C_LABEL          0xC618u    /* 数字银灰 */
#define C_NEEDLE         0xF800u    /* 指针红 */
#define C_RED            0xF800u    /* 红区/警告 */
#define C_YEL            0xFD20u    /* 转向灯琥珀 */
#define C_GRN            0x07E0u
#define C_GRAY           0x8410u
#define C_DIM            0x2104u
#define C_FUEL           0xFFFFu
#define C_WHITE          0xFFFFu

/* 两个圆表：cx=76 / 244，cy=92，外圈半径 58，扫描 240°（-120°..+120°） */
#define G1_CX            76
#define G2_CX            244
#define G_CY             92

#define R_OUT            58          /* 外圈弧半径 */
#define R_RING           58
#define R_RING2          0
#define R_TICK_OUT       58
#define R_TICK_MAJ       51
#define R_TICK_MIN       53
#define R_LABEL          44
#define R_NDL_IN         20
#define R_NDL_OUT        56

#define MAX_TICK         32
#define MAX_LABEL        16

#define CV_MAX           (128 * 128)

#define CSW(c)  ((uint16_t)((((uint16_t)(c)) << 8) | (((uint16_t)(c)) >> 8)))

/* 表盘颜色变量：亮 = 行车状态，暗 = 熄火待机 */
static uint16_t s_c_ring, s_c_tick, s_c_label, s_c_red, s_c_ndl;

static void colors_bright(void)
{
    s_c_ring  = C_RING;
    s_c_tick  = C_TICK;
    s_c_label = C_LABEL;
    s_c_red   = C_RED;
    s_c_ndl   = C_WHITE;
}

static void colors_dim(void)
{
    s_c_ring  = 0x2104u;
    s_c_tick  = 0x2124u;
    s_c_label = 0x2965u;
    s_c_red   = 0x4000u;
    s_c_ndl   = 0x2945u;
}

/* ------------------------------------------------------------------ */
/* 画布：全局坐标 + 本地坐标                                           */
/* ------------------------------------------------------------------ */
typedef struct {
    int16_t gx, gy;
    int16_t w, h;
    uint16_t *p;
} canvas;

static uint16_t s_cvbuf[CV_MAX];

typedef struct {
    int16_t x, y, w, h;
} rect_t;

static int16_t imin16(int16_t a, int16_t b) { return (a < b) ? a : b; }
static int16_t imax16(int16_t a, int16_t b) { return (a > b) ? a : b; }

static rect_t rect_make(int16_t x, int16_t y, int16_t w, int16_t h)
{
    rect_t r;
    r.x = x; r.y = y; r.w = w; r.h = h;
    return r;
}

static rect_t rect_clamp(rect_t r, int16_t sw, int16_t sh)
{
    rect_t o = r;
    if (o.w <= 0 || o.h <= 0) {
        return rect_make(0, 0, 0, 0);
    }
    if (o.x < 0) { o.w += o.x; o.x = 0; }
    if (o.y < 0) { o.h += o.y; o.y = 0; }
    if (o.x + o.w > sw) { o.w = sw - o.x; }
    if (o.y + o.h > sh) { o.h = sh - o.y; }
    if (o.w <= 0 || o.h <= 0) {
        return rect_make(0, 0, 0, 0);
    }
    return o;
}

static rect_t rect_union(rect_t a, rect_t b)
{
    int16_t x1, y1, x2, y2;
    if (a.w <= 0 || a.h <= 0) return b;
    if (b.w <= 0 || b.h <= 0) return a;
    x1 = imin16(a.x, b.x);
    y1 = imin16(a.y, b.y);
    x2 = imax16((int16_t)(a.x + a.w), (int16_t)(b.x + b.w));
    y2 = imax16((int16_t)(a.y + a.h), (int16_t)(b.y + b.h));
    return rect_make(x1, y1, (int16_t)(x2 - x1), (int16_t)(y2 - y1));
}

static void cv_begin(canvas *cv, int16_t gx, int16_t gy, int16_t w, int16_t h, uint16_t bg)
{
    int32_t n, i;
    cv->gx = gx;
    cv->gy = gy;
    cv->w = w;
    cv->h = h;
    cv->p = s_cvbuf;
    if (w <= 0 || h <= 0 || (int32_t)w * (int32_t)h > CV_MAX) {
        cv->w = 0;
        cv->h = 0;
        return;
    }
    n = (int32_t)w * (int32_t)h;
    for (i = 0; i < n; i++) {
        s_cvbuf[i] = CSW(bg);
    }
}

static void cv_pix(canvas *cv, int16_t x, int16_t y, uint16_t csw)
{
    if (!cv->p || x < 0 || y < 0 || x >= cv->w || y >= cv->h) return;
    cv->p[(int32_t)y * cv->w + x] = csw;
}

static void cv_span(canvas *cv, int16_t y, int16_t x0, int16_t x1, uint16_t csw)
{
    uint16_t *row;
    int16_t x;
    if (!cv->p || y < 0 || y >= cv->h) return;
    if (x0 < 0) x0 = 0;
    if (x1 >= cv->w) x1 = cv->w - 1;
    if (x0 > x1) return;
    row = cv->p + (int32_t)y * cv->w;
    for (x = x0; x <= x1; x++) {
        row[x] = csw;
    }
}

static void cv_rect(canvas *cv, int16_t x, int16_t y, int16_t w, int16_t h, uint16_t csw)
{
    int16_t i;
    for (i = 0; i < h; i++) {
        cv_span(cv, (int16_t)(y + i), x, (int16_t)(x + w - 1), csw);
    }
}

static void cv_disc(canvas *cv, int16_t cx, int16_t cy, int16_t r, uint16_t csw)
{
    int16_t dy, dx;
    if (!cv->p) return;
    if (r <= 0) {
        cv_pix(cv, cx, cy, csw);
        return;
    }
    for (dy = -r; dy <= r; dy++) {
        dx = (int16_t)(sqrtf((float)(r * r - dy * dy)) + 0.5f);
        cv_span(cv, (int16_t)(cy + dy), (int16_t)(cx - dx), (int16_t)(cx + dx), csw);
    }
}

static void cv_line(canvas *cv, int16_t x0, int16_t y0, int16_t x1, int16_t y1, uint8_t t, uint16_t csw)
{
    int16_t dx, dy, sx, sy, err, e2, half;
    half = (int16_t)(t / 2);
    dx = (x1 > x0) ? (int16_t)(x1 - x0) : (int16_t)(x0 - x1);
    dy = (y1 > y0) ? (int16_t)(y1 - y0) : (int16_t)(y0 - y1);
    sx = (x0 < x1) ? 1 : -1;
    sy = (y0 < y1) ? 1 : -1;
    err = (int16_t)(dx - dy);
    for (;;) {
        if (t <= 1) {
            cv_pix(cv, x0, y0, csw);
        } else {
            cv_rect(cv, (int16_t)(x0 - half), (int16_t)(y0 - half), t, t, csw);
        }
        if (x0 == x1 && y0 == y1) break;
        e2 = (int16_t)(err << 1);
        if (e2 > -dy) { err = (int16_t)(err - dy); x0 = (int16_t)(x0 + sx); }
        if (e2 < dx)  { err = (int16_t)(err + dx); y0 = (int16_t)(y0 + sy); }
    }
}

static void cv_char(canvas *cv, int16_t x, int16_t y, char ch,
                    const lcd_font *f, uint16_t fg, uint16_t bg)
{
    const uint8_t *addr;
    uint16_t bpr, row, b, bit;
    uint8_t data;
    uint16_t fgs = CSW(fg), bgs = CSW(bg);

    if (!cv->p || !f) return;
    if (ch < ' ' || ch > '~') ch = ' ';
    addr = &f->addr[(uint16_t)(ch - ' ') * f->bytes];
    bpr = (uint16_t)((f->width + 7) / 8);

    for (row = 0; row < f->height; row++) {
        for (b = 0; b < bpr; b++) {
            data = addr[row * bpr + b];
            for (bit = 0; bit < 8; bit++) {
                int16_t px, py;
                if ((uint16_t)(b * 8 + bit) >= f->width) break;
                px = (int16_t)(x + b * 8 + bit);
                py = (int16_t)(y + row);
                cv_pix(cv, px, py, (data & 0x01) ? fgs : bgs);
                data = (uint8_t)(data >> 1);
            }
        }
    }
}

static void cv_text(canvas *cv, int16_t x, int16_t y, const char *s,
                    const lcd_font *f, uint16_t fg, uint16_t bg)
{
    int16_t cx = x;
    while (*s) {
        cv_char(cv, cx, y, *s++, f, fg, bg);
        cx = (int16_t)(cx + f->width);
    }
}

static void cv_text_center(canvas *cv, int16_t cx, int16_t cy, const char *s,
                           const lcd_font *f, uint16_t fg, uint16_t bg)
{
    int16_t w = (int16_t)(strlen(s) * f->width);
    cv_text(cv, (int16_t)(cx - w / 2), (int16_t)(cy - f->height / 2), s, f, fg, bg);
}

/* 整数倍缩放字符（用于大号数字） */
static void cv_char_scale(canvas *cv, int16_t x, int16_t y, char ch,
                          const lcd_font *f, uint16_t fg, uint8_t s)
{
    const uint8_t *addr;
    uint16_t bpr, row, b, bit;
    uint8_t data;
    uint16_t fgs = CSW(fg);
    int16_t i;

    if (!cv->p || !f) return;
    if (ch < ' ' || ch > '~') ch = ' ';
    addr = &f->addr[(uint16_t)(ch - ' ') * f->bytes];
    bpr = (uint16_t)((f->width + 7) / 8);

    for (row = 0; row < f->height; row++) {
        for (b = 0; b < bpr; b++) {
            data = addr[row * bpr + b];
            for (bit = 0; bit < 8; bit++) {
                int16_t px, py;
                if ((uint16_t)(b * 8 + bit) >= f->width) break;
                px = (int16_t)(x + (int16_t)((b * 8 + bit) * s));
                py = (int16_t)(y + (int16_t)(row * s));
                if (data & 0x01) {
                    for (i = 0; i < s; i++) {
                        cv_rect(cv, px, (int16_t)(py + i * s), s, s, fgs);
                    }
                }
                data = (uint8_t)(data >> 1);
            }
        }
    }
}

static void cv_text_center_scale(canvas *cv, int16_t cx, int16_t cy, const char *s,
                                 const lcd_font *f, uint16_t fg, uint8_t sc)
{
    int16_t w = (int16_t)(strlen(s) * f->width * sc);
    int16_t x = (int16_t)(cx - w / 2);
    int16_t y = (int16_t)(cy - (f->height * sc) / 2);
    while (*s) {
        cv_char_scale(cv, x, y, *s++, f, fg, sc);
        x = (int16_t)(x + f->width * sc);
    }
}

/* 画布推屏：一次 set_address + 一次 bulk（32KB 以内 < 65535，安全） */
static void cv_flush(canvas *cv, lcd *plcd)
{
    if (!cv->p || cv->w <= 0 || cv->h <= 0) return;
    lcd_set_address(plcd, (uint16_t)cv->gx, (uint16_t)cv->gy,
                    (uint16_t)(cv->gx + cv->w - 1), (uint16_t)(cv->gy + cv->h - 1));
    lcd_write_bulk(plcd->io, (uint8_t *)cv->p, (uint32_t)cv->w * (uint32_t)cv->h * 2U);
}

/* ------------------------------------------------------------------ */
/* 圆表几何                                                            */
/* ------------------------------------------------------------------ */
typedef struct {
    int16_t x0, y0, x1, y1;
    uint16_t color;
} tick_t;

typedef struct {
    int16_t x, y;
    char text[5];
} label_t;

typedef struct {
    int16_t cx, cy;
    uint16_t vmax, redline;
    const char *unit;
    uint8_t n_tick, n_label;
    tick_t ticks[MAX_TICK];
    label_t labels[MAX_LABEL];
} gauge_t;

static gauge_t g_speed, g_tach;

static float val2deg(uint16_t vmax, float v)
{
    return -120.0f + 240.0f * (v / (float)vmax);
}

static void fmt_digits(char *out, uint32_t v, uint8_t digits)
{
    int8_t i;
    out[digits] = '\0';
    for (i = (int8_t)digits - 1; i >= 0; i--) {
        out[i] = (char)('0' + (v % 10U));
        v /= 10U;
    }
}

static void gauge_prepare(gauge_t *g, int16_t cx, int16_t cy, uint16_t vmax,
                          uint16_t major, uint16_t minor, uint16_t redline,
                          const char *unit, uint16_t label_step,
                          uint8_t label_digits, uint16_t label_div)
{
    uint16_t v, lv;
    float a, sa, ca;
    tick_t *tk;
    label_t *lb;

    g->cx = cx; g->cy = cy;
    g->vmax = vmax;
    g->redline = redline;
    g->unit = unit;
    g->n_tick = 0;
    g->n_label = 0;

    for (v = 0; v <= vmax && g->n_tick < MAX_TICK; v = (uint16_t)(v + minor)) {
        uint8_t is_major = (uint8_t)((v % major) == 0);
        int16_t r_in = is_major ? R_TICK_MAJ : R_TICK_MIN;
        a = val2deg(vmax, (float)v);
        sa = sinf(a * D2R);
        ca = cosf(a * D2R);
        tk = &g->ticks[g->n_tick++];
        /* 相对表心的偏移（gauge_face 再加 ox/oy 映射到画布） */
        tk->x1 = (int16_t)lroundf((float)R_TICK_OUT * sa);
        tk->y1 = (int16_t)(-lroundf((float)R_TICK_OUT * ca));
        tk->x0 = (int16_t)lroundf((float)r_in * sa);
        tk->y0 = (int16_t)(-lroundf((float)r_in * ca));
        tk->color = (v >= redline) ? C_RED : C_TICK;
    }

    for (v = 0; v <= vmax && g->n_label < MAX_LABEL; v = (uint16_t)(v + label_step)) {
        lv = (label_div > 1U) ? (uint16_t)(v / label_div) : v;
        a = val2deg(vmax, (float)v);
        sa = sinf(a * D2R);
        ca = cosf(a * D2R);
        lb = &g->labels[g->n_label++];
        lb->x = (int16_t)lroundf((float)R_LABEL * sa);
        lb->y = (int16_t)(-lroundf((float)R_LABEL * ca));
        fmt_digits(lb->text, lv, label_digits);
    }
}

/* 绘制静态表盘（含指针），坐标系为画布本地 */
static void gauge_face(canvas *cv, const gauge_t *g)
{
    int16_t ox = (int16_t)(g->cx - cv->gx);
    int16_t oy = (int16_t)(g->cy - cv->gy);
    float red_deg = val2deg(g->vmax, (float)g->redline);
    int16_t i;

    /* 外圈 240° 细弧；红线区做成加粗红弧 */
    for (i = 0; i <= 240; i++) {
        float a = -120.0f + (float)i;
        float sa = sinf(a * D2R);
        float ca = cosf(a * D2R);
        int16_t x = (int16_t)(ox + lroundf((float)R_OUT * sa));
        int16_t y = (int16_t)(oy - lroundf((float)R_OUT * ca));

        cv_pix(cv, x, y, CSW(s_c_ring));
        if (a >= red_deg) {
            cv_pix(cv, (int16_t)(x - (int16_t)lroundf(sa)),
                       (int16_t)(y + (int16_t)lroundf(ca)), CSW(s_c_red));
            cv_pix(cv, (int16_t)(x - (int16_t)lroundf(2.0f * sa)),
                       (int16_t)(y + (int16_t)lroundf(2.0f * ca)), CSW(s_c_red));
        }
    }

    /* 刻度 */
    for (i = 0; i < (int16_t)g->n_tick; i++) {
        uint16_t tc = (g->ticks[i].color == C_RED) ? s_c_red : s_c_tick;
        cv_line(cv,
                (int16_t)(ox + g->ticks[i].x0), (int16_t)(oy + g->ticks[i].y0),
                (int16_t)(ox + g->ticks[i].x1), (int16_t)(oy + g->ticks[i].y1),
                2, CSW(tc));
    }

    /* 数字 */
    for (i = 0; i < (int16_t)g->n_label; i++) {
        cv_text_center(cv,
                       (int16_t)(ox + g->labels[i].x), (int16_t)(oy + g->labels[i].y),
                       g->labels[i].text, &lcd_fonts[FONT_1206], s_c_label, C_BG);
    }

    /* 表内下方小字：速度表 km/h，转速表 GEAR */
    if (g->unit != NULL && g->unit[0] != '\0') {
        cv_text_center(cv, ox, (int16_t)(oy + 22), g->unit,
                       &lcd_fonts[FONT_1206], s_c_label, C_BG);
    }
}

/* 指针：从 R_NDL_IN 指向 R_NDL_OUT，带锥形 */
static void gauge_needle(canvas *cv, const gauge_t *g, float value)
{
    int16_t ox = (int16_t)(g->cx - cv->gx);
    int16_t oy = (int16_t)(g->cy - cv->gy);
    float a = val2deg(g->vmax, value) * D2R;
    float sa = sinf(a);
    float ca = cosf(a);
    int16_t x0 = (int16_t)(ox + lroundf((float)R_NDL_IN * sa));
    int16_t y0 = (int16_t)(oy - lroundf((float)R_NDL_IN * ca));
    int16_t x1 = (int16_t)(ox + lroundf((float)R_NDL_OUT * sa));
    int16_t y1 = (int16_t)(oy - lroundf((float)R_NDL_OUT * ca));

    /* 红色主体 + 内段白芯（奥迪 VC 的细指针） */
    cv_line(cv, x0, y0, x1, y1, 2, CSW(s_c_red));
    {
        int16_t rw = (int16_t)(R_NDL_OUT - 10);
        int16_t xw = (int16_t)(ox + lroundf((float)rw * sa));
        int16_t yw = (int16_t)(oy - lroundf((float)rw * ca));
        cv_line(cv, x0, y0, xw, yw, 1, CSW(s_c_ndl));
    }
    cv_disc(cv, ox, oy, 3, CSW(s_c_ring));
    cv_disc(cv, ox, oy, 2, CSW(C_BG));
}

/* 指针包围盒（全局坐标），留 3px 余量 */
static rect_t needle_bbox(const gauge_t *g, float value)
{
    float a = val2deg(g->vmax, value) * D2R;
    float sa = sinf(a), ca = cosf(a);
    float w = 4.0f;
    float xa = (float)g->cx + (float)R_NDL_IN * sa;
    float xb = (float)g->cx + (float)R_NDL_OUT * sa;
    float ya = (float)g->cy - (float)R_NDL_IN * ca;
    float yb = (float)g->cy - (float)R_NDL_OUT * ca;
    float wdx = fabsf(w * ca);
    float wdy = fabsf(w * sa);
    int16_t x1 = (int16_t)floorf(fminf(xa, xb) - wdx - 3.0f);
    int16_t y1 = (int16_t)floorf(fminf(ya, yb) - wdy - 3.0f);
    int16_t x2 = (int16_t)ceilf(fmaxf(xa, xb) + wdx + 3.0f);
    int16_t y2 = (int16_t)ceilf(fmaxf(ya, yb) + wdy + 3.0f);
    return rect_clamp(rect_make(x1, y1, (int16_t)(x2 - x1 + 1), (int16_t)(y2 - y1 + 1)),
                      SCREEN_W, SCREEN_H);
}

/* ------------------------------------------------------------------ */
/* 状态与绘制                                                          */
/* ------------------------------------------------------------------ */
static lcd *s_lcd;
static rect_t s_needle_rect_s, s_needle_rect_t;
static float  s_needle_val_s, s_needle_val_t;
static uint32_t s_last_tick;
static uint8_t  s_brake;         /* PC13 按下 = 刹车（板载 USER KEY） */
static uint8_t  s_brake_prev;
#if (BOARD_SELECT == BOARD_VALIDATION)
/* v2d DEV 映射：PA8 模式键（15ms 消抖）/ 长按刹车(PB0) 1s 备用切皮肤 */
static uint8_t  s_mode_prev, s_mode_stable;
static uint32_t s_mode_t;
static uint8_t  s_brake_hold_fired;
static uint32_t s_brake_hold_t;
#endif
static uint32_t s_log_t;         /* USB CDC 日志节拍 */
static float    s_throttle;      /* 0~1 油门（编码器按键按住加深） */
static uint8_t  s_thr_down;      /* 编码器按键当前是否按住 */
static uint32_t s_thr_t;         /* 本次按下开始时刻（算踏板深度用） */
static uint32_t s_thr_rel_t;     /* 最近一次松开油门的时刻 */
static uint32_t s_last_shift;    /* 上次换挡完成时间，防抖 */
static uint8_t  s_shifting;      /* 0=无 1=升挡中 2=降挡中 */
static uint32_t s_shift_t;       /* 换挡开始时间 */
static uint8_t  s_shift_to;      /* 换挡目标挡 */
static float    s_shift_time;    /* 本次换挡时长 s */

/* v2.8 升挡点：最近 1.2s 油门峰值 + 保持，避免松油后瞬时 th 衰减导致提前升挡。
 * th_hold = max(th, TH_HOLD_K * peak)：踩油门时 th 单调上升 -> th_hold = th
 * （升挡点与 v2.7 一致）；松油后 th_hold 保持 0.70*peak 约 1.2s，窗口过后
 * 按 TH_HOLD_DECAY 回落，回落过程越过当前转速时才升挡（约松油 1~1.5s 后）。 */
#define TH_PEAK_WIN_MS   1200U   /* 峰值保持窗口 ms */
#define TH_HOLD_K        0.70f   /* 保持值 = 峰值的 70% */
#define TH_HOLD_DECAY    0.90f   /* 窗口过后每秒回落量（油门 0~1/秒） */
static float    s_th_peak;       /* 最近 1.2s 内油门峰值 */
static uint32_t s_th_peak_t;     /* 峰值最近一次刷新时刻 */

/* v2.9 换挡滞回：升挡要求升挡后车速高于“新挡的降挡阈值 + UP_SPD_HYST_KMH”，
 * 否则升上去立刻又被降挡表拉回来——60km/h 附近松油滑行 5↔6 反复跳的根因
 * 就是 coasting 升挡只看转速、与降挡表 6→5(<58km/h) 打架。加 3km/h 滞回后，
 * 升挡门限(61km/h)高于降挡门限(58km/h)，中间形成死区，不会来回。
 * SHIFT_MIN_DWELL_MS 为换挡最小驻留时间（原 450ms 防抖放宽到 800ms），
 * 兜底任何方向的快速抖动。 */
#define UP_SPD_HYST_KMH    3.0f
#define SHIFT_MIN_DWELL_MS 800U

static struct {
    uint16_t speed;
    uint16_t rpm;
    uint8_t  gear;
    uint8_t  fuel;
    uint8_t  turn;
    uint8_t  blink;
    uint8_t  warn;
    uint8_t  brake;
    uint32_t odo;
} s_disp;

/* 电源状态：OFF=灰暗待机，RUN=行车 */
#define DASH_ST_OFF  0U
#define DASH_ST_RUN  1U
static uint8_t  s_state;
#define SKIN_VC  0U
#define SKIN_RS  1U
static uint8_t  s_skin = SKIN_VC;

#if (BOARD_SELECT == BOARD_VALIDATION)
/* 验证板：PC13 板载 KEY 的消抖/双击/长按状态（正式版由 input_buttons.c 处理） */
static uint32_t s_key_down_t;
static uint8_t  s_long_fired;
static uint8_t  s_key_raw = 1U, s_key_stable = 1U;
static uint32_t s_key_t;
static uint32_t s_last_press;
#endif
static uint32_t s_fx_seed = 0x1234567UL;
static uint8_t  s_fx_prev;
static uint8_t  s_fx_parity;
#define TURN_AUTO_OFF_MS 4500U   /* 5 次闪烁 x 900ms */
static uint32_t s_turn_start;

static rect_t speed_text_rect(void)
{
    return rect_make((int16_t)(G1_CX - 28), (int16_t)(G_CY - 22), 56, 52);
}

static rect_t gear_text_rect(void)
{
    return rect_make((int16_t)(G2_CX - 16), (int16_t)(G_CY - 30), 32, 62);
}

static uint8_t rect_intersects(rect_t a, rect_t b)
{
    return (uint8_t)((a.w > 0) && (a.h > 0) && (b.w > 0) && (b.h > 0) &&
                     (a.x < b.x + b.w) && (b.x < a.x + a.w) &&
                     (a.y < b.y + b.h) && (b.y < a.y + a.h));
}

/* 把当前速度数字叠加到画布（画布坐标系由 cv->gx/gy 决定） */
static void draw_speed_text(canvas *cv)
{
    char buf[5];
    uint16_t kmh = s_disp.speed;

    if (kmh > 240U) kmh = 240U;
    (void)snprintf(buf, sizeof(buf), "%u", (unsigned)kmh);
    cv_text_center(cv, (int16_t)(G1_CX - cv->gx), (int16_t)(G_CY - 2 - cv->gy), buf,
                   &lcd_fonts[FONT_3216], C_WHITE, C_BG);
}

/* 把当前挡位叠加到画布 */
static void draw_gear_text(canvas *cv)
{
    char buf[2];

    buf[0] = (char)('0' + s_disp.gear);
    buf[1] = '\0';
    cv_text_center_scale(cv, (int16_t)(G2_CX - cv->gx), (int16_t)(G_CY - 4 - cv->gy),
                         buf, &lcd_fonts[FONT_2412], C_WHITE, 2);
}

static void draw_needle_area(gauge_t *g, float value, rect_t *last)
{
    canvas cv;
    rect_t nr = needle_bbox(g, value);
    rect_t ur = rect_clamp(rect_union(nr, *last), SCREEN_W, SCREEN_H);

    if ((int32_t)ur.w * (int32_t)ur.h > CV_MAX) {
        /* 兜底（正常不会走到）：分开重绘旧区与新区域 */
        rect_t r1 = rect_clamp(*last, SCREEN_W, SCREEN_H);
        if (r1.w > 0 && r1.h > 0) {
            cv_begin(&cv, r1.x, r1.y, r1.w, r1.h, C_BG);
            gauge_face(&cv, g);
            gauge_needle(&cv, g, value);
            if (g == &g_speed && rect_intersects(r1, speed_text_rect())) draw_speed_text(&cv);
            if (g == &g_tach  && rect_intersects(r1, gear_text_rect()))  draw_gear_text(&cv);
            cv_flush(&cv, s_lcd);
        }
        cv_begin(&cv, nr.x, nr.y, nr.w, nr.h, C_BG);
        gauge_face(&cv, g);
        gauge_needle(&cv, g, value);
        if (g == &g_speed && rect_intersects(nr, speed_text_rect())) draw_speed_text(&cv);
        if (g == &g_tach  && rect_intersects(nr, gear_text_rect()))  draw_gear_text(&cv);
        cv_flush(&cv, s_lcd);
    } else if (ur.w > 0 && ur.h > 0) {
        cv_begin(&cv, ur.x, ur.y, ur.w, ur.h, C_BG);
        gauge_face(&cv, g);
        gauge_needle(&cv, g, value);
        if (g == &g_speed && rect_intersects(ur, speed_text_rect())) draw_speed_text(&cv);
        if (g == &g_tach  && rect_intersects(ur, gear_text_rect()))  draw_gear_text(&cv);
        cv_flush(&cv, s_lcd);
    }
    *last = nr;
}

static void draw_speed_digits(uint16_t kmh)
{
    canvas cv;
    rect_t r = speed_text_rect();

    s_disp.speed = kmh;
    cv_begin(&cv, r.x, r.y, r.w, r.h, C_BG);
    gauge_face(&cv, &g_speed);
    draw_speed_text(&cv);
    cv_flush(&cv, s_lcd);
}

static void draw_gear(uint8_t gear)
{
    canvas cv;
    rect_t r = gear_text_rect();

    s_disp.gear = gear;
    cv_begin(&cv, r.x, r.y, r.w, r.h, C_BG);
    gauge_face(&cv, &g_tach);
    draw_gear_text(&cv);
    cv_flush(&cv, s_lcd);
}

static void draw_fuel(uint8_t pct)
{
    canvas cv;
    rect_t r = rect_make(136, 24, 48, 24);
    int16_t w;

    if (pct > 100U) pct = 100U;
    cv_begin(&cv, r.x, r.y, r.w, r.h, C_BG);
    cv_text_center(&cv, 24, 8, "FUEL", &lcd_fonts[FONT_1206], C_LABEL, C_BG);
    w = (int16_t)((34 * (int16_t)pct) / 100);
    cv_rect(&cv, 6, 18, 36, 6, CSW(C_RING));
    cv_rect(&cv, 7, 19, 34, 4, CSW(C_BG));
    if (w > 0) {
        cv_rect(&cv, 7, 19, w, 4, CSW(C_FUEL));
    }
    cv_flush(&cv, s_lcd);
}

static void draw_turn(uint8_t turn, uint8_t on)
{
    canvas cv;
    rect_t r = rect_make(134, 4, 52, 20);
    uint16_t cl = (uint16_t)(((turn == 1U) && on) ? C_YEL : C_DIM);
    uint16_t cr = (uint16_t)(((turn == 2U) && on) ? C_YEL : C_DIM);
    uint16_t csl = CSW(cl);
    uint16_t csr = CSW(cr);

    cv_begin(&cv, r.x, r.y, r.w, r.h, C_BG);
    /* 左箭头（本地中心 12,10） */
    cv_line(&cv, 6, 10, 18, 10, 3, csl);
    cv_line(&cv, 6, 10, 12, 4, 3, csl);
    cv_line(&cv, 6, 10, 12, 16, 3, csl);
    /* 右箭头（本地中心 40,10） */
    cv_line(&cv, 34, 10, 46, 10, 3, csr);
    cv_line(&cv, 46, 10, 40, 4, 3, csr);
    cv_line(&cv, 46, 10, 40, 16, 3, csr);
    cv_flush(&cv, s_lcd);
}

static void draw_warn(uint8_t on)
{
    canvas cv;
    rect_t r = rect_make(290, 4, 18, 18);

    cv_begin(&cv, r.x, r.y, r.w, r.h, C_BG);
    if (on) {
        cv_disc(&cv, 9, 9, 5, CSW(C_RED));
        cv_rect(&cv, 8, 6, 2, 4, CSW(C_WHITE));
        cv_pix(&cv, 8, 12, CSW(C_WHITE));
        cv_pix(&cv, 9, 12, CSW(C_WHITE));
    } else {
        cv_disc(&cv, 9, 9, 5, CSW(C_RING2));
        cv_disc(&cv, 9, 9, 4, CSW(C_BG));
    }
    cv_flush(&cv, s_lcd);
}

static void draw_odo(uint32_t odo)
{
    canvas cv;
    rect_t r = rect_make(136, 48, 48, 34);
    char buf[6];

    fmt_digits(buf, odo % 100000UL, 5);
    cv_begin(&cv, r.x, r.y, r.w, r.h, C_BG);
    cv_text_center(&cv, 24, 8, "ODO", &lcd_fonts[FONT_1206], C_LABEL, C_BG);
    cv_text_center(&cv, 24, 24, buf, &lcd_fonts[FONT_1608], C_WHITE, C_BG);
    cv_flush(&cv, s_lcd);
}

/* (已被逐行过渡动画替代，删除) */

/* 刹车指示：画在速度表下方的空白区（x 18..62, y 150..168） */
static void draw_brake(uint8_t on)
{
    canvas cv;
    rect_t r = rect_make(132, 130, 56, 22);

    cv_begin(&cv, r.x, r.y, r.w, r.h, C_BG);
    if (on) {
        cv_text_center(&cv, 28, 11, "BRAKE", &lcd_fonts[FONT_1608], C_RED, C_BG);
    }
    cv_flush(&cv, s_lcd);
}

/* (已被逐行过渡动画替代，删除) */

static void draw_gauge_full(const gauge_t *g, float value)
{
    canvas cv;
    rect_t r = rect_make((int16_t)(g->cx - 64), (int16_t)(g->cy - 64), 128, 128);

    cv_begin(&cv, r.x, r.y, r.w, r.h, C_BG);
    gauge_face(&cv, g);
    gauge_needle(&cv, g, value);
    cv_flush(&cv, s_lcd);
}

/* ------------------------------------------------------------------ */
/* 演示车辆模型：2.0T I4 + 6MT，28s 循环                               */
/* ------------------------------------------------------------------ */
#define GEAR_COUNT      6
#define FINAL_DRIVE     4.10f
#define WHEEL_R         0.31f
#define VEHICLE_MASS    1400.0f
#define VEHICLE_CDA     0.66f
#define VEHICLE_CRR     0.012f
#define ENGINE_REDLINE  6300.0f

static const float s_ratio[GEAR_COUNT] = {
    3.545f, 1.913f, 1.286f, 0.969f, 0.816f, 0.673f
};

/* 降挡车速表（km/h）：低于此速度降一挡。
 * 1挡 -、2挡 10、3挡 24、4挡 36、5挡 48、6挡 58。 */
static const float s_dn_spd[GEAR_COUNT + 1] = {
    0.0f, 0.0f, 10.0f, 24.0f, 36.0f, 48.0f, 58.0f
};

static float  s_v;          /* m/s */
static float  s_rpm;
static uint8_t s_gear;
static float  s_fuel;
static float  s_odo;
static uint8_t s_turn;
static uint8_t s_warn;
static uint32_t s_t0;

static void demo_reset(void)
{
    s_v = 0.0f;
    s_rpm = 850.0f;
    s_gear = 1;
    s_fuel = 78.0f;
    s_odo = 14356.0f;
    s_turn = 0;
    s_warn = 0;
    s_throttle = 0.0f;
    s_thr_down = 0U;
    s_last_shift = HAL_GetTick();
    s_shifting = 0U;
    s_shift_to = 1U;
    s_shift_t = 0U;
    s_shift_time = 0.14f;
    s_th_peak = 0.0f;                /* v2.8 峰值保持清零 */
    s_th_peak_t = HAL_GetTick();
    s_t0 = HAL_GetTick();
}

/* 交互驾驶：油门 = 编码器按键（按住加深），刹车 = PC13，换挡全自动（奥迪 S-tronic 风格）
 * 换挡 = 事件：升挡 140ms / 降挡 110ms，期间扭矩切断，转速倒向新挡同步转速；
 * 降挡补油 450rpm；换挡后 800ms 最小驻留（v2.9，原 450ms 防抖）。
 * 升挡点 2000(轻油)~6200(全油)，降挡点 1000(轻油)~3200(全油)，刹车再提前 500
 * → 深油门低转自然形成 kickdown。
 * v2.8：升挡点改用“最近 1.2s 油门峰值保持”th_hold（见 TH_PEAK_WIN_MS），松油后
 * 不再随瞬时油门立即升挡，约 1~1.5s 后保持值回落越过当前转速才升挡。
 * v2.9：升挡加车速滞回——要求车速 > 新挡降挡阈值+3km/h（见 UP_SPD_HYST_KMH），
 * 消除 60km/h 滑行 5↔6 振荡；升挡/降挡两方向互不重叠形成死区。
 * 1 挡低速模拟离合器滑差（2400rpm×油门，14km/h 内锁止）。
 */
static float engine_wot_torque(float rpm)
{
    if (rpm < 1000.0f) return 120.0f;
    if (rpm < 2000.0f) return 120.0f + 240.0f * (rpm - 1000.0f) / 1000.0f;
    if (rpm < 4500.0f) return 360.0f;
    if (rpm < 6500.0f) return 360.0f - 160.0f * (rpm - 4500.0f) / 2000.0f;
    return 200.0f;
}

static void demo_step(float dt, uint32_t now)
{
    float th = s_throttle;
    float br = (s_brake != 0U) ? 1.0f : 0.0f;
    float th_hold;                  /* v2.8：峰值保持后的油门（升挡点用） */
    float wheel_rpm = s_v / (2.0f * DASH_PI * WHEEL_R) * 60.0f;

    /* v2.8 峰值采样 + 保持/回落：
     * 踩住油门时 th 单调上升 -> 每帧刷新峰值，th_hold = th（升挡点与 v2.7 一致）；
     * 松油后 th 立即回落，但 th_hold 仍保持 TH_HOLD_K*peak 约 TH_PEAK_WIN_MS，
     * 窗口过后按 TH_HOLD_DECAY 线性回落，回落越过当前转速时才升挡。 */
    if (th >= s_th_peak) {
        s_th_peak   = th;
        s_th_peak_t = now;
    }
    th_hold = TH_HOLD_K * s_th_peak;
    {
        uint32_t peak_age = (uint32_t)(now - s_th_peak_t);   /* 距上次峰值时刻 */
        if (peak_age > TH_PEAK_WIN_MS) {
            th_hold -= TH_HOLD_DECAY * (float)(peak_age - TH_PEAK_WIN_MS) * 0.001f;
        }
    }
    if (th_hold < th)   th_hold = th;      /* 保持值不低于瞬时油门 */
    if (th_hold > 1.0f) th_hold = 1.0f;
    if (th_hold < 0.0f) th_hold = 0.0f;
    float target_rpm, torque, force, resist, acc;
    int32_t since = (int32_t)(now - s_last_shift);
    uint8_t rs     = (s_skin == SKIN_RS) ? 1U : 0U;
    float   m_eff  = rs ? 1330.0f : VEHICLE_MASS;
    float   grip   = rs ? 8.2f : 6.4f;
    float   tq_k   = rs ? 1.24f : 1.05f;
    float   fin    = rs ? 4.30f : FINAL_DRIVE;
    float   redl   = rs ? 6800.0f : 6200.0f;
    float   up0    = rs ? 2400.0f : 2000.0f;
    float   up1    = rs ? 3800.0f : 4200.0f;
    float   dn0    = rs ? 1400.0f : 1000.0f;
    float   dn1    = rs ? 2400.0f : 2200.0f;
    float   dnb    = rs ? 600.0f : 500.0f;
    float   slip_k = rs ? 2800.0f : 2400.0f;
    float   lock_v = rs ? 4.4f : 3.9f;
    float   sh_up_s = rs ? 0.10f : 0.14f;
    float   sh_dn_s = rs ? 0.09f : 0.11f;

    /* ---------------- 换挡状态机 ---------------- */
    if (s_shifting != 0U) {
        float el = (float)(now - s_shift_t) * 0.001f;

        target_rpm = wheel_rpm * s_ratio[s_shift_to - 1] * fin;
        if (s_shifting == 2U) target_rpm += 450.0f;      /* 降挡补油 rev match */
        if (target_rpm < 850.0f) target_rpm = 850.0f;
        s_rpm += (target_rpm - s_rpm) * (1.0f - expf(-22.0f * dt));

        if (el >= s_shift_time) {
            s_gear = s_shift_to;
            s_shifting = 0U;
            s_last_shift = now;
        }
    } else {
        /* ---------------- 正常行驶：转速跟随 ---------------- */
        float slip = 0.0f;

        if ((s_gear == 1U) && (th > 0.02f) && (s_v < lock_v)) {
            slip = slip_k * th * (1.0f - s_v / lock_v);  /* 离合器滑差 */
        }
        target_rpm = wheel_rpm * s_ratio[s_gear - 1] * fin + slip;
        if (target_rpm < 850.0f) target_rpm = 850.0f;
        s_rpm += (target_rpm - s_rpm) * (1.0f - expf(-16.0f * dt));

        {
            float up = up0 + up1 * th_hold;   /* v2.8：升挡点按峰值保持油门算 */
            float dn = dn0 + dn1 * th - dnb * br;
            /* v2.9：升挡车速门限 = 目标挡（s_gear+1）降挡阈值 + 3km/h。
             * 升挡后车速已高于新挡降挡门限，形成死区；否则 60km/h 滑行时
             * coasting 升到 6 挡立刻被 6→5(<58km/h) 拉回，来回振荡。 */
            float   up_spd_min = (s_gear < GEAR_COUNT) ?
                                 (s_dn_spd[s_gear + 1U] + UP_SPD_HYST_KMH) : 0.0f;
            uint8_t up_spd_ok  = (uint8_t)(((s_v * 3.6f) >= up_spd_min) ? 1U : 0U);

            if (dn < 850.0f) dn = 850.0f;

            if (since > (int32_t)SHIFT_MIN_DWELL_MS) {
                uint8_t near_release = ((uint32_t)(now - s_thr_rel_t) < 320U) ? 1U : 0U;
                uint8_t coasting = (uint8_t)((th <= 0.03f) && (br < 0.5f) && (near_release == 0U));

                if ((up_spd_ok != 0U) && (th_hold > 0.03f) && (br < 0.5f) &&
                    (s_rpm > up) && (s_gear < GEAR_COUNT)) {
                    /* v2.8：升挡点由峰值保持油门 th_hold 决定。踩油门时 th_hold=th；
                     * 松油后 th_hold 保持 0.70*peak 约 1.2s 才回落，因此不会随瞬时 th
                     * 衰减立即升挡。why=peak 表示此刻由保持值主导（th 已掉下去），
                     * why=th 表示油门仍在峰值附近（含踩刹车时保持值回落的情形已被
                     * br<0.5 拦住）。 */
                    uint8_t by_peak = (uint8_t)((th_hold > (th + 0.005f)) ? 1U : 0U);
                    s_shift_to = (uint8_t)(s_gear + 1U);
                    s_shift_t = now;
                    s_shift_time = sh_up_s;
                    s_shifting = 1U;
                    usb_printf("[SHIFT] up %u->%u rpm=%u th=%u%% hold=%u%% up=%u spd=%u why=%s\r\n",
                               (unsigned)s_gear, (unsigned)s_shift_to,
                               (unsigned)(s_rpm + 0.5f),
                               (unsigned)(th * 100.0f + 0.5f),
                               (unsigned)(th_hold * 100.0f + 0.5f),
                               (unsigned)(up + 0.5f),
                               (unsigned)(s_v * 3.6f + 0.5f),
                               by_peak ? "peak" : "th");
                    /* 峰值保持只负责“这一次”松油后的升挡：升完立刻清峰值，
                     * 否则保持值继续回落会在后面每个挡位连锁升挡（松油连升 3 挡）。 */
                    if (by_peak != 0U) {
                        s_th_peak   = 0.0f;
                        s_th_peak_t = now;
                    }
                } else if ((up_spd_ok != 0U) && coasting && (s_gear < GEAR_COUNT) &&
                           (s_rpm < 2500.0f) &&
                           ((s_rpm * s_ratio[s_gear] / s_ratio[s_gear - 1U]) > 1050.0f)) {
                    /* 松油滑行：只有转速掉到 2500 以下才升挡（高转保持挡位，像真车发动机制动）；
                     * v2.9 起还要求车速高于新挡降挡阈值+3km/h，避免升挡即被降挡表拉回。 */
                    s_shift_to = (uint8_t)(s_gear + 1U);
                    s_shift_t = now;
                    s_shift_time = sh_up_s;
                    s_shifting = 1U;
                    usb_printf("[SHIFT] up %u->%u rpm=%u th=%u%% spd=%u why=coast\r\n",
                               (unsigned)s_gear, (unsigned)s_shift_to,
                               (unsigned)(s_rpm + 0.5f),
                               (unsigned)(th * 100.0f + 0.5f),
                               (unsigned)(s_v * 3.6f + 0.5f));
                } else if (((s_v * 3.6f < s_dn_spd[s_gear]) || (s_rpm < dn)) && (s_gear > 1U)) {
                    uint8_t by_spd = (uint8_t)((s_v * 3.6f < s_dn_spd[s_gear]) ? 1U : 0U);
                    s_shift_to = (uint8_t)(s_gear - 1U);
                    s_shift_t = now;
                    s_shift_time = sh_dn_s;
                    s_shifting = 2U;
                    usb_printf("[SHIFT] dn %u->%u rpm=%u th=%u%% brk=%u spd=%u why=%s\r\n",
                               (unsigned)s_gear, (unsigned)s_shift_to,
                               (unsigned)(s_rpm + 0.5f),
                               (unsigned)(th * 100.0f + 0.5f),
                               (unsigned)s_brake,
                               (unsigned)(s_v * 3.6f + 0.5f),
                               by_spd ? "spd" : "rpm");
                }
            }
        }
    }

    /* ---------------- 扭矩 ---------------- */
    if (s_shifting != 0U) {
        torque = 0.0f;                                   /* 换挡断油 */
    } else if (th < 0.02f) {
        torque = -30.0f;                                 /* 松油：发动机制动 */
    } else {
        torque = engine_wot_torque(s_rpm) * (0.35f + 0.65f * th) * tq_k;
        if (s_rpm > redl) torque *= 0.15f;            /* 限转断油 */
    }

    force = torque * s_ratio[s_gear - 1] * fin * 0.92f / WHEEL_R;
    resist = 0.5f * 1.225f * VEHICLE_CDA * s_v * s_v
           + VEHICLE_CRR * m_eff * 9.81f
           + br * 9000.0f;

    acc = (force - resist) / m_eff;
    if (acc > grip) acc = grip;                          /* 轮胎抓地限制 */
    if (acc < -9.0f) acc = -9.0f;
    s_v += acc * dt;
    if (s_v < 0.0f) s_v = 0.0f;

    /* 里程 / 油量 / 警告灯 */
    s_odo += s_v * dt / 1000.0f;
    s_fuel -= dt * 0.003f;
    if (s_fuel < 0.0f) s_fuel = 0.0f;
    s_warn = (s_rpm > (rs ? 6600.0f : 6200.0f)) ? 1 : 0;
}

/* 熄火：只停车辆动态，里程/油量保留 */
static void demo_ignition_off(void)
{
    s_v = 0.0f;
    s_rpm = 0.0f;
    s_gear = 1U;
    s_throttle = 0.0f;
    s_thr_down = 0U;
    s_turn = 0U;
    s_warn = 0U;
    s_shifting = 0U;
    s_shift_to = 1U;
    s_shift_t = 0U;
    s_last_shift = HAL_GetTick();
    s_th_peak = 0.0f;                /* v2.8 峰值保持清零 */
    s_th_peak_t = HAL_GetTick();
}

/* ---------------- 速度感 3.0：纯白/红，线性档位，修正蓝尾 ----------------
 * 区域全部落在表盘之外，每帧重画（25fps，flush 约 33KB/帧）
 *   TOPL/TOPR 竖直向上（顶部 y 0..29）
 *   BOT       竖直向下（底部 y 152..171）
 *   LEFT/RIGHT 水平向外（x 0..15 / 304..319）
 * 强度 t：条数=2+12t，线长=40%~95% 区宽/高，速度=4+14t px/帧，
 * 粗细=1/2/3，>160km/h 按比例掺红，1/6 彗星线，每 0.6~1.0s 一次 burst。
 * 尾巴用同色 34% 亮度；blend565 改成逐通道插值（v1.1 蓝尾根因）。
 */
#define FX_ZONES     5
#define FX_MAX_STRK  16

typedef struct {
    int16_t x, y, w, h;
    uint8_t dir;          /* 0=向左 1=向右 2=向上 3=向下 */
} fx_zone_t;

typedef struct {
    uint16_t p;           /* 离外缘距离 */
    uint8_t  len;
    uint8_t  off;         /* 交叉轴位置 */
    uint8_t  red;
    uint8_t  alive;
} fx_strk_t;

static const fx_zone_t s_fx_zones[FX_ZONES] = {
    {  32,   0, 100, 30, 2 },
    { 188,   0, 100, 30, 2 },
    {   0, 152, 320, 20, 3 },
    {   0,  16,  16, 136, 0 },
    { 304,  16,  16, 136, 1 },
};

/* RS 皮肤：上下竖线 + 左右横线，避开曲棍球棍/数字/挡位/ODO */
#define RS_FX_ZONES 4
static const fx_zone_t s_fx_zones_rs[RS_FX_ZONES] = {
    {   0,   0, 320, 22, 2 },
    {   0, 156, 320, 16, 3 },
    {   0,  22,  14, 132, 0 },
    { 306,  22,  14, 132, 1 },
};
static const fx_zone_t *s_fx_act = s_fx_zones;
static uint8_t s_fx_cnt = FX_ZONES;

static fx_strk_t s_fx_strk[FX_ZONES][FX_MAX_STRK];
static float     s_fx_t;
static uint16_t  s_fx_red;
static uint8_t   s_fx_prev;
static uint8_t   s_fx_parity;
static uint32_t  s_fx_burst_t;

static uint16_t fx_rand(void)
{
    s_fx_seed = s_fx_seed * 1664525UL + 1013904223UL;
    return (uint16_t)(s_fx_seed >> 16);
}

/* 逐通道插值：R5/G6/B5 分开算（v1.1 把 R 溢出混进 B，拖尾才发蓝） */
static uint16_t blend565(uint16_t a, uint16_t b, uint16_t k)
{
    int32_t r  = (int32_t)((a >> 11) & 0x1FU) * (256 - (int32_t)k)
               + (int32_t)((b >> 11) & 0x1FU) * (int32_t)k;
    int32_t g  = (int32_t)((a >> 5)  & 0x3FU) * (256 - (int32_t)k)
               + (int32_t)((b >> 5)  & 0x3FU) * (int32_t)k;
    int32_t bl = (int32_t)( a        & 0x1FU) * (256 - (int32_t)k)
               + (int32_t)( b        & 0x1FU) * (int32_t)k;
    return (uint16_t)((uint16_t)((r >> 8) << 11) | (uint16_t)((g >> 8) << 5) | (uint16_t)(bl >> 8));
}

static uint16_t fx_base_color(float t)
{
    if (t < 0.65f) {
        return blend565(0x7BEFU, 0xFFFFU, (uint16_t)(t * 392.0f));   /* 淡白 → 纯白 */
    }
    return 0xFFFFU;
}

/* 尾巴 = 同色 34% 亮度（中性色，不再偏蓝） */
static uint16_t fx_tail_color(uint16_t c)
{
    return blend565(c, 0x0000U, 168U);
}

static void fx_spawn(fx_strk_t *st, const fx_zone_t *z, float t, uint8_t burst)
{
    uint16_t axis  = (z->dir <= 1) ? (uint16_t)z->w : (uint16_t)z->h;
    uint16_t cross = (z->dir <= 1) ? (uint16_t)z->h : (uint16_t)z->w;
    uint16_t len   = (uint16_t)((float)axis * (0.40f + 0.55f * t));
    uint8_t  red   = (uint8_t)(((fx_rand() & 0xFFU) < s_fx_red) ? 1U : 0U);

    if (len < 8U) len = 8U;
    if (burst) {
        len = (uint16_t)((len * 3U) / 2U);
        red = 1U;
    }
    if ((fx_rand() % 6U) == 0U) {          /* 彗星线：长且纯白 */
        len = (uint16_t)((len * 3U) / 2U);
        red = 0U;
    }
    if (len > axis) len = axis;

    st->p     = (uint16_t)(fx_rand() % axis);
    st->len   = (uint8_t)len;
    st->off   = (uint8_t)(fx_rand() % cross);
    st->red   = red;
    st->alive = 1U;
}

/* 由车速/转速算连续强度 t 与掺红比例（VC / RS 皮肤共用） */
static void fx_set_strength(uint16_t kmh, uint16_t rpm)
{
    float t = 0.8f * (((float)kmh - 90.0f) / 150.0f)
            + 0.2f * (((float)rpm - 3800.0f) / 4200.0f);

    if (t < 0.0f) t = 0.0f;
    if (t > 1.0f) t = 1.0f;
    s_fx_t = t;

    if (kmh > 160U) {
        uint16_t rr = (uint16_t)(((float)kmh - 160.0f) / 80.0f * 255.0f);
        s_fx_red = (rr > 255U) ? 255U : rr;
    } else {
        s_fx_red = 0U;
    }
}

static void draw_speed_fx(void)
{
    static uint8_t clear_pending = 1U;
    canvas cv;
    uint16_t zi, i, n, spd, th;
    uint32_t now = HAL_GetTick();
    uint8_t  burst = 0U;

    if (s_fx_t <= 0.01f) {
        if (!clear_pending) {
            for (zi = 0; zi < s_fx_cnt; zi++) {
                cv_begin(&cv, s_fx_act[zi].x, s_fx_act[zi].y,
                         s_fx_act[zi].w, s_fx_act[zi].h, C_BG);
                cv_flush(&cv, s_lcd);
            }
            clear_pending = 1U;
        }
        s_fx_prev = 0U;
        return;
    }
    clear_pending = 0U;

    if ((now - s_fx_burst_t) > 650U + (uint16_t)(fx_rand() % 350U)) {
        s_fx_burst_t = now;
        burst = 1U;
    }

    n   = (uint16_t)(2.0f + s_fx_t * 12.0f);
    spd = (uint16_t)(4.0f + s_fx_t * 14.0f);
    th  = (s_fx_t < 0.35f) ? 1U : ((s_fx_t < 0.75f) ? 2U : 3U);
    if (n > FX_MAX_STRK) n = FX_MAX_STRK;

    for (zi = 0; zi < s_fx_cnt; zi++) {
        const fx_zone_t *z = &s_fx_act[zi];
        uint16_t axis = (z->dir <= 1) ? (uint16_t)z->w : (uint16_t)z->h;
        uint16_t spdz = (spd >= axis) ? (uint16_t)(axis - 1U) : spd;
        uint8_t  th1  = (th > 1U) ? (uint8_t)(th - 1U) : 1U;

        cv_begin(&cv, z->x, z->y, z->w, z->h, C_BG);

        for (i = 0; i < n; i++) {
            fx_strk_t *st = &s_fx_strk[zi][i];
            uint16_t c, tail, head, tlen, nxt;

            if (!st->alive) {
                fx_spawn(st, z, s_fx_t, (uint8_t)(burst && (i < 2U)));
            }

            /* 向外移动：p = 离外缘距离，逐帧减小，绕回时重新生成 */
            if (st->p >= spdz) {
                nxt = (uint16_t)(st->p - spdz);
            } else {
                nxt = (uint16_t)(axis - (spdz - st->p));
                fx_spawn(st, z, s_fx_t, (uint8_t)(burst && (i < 2U)));
            }
            st->p = nxt;
            head  = st->p;
            tlen  = (uint16_t)(st->len / 2U);
            c     = st->red ? C_RED : fx_base_color(s_fx_t);
            tail  = fx_tail_color(c);

            if (z->dir <= 1) {                       /* 横线：y 固定，x 走 */
                int16_t y  = (int16_t)st->off;
                int16_t xh = (z->dir == 0U) ? (int16_t)head
                                            : (int16_t)(z->w - 1U - head);
                int16_t sg = (z->dir == 0U) ? 1 : -1;
                cv_line(&cv, xh, y, (int16_t)(xh + sg * (int16_t)st->len), y, th1, CSW(tail));
                cv_line(&cv, xh, y, (int16_t)(xh + sg * (int16_t)tlen),    y, (uint8_t)th, CSW(c));
            } else {                                 /* 竖线：x 固定，y 走 */
                int16_t x  = (int16_t)st->off;
                int16_t yh = (z->dir == 2U) ? (int16_t)head
                                            : (int16_t)(z->h - 1U - head);
                int16_t sg = (z->dir == 2U) ? 1 : -1;
                cv_line(&cv, x, yh, x, (int16_t)(yh + sg * (int16_t)st->len), th1, CSW(tail));
                cv_line(&cv, x, yh, x, (int16_t)(yh + sg * (int16_t)tlen), (uint8_t)th, CSW(c));
            }
        }

        cv_flush(&cv, s_lcd);
    }

    s_fx_prev = 1U;
}

/* ---------------- 待机 / 开机扫频 / 熄火 -------------------------------- */
static void draw_standby(void)
{
    canvas cv;
    rect_t r;

    colors_dim();
    lcd_fill(s_lcd, 0, 0, SCREEN_W - 1, SCREEN_H - 1, C_BG);
    draw_gauge_full(&g_speed, 0.0f);
    draw_gauge_full(&g_tach, 0.0f);

    /* 暗色品牌 */
    r = rect_make(4, 2, 34, 24);
    cv_begin(&cv, r.x, r.y, r.w, r.h, C_BG);
    cv_text(&cv, 4, 2, "EDC", &lcd_fonts[FONT_1206], C_DIM, C_BG);
    cv_rect(&cv, 4, 16, 26, 2, CSW(0x3000));
    cv_flush(&cv, s_lcd);

    /* 提示：双击刹车启动 */
    r = rect_make(126, 150, 68, 18);
    cv_begin(&cv, r.x, r.y, r.w, r.h, C_BG);
    cv_text_center(&cv, 34, 9, "2x BRAKE", &lcd_fonts[FONT_1206], C_DIM, C_BG);
    cv_flush(&cv, s_lcd);
}

static void draw_dynamic_all(void)
{
    s_disp.speed = 0U;
    s_disp.gear  = s_gear;
    s_disp.fuel  = (uint8_t)s_fuel;
    s_disp.turn  = 0U;
    s_disp.blink = 0U;
    s_disp.warn  = 0U;
    s_disp.brake = 0U;
    s_disp.odo   = (uint32_t)s_odo;

    draw_speed_digits(0U);
    draw_gear(s_gear);
    draw_fuel((uint8_t)s_fuel);
    draw_turn(0U, 0U);
    draw_warn(0U);
    draw_brake(0U);
    draw_odo((uint32_t)s_odo);
}

/* ---------------- RGB LED 交互（极性由 board_config.h 定义）----------------- */
#define LED_R_ON()   HAL_GPIO_WritePin(RED_GPIO_Port,   RED_Pin,   BOARD_LED_ON_LEVEL)
#define LED_R_OFF()  HAL_GPIO_WritePin(RED_GPIO_Port,   RED_Pin,   BOARD_LED_OFF_LEVEL)
#define LED_G_ON()   HAL_GPIO_WritePin(GREEN_GPIO_Port, GREEN_Pin, BOARD_LED_ON_LEVEL)
#define LED_G_OFF()  HAL_GPIO_WritePin(GREEN_GPIO_Port, GREEN_Pin, BOARD_LED_OFF_LEVEL)
#define LED_B_ON()   HAL_GPIO_WritePin(BLUE_GPIO_Port,  BLUE_Pin,  BOARD_LED_ON_LEVEL)
#define LED_B_OFF()  HAL_GPIO_WritePin(BLUE_GPIO_Port,  BLUE_Pin,  BOARD_LED_OFF_LEVEL)

/* 待机：蓝灯慢闪；行车：绿=发动机心跳，红=高转/刹车，蓝=转向灯 */
static void led_apply(uint32_t now)
{
    if (s_state == DASH_ST_OFF) {
        if (((now / 600U) & 1U) == 0U) { LED_B_ON(); } else { LED_B_OFF(); }
        LED_R_OFF();
        LED_G_OFF();
        return;
    }

    if (s_rpm > 300.0f) {
        if (((now / 700U) & 1U) == 0U) { LED_G_ON(); } else { LED_G_OFF(); }
    } else {
        LED_G_OFF();
    }

    if (s_brake != 0U) {
        LED_R_ON();
    } else if (s_rpm > 6200.0f) {
        if (((now / 60U) & 1U) == 0U) { LED_R_ON(); } else { LED_R_OFF(); }
    } else if (s_rpm > 5200.0f) {
        if (((now / 150U) & 1U) == 0U) { LED_R_ON(); } else { LED_R_OFF(); }
    } else {
        LED_R_OFF();
    }

    if (s_turn != 0U) {
        if (((now / 450U) & 1U) != 0U) { LED_B_ON(); } else { LED_B_OFF(); }
    } else {
        LED_B_OFF();
    }
}

/* 启动瞬间 LED 三色快闪 */
static void led_boot_flash(void)
{
    LED_R_ON();  LED_G_OFF(); LED_B_OFF(); HAL_Delay(90);
    LED_R_OFF(); LED_G_ON();  LED_B_OFF(); HAL_Delay(90);
    LED_R_OFF(); LED_G_OFF(); LED_B_ON();  HAL_Delay(90);
    LED_R_OFF(); LED_G_OFF(); LED_B_OFF();
}

/* 逐行过渡：待机灰屏（上→下擦入） */
static void standby_band(canvas *cv)
{
    int16_t oy = (int16_t)(0 - cv->gy);

    gauge_face(cv, &g_speed);
    gauge_face(cv, &g_tach);
    cv_text(cv, 4, (int16_t)(2 + oy), "EDC", &lcd_fonts[FONT_1206], C_DIM, C_BG);
    cv_rect(cv, 4, (int16_t)(16 + oy), 26, 2, CSW(0x3000));
    cv_text_center(cv, 160, (int16_t)(159 + oy), "2x BRAKE", &lcd_fonts[FONT_1206], C_DIM, C_BG);
}

static void wipe_to_standby(void)
{
    int16_t y;

    colors_dim();
    for (y = 0; y < SCREEN_H; y = (int16_t)(y + 12)) {
        canvas cv;
        int16_t h = (int16_t)(((SCREEN_H - y) < 12) ? (SCREEN_H - y) : 12);
        cv_begin(&cv, 0, y, SCREEN_W, h, C_BG);
        standby_band(&cv);
        cv_flush(&cv, s_lcd);
        HAL_Delay(16);
    }
}

/* 逐行过渡：亮屏（下→上擦入） */
static void bright_band(canvas *cv)
{
    int16_t oy = (int16_t)(0 - cv->gy);

    gauge_face(cv, &g_speed);
    gauge_face(cv, &g_tach);
    cv_text(cv, 4, (int16_t)(2 + oy), "EDC", &lcd_fonts[FONT_1206], C_WHITE, C_BG);
    cv_rect(cv, 4, (int16_t)(16 + oy), 26, 2, CSW(C_RED));
    cv_rect(cv, 148, (int16_t)(90 + oy), 24, 2, CSW(C_RED));
    cv_text_center(cv, 160, (int16_t)(102 + oy), "EDC-1", &lcd_fonts[FONT_1206], C_DIM, C_BG);
}

static void wipe_to_bright(void)
{
    int16_t y;

    colors_bright();
    for (y = SCREEN_H; y > 0; y = (int16_t)(y - 12)) {
        canvas cv;
        int16_t yy = (int16_t)(y - 12);
        if (yy < 0) yy = 0;
        cv_begin(&cv, 0, yy, SCREEN_W, (int16_t)(y - yy), C_BG);
        bright_band(&cv);
        cv_flush(&cv, s_lcd);
        HAL_Delay(16);
    }
}

/* 熄火时指针从当前值平滑落回 0 */
static void needles_to_zero(void)
{
    uint16_t i;
    float vs = s_needle_val_s;
    float vt = s_needle_val_t;

    for (i = 1U; i <= 12U; i++) {
        float k = 1.0f - (float)i / 12.0f;
        draw_needle_area(&g_speed, vs * k, &s_needle_rect_s);
        draw_needle_area(&g_tach,  vt * k, &s_needle_rect_t);
        HAL_Delay(16);
    }
    s_needle_val_s = 0.0f;
    s_needle_val_t = 0.0f;
}

static void power_on_sequence(void)
{
    uint16_t i;
    int16_t  j;

    demo_ignition_off();
    s_brake      = 0U;
    s_brake_prev = 0U;
    s_fx_prev    = 0U;
    s_fx_parity  = 0U;
    s_fx_seed    = 0x1234567UL;

    led_boot_flash();          /* LED 三色快闪 */
    wipe_to_bright();          /* 灰屏自下而上擦成亮屏 */
    HAL_Delay(30);

    s_needle_rect_s = needle_bbox(&g_speed, 0.0f);
    s_needle_rect_t = needle_bbox(&g_tach, 0.0f);
    s_needle_val_s  = 0.0f;
    s_needle_val_t  = 0.0f;
    draw_needle_area(&g_speed, 0.0f, &s_needle_rect_s);
    draw_needle_area(&g_tach,  0.0f, &s_needle_rect_t);

    /* 开机扫频：0 -> 满 -> 0，约 1 秒 */
    for (i = 0; i <= 24U; i++) {
        draw_needle_area(&g_speed, 240.0f * (float)i / 24.0f, &s_needle_rect_s);
        draw_needle_area(&g_tach,  8000.0f * (float)i / 24.0f, &s_needle_rect_t);
        HAL_Delay(9);
    }
    for (j = 24; j >= 0; j--) {
        draw_needle_area(&g_speed, 240.0f * (float)j / 24.0f, &s_needle_rect_s);
        draw_needle_area(&g_tach,  8000.0f * (float)j / 24.0f, &s_needle_rect_t);
        HAL_Delay(6);
    }
    s_needle_val_s = 0.0f;
    s_needle_val_t = 0.0f;

    draw_dynamic_all();
    s_last_tick = HAL_GetTick();
    s_state = DASH_ST_RUN;
    usb_printf("[SYS] engine ON\r\n");
}

static void power_off_sequence(void)
{
    LED_R_OFF(); LED_G_OFF(); LED_B_OFF();

    needles_to_zero();         /* 指针先落回 0 */
    demo_ignition_off();
    s_brake      = 0U;
    s_brake_prev = 0U;
    s_state      = DASH_ST_OFF;
    wipe_to_standby();         /* 亮屏自上而下擦成灰暗待机 */
    s_last_tick = HAL_GetTick();
    usb_printf("[SYS] engine OFF\r\n");
}

/* v3.0：点火/熄火/切皮肤收口——验证板（双击刹车/长按 1s）与正式版
 * （START 单击/长按 1s、MODE 单击）共用，行为与 v2.9 保持一致。 */
static void dash_power_on(void)
{
    if (s_skin == SKIN_RS) {
        demo_ignition_off();
        s_brake      = 0U;
        s_brake_prev = 0U;
        led_boot_flash();
        Rs_PowerOn();
        s_state     = DASH_ST_RUN;
        s_last_tick = HAL_GetTick();
        usb_printf("[SYS] engine ON (RS)\r\n");
    } else {
        power_on_sequence();
    }
}

static void dash_power_off(void)
{
    if (s_skin == SKIN_RS) {
        LED_R_OFF(); LED_G_OFF(); LED_B_OFF();
        Rs_PowerOff();
        demo_ignition_off();
        s_brake      = 0U;
        s_brake_prev = 0U;
        s_state      = DASH_ST_OFF;
        s_last_tick  = HAL_GetTick();
        usb_printf("[SYS] engine OFF (RS)\r\n");
    } else {
        power_off_sequence();
    }
}

static void dash_toggle_skin(void)
{
    s_skin = (s_skin == SKIN_RS) ? SKIN_VC : SKIN_RS;
    if (s_skin == SKIN_RS) Rs_Standby(); else draw_standby();
    usb_printf("[SKIN] %s\r\n", (s_skin == SKIN_RS) ? "RS" : "VC");
}

#if (BOARD_SELECT == BOARD_VALIDATION)
static uint8_t key_scan(uint32_t now)
{
    uint8_t raw   = (HAL_GPIO_ReadPin(GPIOC, GPIO_PIN_13) == GPIO_PIN_RESET) ? 0U : 1U;
    uint8_t press = 0U;

    if (raw != s_key_raw) {
        s_key_raw = raw;
        s_key_t   = now;
    } else if (((uint32_t)(now - s_key_t) >= 15U) && (s_key_stable != raw)) {
        s_key_stable = raw;
        if (raw == 0U) {
            press = 1U;
        }
    }
    return press;
}
#endif /* BOARD_SELECT == BOARD_VALIDATION */

static void turn_service(uint32_t now)
{
    if ((s_turn != 0U) && ((uint32_t)(now - s_turn_start) >= TURN_AUTO_OFF_MS)) {
        s_turn = 0U;
        usb_printf("[TURN] AUTO OFF\r\n");
    }
}

static void render_step(uint32_t now)
{
    float kmh = s_v * 3.6f;
    uint8_t blink;

    /* 转向灯自动熄灭：亮 5 下（5 x 900ms）后自动关 */
    turn_service(now);
    blink = (uint8_t)((s_turn != 0U) ? (((now - s_turn_start) / 450U) & 1U) : 0U);
    uint8_t fuel_i = (uint8_t)s_fuel;
    uint32_t odo_i = (uint32_t)s_odo;

    if (fabsf(kmh - s_needle_val_s) > 0.4f) {
        draw_needle_area(&g_speed, kmh, &s_needle_rect_s);
        s_needle_val_s = kmh;
    }
    if (fabsf(s_rpm - s_needle_val_t) > 12.0f) {
        draw_needle_area(&g_tach, s_rpm, &s_needle_rect_t);
        s_needle_val_t = s_rpm;
    }

    {
        uint16_t kmh_i = (uint16_t)(kmh + 0.5f);
        if (kmh_i != s_disp.speed) {
            draw_speed_digits(kmh_i);
            s_disp.speed = kmh_i;
        }
    }
    if (s_gear != s_disp.gear) {
        draw_gear(s_gear);
        s_disp.gear = s_gear;
    }
    if (fuel_i != s_disp.fuel) {
        draw_fuel(fuel_i);
        s_disp.fuel = fuel_i;
    }
    if (s_turn != s_disp.turn || (s_turn != 0U && blink != s_disp.blink)) {
        draw_turn(s_turn, (uint8_t)((s_turn != 0U) ? blink : 0U));
        s_disp.turn = s_turn;
        s_disp.blink = blink;
    }
    if (s_warn != s_disp.warn) {
        draw_warn(s_warn);
        s_disp.warn = s_warn;
    }
    if (s_brake != s_disp.brake) {
        draw_brake(s_brake);
        s_disp.brake = s_brake;
    }
    if (odo_i != s_disp.odo) {
        draw_odo(odo_i);
        s_disp.odo = odo_i;
    }

    /* 速度感 3.0：连续强度 t 驱动 条数/线长/粗细/颜色；>160km/h 起掺红；每帧刷新 */
    s_fx_act = s_fx_zones;
    s_fx_cnt = FX_ZONES;
    fx_set_strength((uint16_t)(kmh + 0.5f), (uint16_t)(s_rpm + 0.5f));
    draw_speed_fx();
}

/* ------------------------------------------------------------------ */
/* 对外接口                                                            */
/* ------------------------------------------------------------------ */

/* 声浪引擎只读快照（task-12）：只取当前车辆状态，不触发任何模型/UI 逻辑。
 * 主循环 AudioEngine_Poll() 以 8ms 限速调用，DMA 中断只读引擎内部状态。 */
void Dashboard_GetAudioState(dash_audio_state_t *out)
{
    float kmh;

    if (out == 0)
    {
        return;
    }
    out->rpm       = (uint16_t)(s_rpm + 0.5f);
    out->throttle  = (uint8_t)(s_throttle * 100.0f + 0.5f);
    out->gear      = s_gear;
    kmh            = s_v * 3.6f + 0.5f;
    out->speed_kmh = (uint8_t)((kmh > 255.0f) ? 255.0f : kmh);
    out->state     = (uint8_t)((s_state == DASH_ST_RUN) ? 1U : 0U);
    out->brake     = s_brake;
    out->turn      = s_turn;
}

void Dashboard_Init(lcd *plcd)
{
    s_lcd = plcd;

#if (BOARD_SELECT == BOARD_VALIDATION)
    /* 验证板：PC13 = 板载 USER KEY（输入上拉，按下为低） */
    {
        GPIO_InitTypeDef g = {0};
        __HAL_RCC_GPIOC_CLK_ENABLE();
        g.Pin   = KEY_BRAKE_PIN;
        g.Mode  = GPIO_MODE_INPUT;
        g.Pull  = BOARD_BTN_PULL;
        g.Speed = GPIO_SPEED_FREQ_LOW;
        HAL_GPIO_Init(KEY_BRAKE_PORT, &g);
    }

    /* EC11 编码器：A=PA6 / B=PA7 / PUSH=PB0（v2d DEV：PUSH 改为刹车） */
    Encoder_Init();
    /* v2d DEV：PA8 = 模式/VC-RS 切换键（上拉输入；未接时用长按刹车 1s 备用） */
    {
        GPIO_InitTypeDef g = {0};
        __HAL_RCC_GPIOA_CLK_ENABLE();
        g.Pin   = KM_MODE_PIN;
        g.Mode  = GPIO_MODE_INPUT;
        g.Pull  = GPIO_PULLUP;
        g.Speed = GPIO_SPEED_FREQ_LOW;
        HAL_GPIO_Init(KM_MODE_PORT, &g);
    }
#else
    /* 正式版：5 键 + 可选模式键（引脚映射见 board_config.h） */
    InputButtons_Init();
#endif

    gauge_prepare(&g_speed, G1_CX, G_CY, 240, 20, 20, 220, "km/h", 40, 3, 1);
    gauge_prepare(&g_tach,  G2_CX, G_CY, 8000, 1000, 1000, 6300, "GEAR", 1000, 1, 1000);

    /* 初始：灰暗待机（验证板双击 PC13 刹车启动；正式版 START 单击启动） */
    s_state      = DASH_ST_OFF;
#if (BOARD_SELECT == BOARD_VALIDATION)
    s_key_raw    = 1U;
    s_key_stable = 1U;
    s_key_t      = HAL_GetTick();
    s_last_press = 0U;
#endif
    s_fx_seed    = 0x1234567UL;
    s_fx_prev    = 0U;
    s_brake      = 0U;
    s_brake_prev = 0U;

    demo_reset();                       /* 初始化车辆/里程/油量（待机时不显示） */
    s_needle_rect_s = needle_bbox(&g_speed, 0.0f);
    s_needle_rect_t = needle_bbox(&g_tach, 0.0f);
    s_needle_val_s  = 0.0f;
    s_needle_val_t  = 0.0f;

    s_disp.speed = 0U;
    s_disp.gear  = s_gear;
    s_disp.fuel  = (uint8_t)s_fuel;
    s_disp.turn  = 0U;
    s_disp.blink = 0U;
    s_disp.warn  = 0U;
    s_disp.brake = 0U;
    s_disp.odo   = (uint32_t)s_odo;

    s_skin       = SKIN_VC;
#if (BOARD_SELECT == BOARD_VALIDATION)
    s_key_down_t = 0U;
    s_long_fired = 0U;
#endif
    Rs_Init(s_lcd);
#if (BOARD_SELECT == BOARD_VALIDATION)
    (void)dash_power_off;   /* v2d DEV：双击待机取消后该函数仅供 FORMAL 使用 */
    /* v2d DEV：PC13 改为油门、PB0 改为刹车 → 取消双击待机，上电直接点火进入行车 */
    dash_power_on();
#else
    draw_standby();
#endif
    s_last_tick = HAL_GetTick();
}

void Dashboard_Tick(void)
{
    uint32_t now;
    float    dt;
#if (BOARD_SELECT == BOARD_VALIDATION)
    uint8_t  press;
#else
    btn_events_t ev;
#endif

    if (!s_lcd) return;
    now = HAL_GetTick();

#if (BOARD_SELECT == BOARD_VALIDATION)
    press = key_scan(now);
#else
    /* 正式版：5 键消抖/事件；START 长按 2s = 请求 USB-DFU（实际跳转在 DFU_Tick） */
    InputButtons_Update(now);
    ev = InputButtons_TakeEvents();
    if (ev.start_long_dfu != 0U) {
        usb_printf("[KEY] START long 2s\r\n");
        DFU_Request("START-2s");
    }
#endif

    if (s_state == DASH_ST_OFF) {
#if (BOARD_SELECT == BOARD_VALIDATION)
        /* 长按 >=1s：切换表盘皮肤（只在未启动状态生效） */
        if (s_key_stable == 0U) {
            if (s_key_down_t == 0U) {
                s_key_down_t = now;
            } else if ((s_long_fired == 0U) &&
                       ((uint32_t)(now - s_key_down_t) >= 1000U)) {
                s_long_fired = 1U;
                s_last_press = now - 5000U;
                dash_toggle_skin();
            }
        } else {
            s_key_down_t = 0U;
            s_long_fired = 0U;
        }

        /* 待机：双击刹车 → 启动扫频 */
        if (press != 0U) {
            if ((uint32_t)(now - s_last_press) < 400U) {
                s_last_press = now - 5000U;      /* 消费掉，防止三击继续触发 */
                dash_power_on();
            } else {
                s_last_press = now;
            }
        }
#else
        /* 正式版待机：START 单击=点火；长按 1s / MODE 单击 = 切皮肤 */
        if ((ev.start_long_skin != 0U) || (ev.mode_click != 0U)) {
            dash_toggle_skin();
        }
        if (ev.start_click != 0U) {
            usb_printf("[KEY] START click -> engine ON\r\n");
            dash_power_on();
        }
#endif
        led_apply(now);
        return;
    }

#if (BOARD_SELECT == BOARD_VALIDATION)
    /* v2d DEV：PC13 已是油门，取消双击熄火；模式/VC-RS = PA8 单击（15ms 消抖）
     * 或长按刹车 PB0 >=1s 备用切换。 */
    (void)press;
    {
        uint8_t mraw = (HAL_GPIO_ReadPin(KM_MODE_PORT, KM_MODE_PIN) == GPIO_PIN_RESET) ? 1U : 0U;
        if (mraw != s_mode_prev) {
            s_mode_t = now;
            s_mode_prev = mraw;
        }
        if ((uint32_t)(now - s_mode_t) >= 15U) {
            if ((mraw != 0U) && (s_mode_stable == 0U)) {
                s_mode_stable = 1U;
                dash_toggle_skin();
            } else if (mraw == 0U) {
                s_mode_stable = 0U;
            }
        }
        {
            /* v3.3：刹车长按切皮肤（PA8 未装时的备份）——必须"停车 + 长按 3s"，
             * 否则正常刹车（>1s）会误切皮肤（2026-11-30 实机确认的缺陷，用户选方案 B）。 */
            uint8_t braw = (HAL_GPIO_ReadPin(KM_BRK_PORT, KM_BRK_PIN) == GPIO_PIN_RESET) ? 1U : 0U;
            if ((braw != 0U) && (s_v < 0.5f)) {
                if (s_brake_hold_t == 0U) {
                    s_brake_hold_t = now;
                } else if ((s_brake_hold_fired == 0U) &&
                           ((uint32_t)(now - s_brake_hold_t) >= 3000U)) {
                    s_brake_hold_fired = 1U;
                    usb_printf("[SKIN] brake-hold 3s @stop\r\n");
                    dash_toggle_skin();
                }
            } else {
                s_brake_hold_t = 0U;
                s_brake_hold_fired = 0U;
            }
        }
    }
#else
    /* 正式版行车中：START 单击 → 熄火待机（长按 2s 的 DFU 已在上面处理） */
    if (ev.start_click != 0U) {
        usb_printf("[KEY] START click -> engine OFF\r\n");
        dash_power_off();
        return;
    }
    /* 左右转按钮：单击切换、左右互斥——放在 25Hz 帧节流之前处理，
     * 否则事件会在“不到一帧”的调用里被丢弃（输入扫描是每次 Tick 都做的）。 */
    if (ev.turn_right != 0U) {
        s_turn = (s_turn == 2U) ? 0U : 2U;
        s_turn_start = now;
        usb_printf("[TURN] RIGHT %s\r\n", s_turn ? "ON" : "OFF");
    } else if (ev.turn_left != 0U) {
        s_turn = (s_turn == 1U) ? 0U : 1U;
        s_turn_start = now;
        usb_printf("[TURN] LEFT %s\r\n", s_turn ? "ON" : "OFF");
    }
#endif

    dt = (float)(now - s_last_tick) * 0.001f;
    if (dt * 1000.0f < (float)DASH_PERIOD_MS) return;
    if (dt > 0.25f) dt = 0.25f;
    s_last_tick = now;

    led_apply(now);

#if (BOARD_SELECT == BOARD_VALIDATION)
    /* v2d DEV：PB0（编码器按下）按住 = 刹车；PC13 改为油门 */
    Encoder_Update();
    s_brake = (uint8_t)(Encoder_ButtonDown() ? 1U : 0U);
#else
    /* 正式版：刹车按钮电平量 */
    s_brake = InputButtons_BrakeHeld();
#endif
    if (s_brake != s_brake_prev) {
        s_brake_prev = s_brake;
#if (BOARD_SELECT == BOARD_VALIDATION)
        usb_printf("[KEY] PB0 %s\r\n", s_brake ? "DOWN brake" : "UP");
#else
        usb_printf("[KEY] BRAKE %s\r\n", s_brake ? "DOWN" : "UP");
#endif
    }

#if (BOARD_SELECT == BOARD_VALIDATION)
    /* 编码器旋转：正转 = 右转向灯开/关，反转 = 左转向灯开/关（互斥） */
    Encoder_Update();
    {
        int8_t step = (int8_t)(Encoder_ReadStep() * ENC_DIR_SIGN);   /* v3：FORMAL rot180 取反，DEV +1 */
        if (step > 0) {
            s_turn = (s_turn == 2U) ? 0U : 2U;
            s_turn_start = now;
            usb_printf("[TURN] RIGHT %s\r\n", s_turn ? "ON" : "OFF");
        } else if (step < 0) {
            s_turn = (s_turn == 1U) ? 0U : 1U;
            s_turn_start = now;
            usb_printf("[TURN] LEFT %s\r\n", s_turn ? "ON" : "OFF");
        }
    }
#endif
    /* 正式版的转向按钮事件在帧节流之前处理（见上方 RUN 分流） */

    /* 编码器按键/正式版油门按钮 = 线性油门踏板：
     * 踏板深度 = 按住时长 × 速率（VC 约 0.83s 到底 / RS 约 0.63s 到底），
     * 轻点一下只有 10~20%，按住不放才到地板油；松开按衰减率回落。 */
    {
#if (BOARD_SELECT == BOARD_VALIDATION)
        /* v2d DEV：PC13 按住 = 油门（PB0 已改为刹车） */
        uint8_t down = (s_key_stable == 0U) ? 1U : 0U;
#else
        uint8_t down = InputButtons_ThrottleHeld();
#endif
        if (down != s_thr_down) {
            s_thr_down = down;
            if (down != 0U) {
                s_thr_t = now;
                usb_printf("[THR] DOWN\r\n");
            } else {
                s_thr_rel_t = now;
                usb_printf("[THR] UP %lums th=%u%%\r\n",
                           (unsigned long)(now - s_thr_t),
                           (unsigned)(s_throttle * 100.0f + 0.5f));
            }
        }
        {
            float up_rate = (s_skin == SKIN_RS) ? 1.1f : 0.8f;   /* 每秒加深（VC 1.25s 到底） */
            float dn_rate = (s_skin == SKIN_RS) ? 2.4f : 2.0f;   /* 每秒回落 */
            if (down != 0U) {
                s_throttle += up_rate * dt;
                if (s_throttle > 1.0f) s_throttle = 1.0f;
            } else {
                s_throttle -= dn_rate * dt;
                if (s_throttle < 0.0f) s_throttle = 0.0f;
            }
        }
    }

    demo_step(dt, now);
    turn_service(now);
    if (s_skin == SKIN_RS) {
        rs_view_t v;
        v.kmh    = (uint16_t)(s_v * 3.6f + 0.5f);
        v.rpm    = (uint16_t)(s_rpm + 0.5f);
        v.gear   = s_gear;
        v.fuel   = (uint8_t)s_fuel;
        v.turn   = s_turn;
        v.blink  = (uint8_t)((s_turn != 0U) ? (((now - s_turn_start) / 450U) & 1U) : 0U);
        v.warn   = s_warn;
        v.brake  = s_brake;
        v.th_pct = (uint8_t)(s_throttle * 100.0f);
        v.odo    = (uint32_t)s_odo;
        Rs_Tick(&v, now);
        /* RS 皮肤也叠加速度线；随后重绘顶部装饰（换挡灯/转向/警告/徽标） */
        s_fx_act = s_fx_zones_rs;
        s_fx_cnt = RS_FX_ZONES;
        fx_set_strength(v.kmh, v.rpm);
        draw_speed_fx();
        Rs_OverlayTop();
    } else {
        render_step(now);
    }

    /* USB CDC 日志：1 Hz 状态行 */
    if ((s_log_t == 0U) || ((uint32_t)(now - s_log_t) >= 1000U)) {
        s_log_t = (now != 0U) ? now : 1U;
        usb_printf("[DASH] t=%lu spd=%u rpm=%u gear=%u fuel=%u th=%u brk=%u turn=%u\r\n",
               (unsigned long)now,
               (unsigned)(s_v * 3.6f + 0.5f),
               (unsigned)(s_rpm + 0.5f),
               (unsigned)s_gear,
               (unsigned)s_fuel,
               (unsigned)(s_throttle * 100.0f + 0.5f),
               (unsigned)s_brake,
               (unsigned)s_turn);
    }
}
