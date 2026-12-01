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
#include "lcd.h"
#include "lcd_port.h"
#include "main.h"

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
#define C_BG             0x08C7u    /* 深藏青 */
#define C_RING           0x06FFu    /* 外圈青 */
#define C_RING2          0x029Fu    /* 内圈暗青 */
#define C_TICK           0xFFFFu    /* 刻度白 */
#define C_LABEL          0xC618u    /* 数字灰 */
#define C_NEEDLE         0xF81Fu    /* 指针粉 */
#define C_RED            0xF800u    /* 红区/警告 */
#define C_YEL            0xFFE0u    /* 转向灯/装饰 */
#define C_GRN            0x07E0u
#define C_GRAY           0x8410u
#define C_DIM            0x4208u    /* 熄灭的灯 */
#define C_FUEL           0x0FE0u    /* 油量条 */
#define C_WHITE          0xFFFFu

/* 两个圆表：cx=74 / 246, cy=88, 外圈半径 62 */
#define G1_CX            74
#define G2_CX            246
#define G_CY             88

#define R_RING           59          /* 外表盘圆环带中心半径（带宽约 6px） */
#define R_RING2          30          /* 内圈细线半径 */
#define R_TICK_OUT       55
#define R_TICK_MAJ       48
#define R_TICK_MIN       52
#define R_LABEL          41
#define R_NDL_IN         30
#define R_NDL_OUT        55

#define MAX_TICK         32
#define MAX_LABEL        16

#define CV_MAX           (128 * 128)

#define CSW(c)  ((uint16_t)((((uint16_t)(c)) << 8) | (((uint16_t)(c)) >> 8)))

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
    return -135.0f + 270.0f * (v / (float)vmax);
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
        tk->x1 = (int16_t)(cx + (int16_t)lroundf((float)R_TICK_OUT * sa));
        tk->y1 = (int16_t)(cy - (int16_t)lroundf((float)R_TICK_OUT * ca));
        tk->x0 = (int16_t)(cx + (int16_t)lroundf((float)r_in * sa));
        tk->y0 = (int16_t)(cy - (int16_t)lroundf((float)r_in * ca));
        tk->color = (v >= redline) ? C_RED : C_TICK;
    }

    for (v = 0; v <= vmax && g->n_label < MAX_LABEL; v = (uint16_t)(v + label_step)) {
        lv = (label_div > 1U) ? (uint16_t)(v / label_div) : v;
        a = val2deg(vmax, (float)v);
        sa = sinf(a * D2R);
        ca = cosf(a * D2R);
        lb = &g->labels[g->n_label++];
        lb->x = (int16_t)(cx + (int16_t)lroundf((float)R_LABEL * sa));
        lb->y = (int16_t)(cy - (int16_t)lroundf((float)R_LABEL * ca));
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
    float a, sa, ca;

    /* 外圈：每 2 度一个半径 3 的圆点；红线区变红 */
    for (i = 0; i <= 135; i++) {
        uint16_t col;
        a = -135.0f + 2.0f * (float)i;
        col = ((a + 0.001f) >= red_deg) ? C_RED : C_RING;
        sa = sinf(a * D2R);
        ca = cosf(a * D2R);
        cv_disc(cv, (int16_t)(ox + lroundf((float)R_RING * sa)),
                    (int16_t)(oy - lroundf((float)R_RING * ca)), 3, CSW(col));
    }

    /* 内圈细线：每 2 度一个像素 */
    for (i = 0; i <= 135; i++) {
        a = -135.0f + 2.0f * (float)i;
        sa = sinf(a * D2R);
        ca = cosf(a * D2R);
        cv_pix(cv, (int16_t)(ox + lroundf((float)R_RING2 * sa)),
                   (int16_t)(oy - lroundf((float)R_RING2 * ca)), CSW(C_RING2));
    }

    /* 刻度 */
    for (i = 0; i < (int16_t)g->n_tick; i++) {
        cv_line(cv,
                (int16_t)(ox + g->ticks[i].x0), (int16_t)(oy + g->ticks[i].y0),
                (int16_t)(ox + g->ticks[i].x1), (int16_t)(oy + g->ticks[i].y1),
                2, CSW(g->ticks[i].color));
    }

    /* 数字 */
    for (i = 0; i < (int16_t)g->n_label; i++) {
        cv_text_center(cv,
                       (int16_t)(ox + g->labels[i].x), (int16_t)(oy + g->labels[i].y),
                       g->labels[i].text, &lcd_fonts[FONT_1206], C_LABEL, C_BG);
    }

    /* 中央单位/档位标签 */
    cv_text_center(cv, ox, (int16_t)(oy + 20), g->unit, &lcd_fonts[FONT_1206], C_LABEL, C_BG);
}

/* 指针：从 R_NDL_IN 指向 R_NDL_OUT，带锥形 */
static void gauge_needle(canvas *cv, const gauge_t *g, float value)
{
    int16_t ox = (int16_t)(g->cx - cv->gx);
    int16_t oy = (int16_t)(g->cy - cv->gy);
    float deg = val2deg(g->vmax, value);
    float a = deg * D2R;
    float sa = sinf(a), ca = cosf(a);
    int16_t t;

    for (t = R_NDL_IN; t <= R_NDL_OUT; t += 2) {
        float w = 2.2f - 1.4f * (float)(t - R_NDL_IN) / (float)(R_NDL_OUT - R_NDL_IN);
        int16_t px = (int16_t)(ox + (int16_t)lroundf((float)t * sa));
        int16_t py = (int16_t)(oy - (int16_t)lroundf((float)t * ca));
        int16_t dx = (int16_t)lroundf(w * ca);
        int16_t dy = (int16_t)lroundf(w * sa);
        cv_line(cv, (int16_t)(px - dx), (int16_t)(py - dy),
                    (int16_t)(px + dx), (int16_t)(py + dy), 2, CSW(C_NEEDLE));
    }
}

/* 指针包围盒（全局坐标），留 3px 余量 */
static rect_t needle_bbox(const gauge_t *g, float value)
{
    float a = val2deg(g->vmax, value) * D2R;
    float sa = sinf(a), ca = cosf(a);
    float w = 3.0f;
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
static uint32_t s_log_t;         /* USB CDC 日志节拍 */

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
            cv_flush(&cv, s_lcd);
        }
        cv_begin(&cv, nr.x, nr.y, nr.w, nr.h, C_BG);
        gauge_face(&cv, g);
        gauge_needle(&cv, g, value);
        cv_flush(&cv, s_lcd);
    } else if (ur.w > 0 && ur.h > 0) {
        cv_begin(&cv, ur.x, ur.y, ur.w, ur.h, C_BG);
        gauge_face(&cv, g);
        gauge_needle(&cv, g, value);
        cv_flush(&cv, s_lcd);
    }
    *last = nr;
}

static void draw_speed_digits(uint16_t kmh)
{
    canvas cv;
    rect_t r = rect_make((int16_t)(G1_CX - 22), (int16_t)(G_CY - 14), 44, 28);
    char buf[4];

    if (kmh > 240) kmh = 240;
    fmt_digits(buf, kmh, 3);
    cv_begin(&cv, r.x, r.y, r.w, r.h, C_BG);
    gauge_face(&cv, &g_speed);
    cv_text_center(&cv, (int16_t)(G1_CX - r.x), (int16_t)(G_CY - r.y), buf,
                   &lcd_fonts[FONT_2412], C_WHITE, C_BG);
    cv_flush(&cv, s_lcd);
}

static void draw_gear(uint8_t gear)
{
    canvas cv;
    rect_t r = rect_make((int16_t)(G2_CX - 12), (int16_t)(G_CY - 22), 24, 42);
    char buf[2];

    buf[0] = (char)('0' + gear);
    buf[1] = '\0';
    cv_begin(&cv, r.x, r.y, r.w, r.h, C_BG);
    gauge_face(&cv, &g_tach);
    cv_text_center(&cv, (int16_t)(G2_CX - r.x), (int16_t)(G_CY - 2 - r.y), buf,
                   &lcd_fonts[FONT_3216], C_WHITE, C_BG);
    cv_flush(&cv, s_lcd);
}

static void draw_fuel(uint8_t pct)
{
    canvas cv;
    rect_t r = rect_make(148, 40, 24, 76);
    int16_t h;

    if (pct > 100) pct = 100;
    cv_begin(&cv, r.x, r.y, r.w, r.h, C_BG);
    cv_text_center(&cv, 12, 8, "FUEL", &lcd_fonts[FONT_1206], C_LABEL, C_BG);
    /* 外框 x 154..166 / y 58..112（本地 6..18 / 18..72） */
    cv_rect(&cv, 6, 18, 13, 55, CSW(C_GRAY));
    cv_rect(&cv, 7, 19, 11, 53, CSW(C_BG));
    h = (int16_t)((53 * (int16_t)pct) / 100);
    if (h > 0) {
        cv_rect(&cv, 7, (int16_t)(19 + (53 - h)), 11, h, CSW(C_FUEL));
    }
    cv_flush(&cv, s_lcd);
}

static void draw_turn(uint8_t turn, uint8_t on)
{
    canvas cv;
    rect_t r = rect_make(140, 18, 40, 20);
    uint16_t cl = (uint16_t)(((turn == 1) && on) ? C_YEL : C_DIM);
    uint16_t cr = (uint16_t)(((turn == 2) && on) ? C_YEL : C_DIM);
    uint16_t csl = CSW(cl);
    uint16_t csr = CSW(cr);

    cv_begin(&cv, r.x, r.y, r.w, r.h, C_BG);
    /* 本地坐标：左箭头 (2..12, 3..15)，右箭头 (28..38, 3..15) */
    cv_line(&cv, 12, 9, 2, 9, 3, csl);
    cv_line(&cv, 2, 9, 9, 3, 3, csl);
    cv_line(&cv, 2, 9, 9, 15, 3, csl);

    cv_line(&cv, 28, 9, 38, 9, 3, csr);
    cv_line(&cv, 38, 9, 31, 3, 3, csr);
    cv_line(&cv, 38, 9, 31, 15, 3, csr);
    cv_flush(&cv, s_lcd);
}

static void draw_warn(uint8_t on)
{
    canvas cv;
    rect_t r = rect_make(288, 10, 22, 22);
    uint16_t col = on ? C_RED : C_DIM;

    cv_begin(&cv, r.x, r.y, r.w, r.h, C_BG);
    cv_disc(&cv, 11, 10, 5, CSW(col));
    if (on) {
        cv_disc(&cv, 11, 10, 2, CSW(C_WHITE));
    }
    cv_flush(&cv, s_lcd);
}

static void draw_odo(uint32_t odo)
{
    canvas cv;
    rect_t r = rect_make(140, 104, 40, 44);
    char buf[6];

    fmt_digits(buf, odo % 100000UL, 5);
    cv_begin(&cv, r.x, r.y, r.w, r.h, C_BG);
    cv_text_center(&cv, 20, 6, "ODO", &lcd_fonts[FONT_1206], C_LABEL, C_BG);
    cv_text_center(&cv, 20, 24, buf, &lcd_fonts[FONT_1608], C_LABEL, C_BG);
    cv_flush(&cv, s_lcd);
}

static void draw_brand(void)
{
    canvas cv;
    rect_t r = rect_make(140, 148, 40, 16);

    cv_begin(&cv, r.x, r.y, r.w, r.h, C_BG);
    cv_text_center(&cv, 20, 8, "EDC-1", &lcd_fonts[FONT_1206], C_DIM, C_BG);
    cv_flush(&cv, s_lcd);
}

/* 刹车指示：画在速度表下方的空白区（x 18..62, y 150..168） */
static void draw_brake(uint8_t on)
{
    canvas cv;
    rect_t r = rect_make(18, 150, 44, 18);

    cv_begin(&cv, r.x, r.y, r.w, r.h, C_BG);
    if (on) {
        cv_text_center(&cv, 22, 9, "BRAKE", &lcd_fonts[FONT_1608], C_RED, C_BG);
    }
    cv_flush(&cv, s_lcd);
}

static void draw_deco(void)
{
    canvas cv;
    rect_t r = rect_make(2, 14, 14, 34);
    int16_t i;

    cv_begin(&cv, r.x, r.y, r.w, r.h, C_BG);
    for (i = 0; i < 3; i++) {
        cv_rect(&cv, (int16_t)(2 + i * 4), 4, 2, 10, CSW(C_YEL));
    }
    cv_flush(&cv, s_lcd);
}

static void draw_gauge_full(const gauge_t *g, float value)
{
    canvas cv;
    rect_t r = rect_make((int16_t)(g->cx - 64), (int16_t)(g->cy - 64), 128, 128);

    cv_begin(&cv, r.x, r.y, r.w, r.h, C_BG);
    gauge_face(&cv, g);
    gauge_needle(&cv, g, value);
    cv_flush(&cv, s_lcd);
}

/* 屏幕边界标记：首次上板时用来核对 LCD_ROTATE_90 与实际坐标是否一致。
 * 正常应能看到完整一圈细边 + 四角亮点；若只有两三条边/错位，说明
 * MADCTL 或 address offset 需要调整（改 lcd_core.c 里的 lcd_cfg_xxx 表）。 */
static void draw_screen_marks(void)
{
    int16_t x, y;

    lcd_fill(s_lcd, 0, 0, SCREEN_W - 1, 0, C_RING2);
    lcd_fill(s_lcd, 0, SCREEN_H - 1, SCREEN_W - 1, SCREEN_H - 1, C_RING2);
    lcd_fill(s_lcd, 0, 0, 0, SCREEN_H - 1, C_RING2);
    lcd_fill(s_lcd, SCREEN_W - 1, 0, SCREEN_W - 1, SCREEN_H - 1, C_RING2);

    for (y = 0; y < 3; y++) {
        for (x = 0; x < 3; x++) {
            lcd_fill(s_lcd, (uint16_t)(2 + x), (uint16_t)(2 + y),
                     (uint16_t)(2 + x), (uint16_t)(2 + y), C_YEL);
            lcd_fill(s_lcd, (uint16_t)(SCREEN_W - 5 + x), (uint16_t)(2 + y),
                     (uint16_t)(SCREEN_W - 5 + x), (uint16_t)(2 + y), C_YEL);
            lcd_fill(s_lcd, (uint16_t)(2 + x), (uint16_t)(SCREEN_H - 5 + y),
                     (uint16_t)(2 + x), (uint16_t)(SCREEN_H - 5 + y), C_YEL);
            lcd_fill(s_lcd, (uint16_t)(SCREEN_W - 5 + x), (uint16_t)(SCREEN_H - 5 + y),
                     (uint16_t)(SCREEN_W - 5 + x), (uint16_t)(SCREEN_H - 5 + y), C_YEL);
        }
    }
}

/* ------------------------------------------------------------------ */
/* 演示车辆模型：2.0T I4 + 6MT，28s 循环                               */
/* ------------------------------------------------------------------ */
#define GEAR_COUNT      6
#define FINAL_DRIVE     4.10f
#define WHEEL_R         0.31f
#define VEHICLE_MASS    1450.0f
#define VEHICLE_CDA     0.66f
#define VEHICLE_CRR     0.012f
#define ENGINE_REDLINE  6300.0f

static const float s_ratio[GEAR_COUNT] = {
    3.545f, 1.913f, 1.286f, 0.969f, 0.816f, 0.673f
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
    s_t0 = HAL_GetTick();
}

/* 28s 循环脚本：怠速→起步→拉转→巡航→刹车→再加速→刹停→怠速 */
static void demo_step(float dt, uint32_t now)
{
    float t = (float)(now - s_t0) * 0.001f;
    float ph = fmodf(t, 28.0f);
    float th = 0.0f, br = 0.0f;
    float wheel_rev, target, torque, force, resist, acc;

    if (ph < 2.0f) {
        th = 0.0f;
    } else if (ph < 6.0f) {
        th = (ph - 2.0f) / 4.0f;           /* 起步：油门渐深 */
    } else if (ph < 9.0f) {
        th = 1.0f;                          /* 拉到红线，自动升挡 */
    } else if (ph < 11.5f) {
        th = 0.35f;                         /* 巡航 */
    } else if (ph < 14.0f) {
        br = 0.65f;                         /* 刹车 + 降挡 */
    } else if (ph < 17.0f) {
        th = 0.80f;                         /* 再加速 */
    } else if (ph < 19.5f) {
        br = 0.90f;                         /* 刹停 */
    } else {
        th = 0.0f;                          /* 怠速 */
    }

    /* PC13 板载按键：按下 = 全力刹车（覆盖脚本刹车量） */
    if (s_brake) {
        br = 1.0f;
    }

    wheel_rev = s_v / (2.0f * DASH_PI * WHEEL_R);           /* 轮子 rev/s */
    target = wheel_rev * s_ratio[s_gear - 1] * FINAL_DRIVE * 60.0f;

    /* 1 挡起步：半联动，转速先顶起来 */
    if (s_gear == 1 && th > 0.02f && target < 1500.0f) {
        target = 900.0f + 2400.0f * th;
    }
    if (target < 800.0f) target = 800.0f;
    s_rpm += (target - s_rpm) * (1.0f - expf(-9.0f * dt));

    /* 自动换挡（演示用，方便看表针扫过全量程） */
    if (s_rpm > 6050.0f && s_gear < GEAR_COUNT) {
        s_gear++;
    }
    if (s_rpm < 1350.0f && s_gear > 1 && th < 0.05f) {
        s_gear--;
    }

    /* 发动机扭矩 → 驱动力 */
    if (th < 0.02f) {
        torque = -25.0f;                                    /* 松油：发动机制动 */
    } else {
        torque = 110.0f + 250.0f * th;
        if (s_rpm > 4500.0f) {
            torque *= 1.0f - (s_rpm - 4500.0f) / 1800.0f * 0.25f;
        }
        if (s_rpm > 6250.0f) {
            torque *= 0.2f;                                 /* 断油 */
        }
    }
    force = torque * s_ratio[s_gear - 1] * FINAL_DRIVE * 0.92f / WHEEL_R;
    resist = 0.5f * 1.225f * VEHICLE_CDA * s_v * s_v
           + VEHICLE_CRR * VEHICLE_MASS * 9.81f
           + br * 9000.0f;

    acc = (force - resist) / VEHICLE_MASS;
    if (acc > 5.5f) acc = 5.5f;                             /* 轮胎抓地限制 */
    if (acc < -9.0f) acc = -9.0f;
    s_v += acc * dt;
    if (s_v < 0.0f) s_v = 0.0f;

    /* 里程 / 油量 / 转向灯 / 警告灯 */
    s_odo += s_v * dt / 1000.0f;
    s_fuel -= dt * 0.003f;
    if (s_fuel < 0.0f) s_fuel = 0.0f;

    {
        float ph2 = fmodf(t, 12.0f);
        if (ph2 < 2.0f) {
            s_turn = 0;
        } else if (ph2 < 6.0f) {
            s_turn = 1;                                     /* 左 */
        } else if (ph2 < 8.0f) {
            s_turn = 0;
        } else {
            s_turn = 2;                                     /* 右 */
        }
    }
    s_warn = (s_rpm > 6200.0f) ? 1 : 0;
}

static void render_step(uint32_t now)
{
    float kmh = s_v * 3.6f;
    uint8_t blink = (uint8_t)((now / 450U) & 1U);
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
}

/* ------------------------------------------------------------------ */
/* 对外接口                                                            */
/* ------------------------------------------------------------------ */
void Dashboard_Init(lcd *plcd)
{
    uint16_t i;

    s_lcd = plcd;

    /* PC13 = 板载 USER KEY：输入上拉，按下为低 */
    {
        GPIO_InitTypeDef g = {0};
        __HAL_RCC_GPIOC_CLK_ENABLE();
        g.Pin = GPIO_PIN_13;
        g.Mode = GPIO_MODE_INPUT;
        g.Pull = GPIO_PULLUP;
        g.Speed = GPIO_SPEED_FREQ_LOW;
        HAL_GPIO_Init(GPIOC, &g);
    }

    /* 速度表：刻度每 20，数字每 40（172 高的屏上数字间距才够） */
    gauge_prepare(&g_speed, G1_CX, G_CY, 240, 20, 10, 220, "km/h", 40, 3, 1);
    gauge_prepare(&g_tach,  G2_CX, G_CY, 8000, 1000, 500, 6300, "GEAR", 1000, 1, 1000);

    lcd_fill(plcd, 0, 0, SCREEN_W - 1, SCREEN_H - 1, C_BG);
    draw_screen_marks();

    /* 静态层 */
    draw_gauge_full(&g_speed, 0.0f);
    draw_gauge_full(&g_tach, 0.0f);
    draw_deco();

    s_needle_rect_s = needle_bbox(&g_speed, 0.0f);
    s_needle_rect_t = needle_bbox(&g_tach, 0.0f);
    s_needle_val_s = 0.0f;
    s_needle_val_t = 0.0f;

    /* 开机扫表动画：两表指针 0→满→0，约 1 秒 */
    for (i = 0; i <= 20; i++) {
        draw_needle_area(&g_speed, 240.0f * (float)i / 20.0f, &s_needle_rect_s);
        draw_needle_area(&g_tach,  8000.0f * (float)i / 20.0f, &s_needle_rect_t);
        HAL_Delay(10);
    }
    {
        int16_t j;
        for (j = 20; j >= 0; j--) {
            draw_needle_area(&g_speed, 240.0f * (float)j / 20.0f, &s_needle_rect_s);
            draw_needle_area(&g_tach,  8000.0f * (float)j / 20.0f, &s_needle_rect_t);
            HAL_Delay(8);
        }
    }
    s_needle_val_s = 0.0f;
    s_needle_val_t = 0.0f;

    /* 复位演示模型并画初始动态层 */
    demo_reset();
    s_disp.speed = 0;
    s_disp.rpm = (uint16_t)s_rpm;
    s_disp.gear = s_gear;
    s_disp.fuel = (uint8_t)s_fuel;
    s_disp.turn = 0;
    s_disp.blink = 0;
    s_disp.warn = 0;
    s_disp.brake = 0;
    s_disp.odo = (uint32_t)s_odo;

    draw_speed_digits(0);
    draw_gear(s_gear);
    draw_fuel((uint8_t)s_fuel);
    draw_turn(0, 0);
    draw_warn(0);
    draw_odo((uint32_t)s_odo);
    draw_brand();

    s_last_tick = HAL_GetTick();
}

void Dashboard_Tick(void)
{
    uint32_t now;
    float dt;

    if (!s_lcd) return;
    now = HAL_GetTick();
    dt = (float)(now - s_last_tick) * 0.001f;
    if (dt * 1000.0f < (float)DASH_PERIOD_MS) return;
    if (dt > 0.25f) dt = 0.25f;
    s_last_tick = now;

    /* PC13 按键 → 刹车 */
    s_brake = (HAL_GPIO_ReadPin(GPIOC, GPIO_PIN_13) == GPIO_PIN_RESET) ? 1U : 0U;
    if (s_brake != s_brake_prev) {
        s_brake_prev = s_brake;
        printf("[KEY] PC13 %s\r\n", s_brake ? "DOWN brake" : "UP");
    }

    demo_step(dt, now);
    render_step(now);

    /* USB CDC 日志：1 Hz 状态行 */
    if ((s_log_t == 0U) || ((uint32_t)(now - s_log_t) >= 1000U)) {
        s_log_t = (now != 0U) ? now : 1U;
        printf("[DASH] t=%lu spd=%u rpm=%u gear=%u fuel=%u brk=%u turn=%u\r\n",
               (unsigned long)now,
               (unsigned)(s_v * 3.6f + 0.5f),
               (unsigned)(s_rpm + 0.5f),
               (unsigned)s_gear,
               (unsigned)s_fuel,
               (unsigned)s_brake,
               (unsigned)s_turn);
    }
}
