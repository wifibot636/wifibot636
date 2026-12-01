/* rs_dash.c —— 奥迪 RS 风格“曲棍球棍”转速带仪表（320x172，v2.4 填充式）
 *
 * 几何（贴近原版参考图）：
 *   A(48,130) 起点（OFF）
 *   B(104,74) 45° 斜边
 *   C(120,60) 斜角过渡
 *   D(272,60) 横段末端（8000rpm）
 *   空心带：外轮廓 r9（白，>6300 红）+ 内芯 r7 挖空
 *   转速指示=从起点到当前转速“填满”内芯（白→红区红），不再用单根指针
 *   换挡灯竖排在左侧（x=15，7 颗），避开顶部速度线
 *   数字 1..3 在斜边左上，4..8 在横段上方（7/8 红）
 *   中央 2x 大车速 + km/h；右侧大号挡位 + GEAR；底部 ODO / OFF；左下 BRAKE
 */
#include "main.h"
#include "rs_dash.h"
#include <string.h>
#include <stdio.h>
#include <math.h>

extern const lcd_font lcd_fonts[];

#define F1206 (&lcd_fonts[FONT_1206])
#define F1608 (&lcd_fonts[FONT_1608])
#define F2412 (&lcd_fonts[FONT_2412])
#define F3216 (&lcd_fonts[FONT_3216])

#define RS_W        320
#define RS_H        172
#define RS_CV_MAX   (128 * 128)

/* 路径端点 */
#define RS_AX       48
#define RS_AY       130
#define RS_BX       104
#define RS_BY       74
#define RS_CX       120
#define RS_CY       60
#define RS_DX       272
#define RS_DY       60

#define RS_PATH_N   201
#define RS_REDRPM   6300U
#define RS_MAXRPM   8000U

#define RC_WHITE    0xFFFF
#define RC_RED      0xF800
#define RC_REDDK    0x6000
#define RC_BLACK    0x0000
#define RC_DIM      0x2104
#define RC_DIM2     0x2945
#define RC_REDDIM   0x4000
#define RC_REDDKD   0x4800
#define RC_AMBER    0xFD20
#define RC_GREEN    0x07E0

#define CSW(c)  ((uint16_t)((((uint16_t)(c)) << 8) | (((uint16_t)(c)) >> 8)))

typedef struct {
    int16_t  gx, gy, w, h;
    uint16_t *p;
} rcanvas;

static lcd     *s_lcd;
static uint16_t s_buf[RS_CV_MAX];
static uint8_t  s_dim;

static uint16_t s_rpm;
static uint16_t s_kmh;
static uint8_t  s_gear, s_turn, s_blink, s_warn, s_brake;
static uint32_t s_odo;

/* 路径表与数字位置 */
static int16_t  s_px[RS_PATH_N];
static int16_t  s_py[RS_PATH_N];
static int16_t  s_nx[9];
static int16_t  s_ny[9];
static uint8_t  s_nok[9];

/* 填充状态 */
static uint16_t s_fill_rpm;

/* 脏值缓存 */
static uint16_t s_last_kmh   = 0xFFFFU;
static uint8_t  s_last_gear  = 0xFFU;
static uint8_t  s_last_turn  = 0xFFU;
static uint8_t  s_last_blink = 0xFFU;
static uint8_t  s_last_warn  = 0xFFU;
static uint8_t  s_last_brake = 0xFFU;
static uint32_t s_last_odo   = 0xFFFFFFFFUL;

/* ------------------------------------------------------------------ */
static uint16_t c_out(void)  { return s_dim ? RC_DIM   : RC_WHITE; }
static uint16_t c_in(void)   { return RC_BLACK; }
static uint16_t c_red(void)  { return s_dim ? RC_REDDIM : RC_RED; }
static uint16_t c_redin(void){ return s_dim ? RC_REDDKD : RC_REDDK; }
static uint16_t c_text(void) { return s_dim ? RC_DIM2  : RC_WHITE; }
static uint16_t c_label(void){ return s_dim ? RC_DIM   : RC_DIM2; }
static uint16_t c_fill(void) { return s_dim ? RC_DIM   : 0xBDF7; }
static uint16_t c_fill_red(void) { return s_dim ? RC_REDDIM : RC_RED; }

/* ------------------------------------------------------------------ */
/* 基础绘图                                                           */
/* ------------------------------------------------------------------ */
static void rb(rcanvas *cv, int16_t gx, int16_t gy, int16_t w, int16_t h)
{
    int32_t n, i;
    cv->gx = gx; cv->gy = gy; cv->w = w; cv->h = h; cv->p = s_buf;
    if (w <= 0 || h <= 0 || (int32_t)w * h > RS_CV_MAX) {
        cv->w = 0; cv->h = 0; cv->p = 0;
        return;
    }
    n = (int32_t)w * h;
    for (i = 0; i < n; i++) s_buf[i] = CSW(RC_BLACK);
}

static void rpix(rcanvas *cv, int16_t ax, int16_t ay, uint16_t color)
{
    int16_t x = (int16_t)(ax - cv->gx);
    int16_t y = (int16_t)(ay - cv->gy);
    if (!cv->p || x < 0 || y < 0 || x >= cv->w || y >= cv->h) return;
    cv->p[(int32_t)y * cv->w + x] = CSW(color);
}

static void rspan(rcanvas *cv, int16_t ay, int16_t x0, int16_t x1, uint16_t color)
{
    int16_t x;
    for (x = x0; x <= x1; x++) rpix(cv, x, ay, color);
}

static void rrect(rcanvas *cv, int16_t x, int16_t y, int16_t w, int16_t h, uint16_t color)
{
    int16_t j;
    for (j = 0; j < h; j++) rspan(cv, (int16_t)(y + j), x, (int16_t)(x + w - 1), color);
}

static void rdisc(rcanvas *cv, int16_t cx, int16_t cy, int16_t r, uint16_t color)
{
    int16_t dy, dx;
    for (dy = -r; dy <= r; dy++) {
        dx = (int16_t)(sqrtf((float)(r * r - dy * dy)) + 0.5f);
        rspan(cv, (int16_t)(cy + dy), (int16_t)(cx - dx), (int16_t)(cx + dx), color);
    }
}

static void rchar(rcanvas *cv, int16_t x, int16_t y, char ch,
                  const lcd_font *f, uint16_t fg, uint8_t sc)
{
    const uint8_t *addr;
    uint16_t bpr, row, b, bit;
    uint8_t data;
    int16_t sx, sy;

    if (!cv->p || !f) return;
    if (ch < ' ' || ch > '~') ch = ' ';
    addr = &f->addr[(uint16_t)(ch - ' ') * f->bytes];
    bpr = (uint16_t)((f->width + 7) / 8);

    for (row = 0; row < f->height; row++) {
        for (b = 0; b < bpr; b++) {
            data = addr[row * bpr + b];
            for (bit = 0; bit < 8; bit++) {
                if ((uint16_t)(b * 8 + bit) >= f->width) break;
                if (data & 0x01) {
                    for (sy = 0; sy < sc; sy++)
                        for (sx = 0; sx < sc; sx++)
                            rpix(cv, (int16_t)(x + (int16_t)(b * 8 + bit) * sc + sx),
                                      (int16_t)(y + row * sc + sy), fg);
                }
                data = (uint8_t)(data >> 1);
            }
        }
    }
}

static void rtext(rcanvas *cv, int16_t x, int16_t y, const char *s,
                  const lcd_font *f, uint16_t fg)
{
    int16_t cx = x;
    while (*s) {
        rchar(cv, cx, y, *s++, f, fg, 1U);
        cx = (int16_t)(cx + f->width);
    }
}

static void rtext2(rcanvas *cv, int16_t cx, int16_t cy, const char *s,
                   const lcd_font *f, uint16_t fg, uint8_t sc)
{
    int16_t w = (int16_t)((int16_t)strlen(s) * f->width * sc);
    int16_t h = (int16_t)(f->height * sc);
    int16_t x = (int16_t)(cx - w / 2);
    int16_t y = (int16_t)(cy - h / 2);
    while (*s) {
        rchar(cv, x, y, *s++, f, fg, sc);
        x = (int16_t)(x + f->width * sc);
    }
}

static void rflush(rcanvas *cv)
{
    if (!cv->p || cv->w <= 0 || cv->h <= 0) return;
    lcd_set_address(s_lcd, (uint16_t)cv->gx, (uint16_t)cv->gy,
                    (uint16_t)(cv->gx + cv->w - 1), (uint16_t)(cv->gy + cv->h - 1));
    lcd_write_bulk(s_lcd->io, (uint8_t *)cv->p,
                   (uint32_t)cv->w * (uint32_t)cv->h * 2U);
}

/* ------------------------------------------------------------------ */
/* 路径                                                               */
/* ------------------------------------------------------------------ */
#define RS_LAB  79.195950f
#define RS_LBC  21.260292f
#define RS_LCD  152.0f
#define RS_LTOT (RS_LAB + RS_LBC + RS_LCD)

static void path_build(void)
{
    uint16_t i;
    float s, t, x, y;

    for (i = 0; i < RS_PATH_N; i++) {
        s = (float)i * RS_LTOT / (float)(RS_PATH_N - 1);
        if (s <= RS_LAB) {
            t = s / RS_LAB;
            x = RS_AX + ((float)RS_BX - RS_AX) * t;
            y = RS_AY + ((float)RS_BY - RS_AY) * t;
        } else if (s <= RS_LAB + RS_LBC) {
            t = (s - RS_LAB) / RS_LBC;
            x = RS_BX + ((float)RS_CX - RS_BX) * t;
            y = RS_BY + ((float)RS_CY - RS_BY) * t;
        } else {
            t = (s - RS_LAB - RS_LBC) / RS_LCD;
            x = RS_CX + ((float)RS_DX - RS_CX) * t;
            y = RS_CY;
        }
        s_px[i] = (int16_t)(x + 0.5f);
        s_py[i] = (int16_t)(y + 0.5f);
    }

    for (i = 0; i <= 8U; i++) {
        uint16_t idx = (uint16_t)((uint32_t)i * 1000U * (RS_PATH_N - 1) / RS_MAXRPM);
        int16_t x0 = s_px[idx], y0 = s_py[idx];
        if (i == 0U) { s_nok[i] = 0U; continue; }
        if (i <= 3U) {
            s_nx[i] = (int16_t)(x0 - 24);
            s_ny[i] = (int16_t)(y0 - 12);
        } else {
            s_nx[i] = (int16_t)(x0 - 5);
            s_ny[i] = (int16_t)(y0 - 28);
        }
        s_nok[i] = 1U;
    }
}

static uint16_t pt_idx(uint16_t rpm)
{
    if (rpm > RS_MAXRPM) rpm = RS_MAXRPM;
    return (uint16_t)((uint32_t)rpm * (RS_PATH_N - 1) / RS_MAXRPM);
}

/* 管身：全画（两遍，轮廓外 + 内芯空） */
static void tube_all(rcanvas *cv)
{
    uint16_t i;
    for (i = 0; i < RS_PATH_N; i++) {
        uint16_t rpm = (uint16_t)((uint32_t)i * RS_MAXRPM / (RS_PATH_N - 1));
        rdisc(cv, s_px[i], s_py[i], 9, (rpm >= RS_REDRPM) ? c_red() : c_out());
    }
    for (i = 0; i < RS_PATH_N; i++) {
        uint16_t rpm = (uint16_t)((uint32_t)i * RS_MAXRPM / (RS_PATH_N - 1));
        rdisc(cv, s_px[i], s_py[i], 7, (rpm >= RS_REDRPM) ? c_redin() : c_in());
    }
}

/* 管身：局部（按区域重画轮廓 + 内芯，内芯按 fill_rpm 决定填充颜色） */
static void tube_patch(rcanvas *cv, int16_t x0, int16_t y0, int16_t x1, int16_t y1,
                       uint16_t fill_rpm)
{
    uint16_t i;
    for (i = 0; i < RS_PATH_N; i++) {
        uint16_t rpm;
        if (s_px[i] + 10 < x0 || s_px[i] - 10 > x1 ||
            s_py[i] + 10 < y0 || s_py[i] - 10 > y1) continue;
        rpm = (uint16_t)((uint32_t)i * RS_MAXRPM / (RS_PATH_N - 1));
        rdisc(cv, s_px[i], s_py[i], 9, (rpm >= RS_REDRPM) ? c_red() : c_out());
    }
    for (i = 0; i < RS_PATH_N; i++) {
        uint16_t rpm;
        uint16_t col;
        if (s_px[i] + 10 < x0 || s_px[i] - 10 > x1 ||
            s_py[i] + 10 < y0 || s_py[i] - 10 > y1) continue;
        rpm = (uint16_t)((uint32_t)i * RS_MAXRPM / (RS_PATH_N - 1));
        if (rpm <= fill_rpm) {
            col = (rpm >= RS_REDRPM) ? c_fill_red() : c_fill();
        } else {
            col = (rpm >= RS_REDRPM) ? c_redin() : c_in();
        }
        rdisc(cv, s_px[i], s_py[i], 7, col);
    }
}

/* 数字重画（给局部刷新用） */
static void number_draw(rcanvas *cv, uint8_t i)
{
    if (i == 1U) rtext(cv, s_nx[i], s_ny[i], "1", F1608, (i >= 7U) ? c_red() : c_text());
    else if (i == 2U) rtext(cv, s_nx[i], s_ny[i], "2", F1608, c_text());
    else if (i == 3U) rtext(cv, s_nx[i], s_ny[i], "3", F1608, c_text());
    else if (i == 4U) rtext(cv, s_nx[i], s_ny[i], "4", F1608, c_text());
    else if (i == 5U) rtext(cv, s_nx[i], s_ny[i], "5", F1608, c_text());
    else if (i == 6U) rtext(cv, s_nx[i], s_ny[i], "6", F1608, c_text());
    else if (i == 7U) rtext(cv, s_nx[i], s_ny[i], "7", F1608, c_red());
    else if (i == 8U) rtext(cv, s_nx[i], s_ny[i], "8", F1608, c_red());
}

/* ------------------------------------------------------------------ */
/* 填充动画：把内芯从旧转速刷到新转速（局部重画，含数字补画）         */
/* ------------------------------------------------------------------ */
static void tach_update(uint16_t new_rpm)
{
    rcanvas cv;
    uint16_t old = s_fill_rpm;
    uint16_t i0, i1, i;
    int16_t x0, y0, x1, y1;

    if (new_rpm > RS_MAXRPM) new_rpm = RS_MAXRPM;
    if (new_rpm == old) return;

    i0 = pt_idx(old);
    i1 = pt_idx(new_rpm);
    if (i1 < i0) { uint16_t t = i0; i0 = i1; i1 = t; }

    x0 = s_px[i0]; x1 = s_px[i0];
    y0 = s_py[i0]; y1 = s_py[i0];
    for (i = i0; i <= i1; i++) {
        if (s_px[i] < x0) x0 = s_px[i];
        if (s_px[i] > x1) x1 = s_px[i];
        if (s_py[i] < y0) y0 = s_py[i];
        if (s_py[i] > y1) y1 = s_py[i];
    }
    x0 = (int16_t)(x0 - 11); y0 = (int16_t)(y0 - 11);
    x1 = (int16_t)(x1 + 11); y1 = (int16_t)(y1 + 11);
    if (x0 < 0) x0 = 0;
    if (y0 < 0) y0 = 0;
    if (x1 > RS_W - 1) x1 = (int16_t)(RS_W - 1);
    if (y1 > RS_H - 1) y1 = (int16_t)(RS_H - 1);

    /* 与数字/OFF/BRAKE 相交时，把刷新区扩到整块，保证字形完整 */
    for (i = 1U; i <= 8U; i++) {
        if (!s_nok[i]) continue;
        if (s_nx[i] + 8 < x0 || s_nx[i] > x1 || s_ny[i] + 16 < y0 || s_ny[i] > y1) continue;
        if (s_nx[i] < x0) x0 = s_nx[i];
        if ((int16_t)(s_nx[i] + 9) > x1) x1 = (int16_t)(s_nx[i] + 9);
        if (s_ny[i] < y0) y0 = s_ny[i];
        if ((int16_t)(s_ny[i] + 17) > y1) y1 = (int16_t)(s_ny[i] + 17);
    }
    {
        uint8_t hit_off = (uint8_t)(!((24 + 24 < x0) || (24 > x1) || (138 + 12 < y0) || (138 > y1)));
        uint8_t hit_brk = (uint8_t)(!((4 + 50 < x0) || (4 > x1) || (112 + 14 < y0) || (112 > y1)));
        if (hit_off) {
            if (24 < x0) x0 = 24;
            if (48 > x1) x1 = 48;
            if (138 < y0) y0 = 138;
            if (150 > y1) y1 = 150;
        }
        if (hit_brk) {
            if (4 < x0) x0 = 4;
            if (54 > x1) x1 = 54;
            if (112 < y0) y0 = 112;
            if (126 > y1) y1 = 126;
        }
        if (x0 < 0) x0 = 0;
        if (y0 < 0) y0 = 0;
        if (x1 > RS_W - 1) x1 = (int16_t)(RS_W - 1);
        if (y1 > RS_H - 1) y1 = (int16_t)(RS_H - 1);

        rb(&cv, x0, y0, (int16_t)(x1 - x0 + 1), (int16_t)(y1 - y0 + 1));
        if (!cv.p) { s_fill_rpm = new_rpm; return; }
        tube_patch(&cv, x0, y0, x1, y1, new_rpm);
        for (i = 1U; i <= 8U; i++) {
            if (!s_nok[i]) continue;
            if (s_nx[i] + 8 < x0 || s_nx[i] > x1 || s_ny[i] + 16 < y0 || s_ny[i] > y1) continue;
            number_draw(&cv, i);
        }
        if (hit_off) rtext(&cv, 24, 138, "OFF", F1206, c_label());
        if (hit_brk && s_brake) rtext(&cv, 6, 114, "BRAKE", F1206, RC_RED);
        rflush(&cv);
    }
    s_fill_rpm = new_rpm;
}

/* ------------------------------------------------------------------ */
/* 静态装饰                                                           */
/* ------------------------------------------------------------------ */
static void draw_badge(rcanvas *cv)
{
    rtext(cv, 4, 2, "RS", F1608, c_text());
    rrect(cv, 6, 18, 20, 2, c_red());
}

static void draw_shift_lights(rcanvas *cv, uint16_t rpm)
{
    static const uint16_t thr[7] = { 3600U, 4000U, 4400U, 4800U, 5200U, 5600U, 6000U };
    uint8_t i;
    uint8_t all_red = (uint8_t)((rpm >= RS_REDRPM) ? (s_blink ? 1U : 0U) : 0U);
    for (i = 0; i < 7U; i++) {
        uint16_t col;
        int16_t y = (int16_t)(40 + i * 13);
        if (all_red) col = RC_RED;
        else if (rpm >= thr[i]) col = (i < 4U) ? RC_GREEN : ((i == 4U) ? RC_AMBER : RC_RED);
        else col = RC_DIM;
        rrect(cv, 15, y, 9, 9, col);
    }
}

static void draw_warn(rcanvas *cv, uint8_t on)
{
    if (on) {
        rdisc(cv, 308, 10, 6, RC_RED);
        rrect(cv, 307, 7, 2, 4, RC_WHITE);
        rpix(cv, 307, 11, RC_WHITE);
        rpix(cv, 308, 11, RC_WHITE);
    } else {
        rdisc(cv, 308, 10, 6, RC_DIM2);
        rdisc(cv, 308, 10, 5, RC_BLACK);
    }
}

static void draw_turn(rcanvas *cv, uint8_t turn, uint8_t blink)
{
    uint16_t cl = (uint16_t)((turn == 1U && blink) ? RC_AMBER : RC_DIM2);
    uint16_t cr = (uint16_t)((turn == 2U && blink) ? RC_AMBER : RC_DIM2);
    rtext(cv, 100, 4, "<", F1608, cl);
    rtext(cv, 124, 4, ">", F1608, cr);
}

static void draw_static(rcanvas *cv)
{
    uint8_t i;
    tube_all(cv);
    draw_badge(cv);
    draw_shift_lights(cv, 0U);
    draw_warn(cv, 0U);
    draw_turn(cv, 0U, 0U);
    for (i = 1U; i <= 8U; i++) number_draw(cv, i);
    rtext(cv, 168, 142, "km/h", F1206, c_label());
    rtext(cv, 278, 134, "GEAR", F1206, c_label());
    rtext(cv, 20, 24, "RS MODE", F1206, c_label());
    rtext(cv, 24, 138, "OFF", F1206, c_label());
}

/* ------------------------------------------------------------------ */
/* 动态元素                                                           */
/* ------------------------------------------------------------------ */
static void draw_speed(rcanvas *cv, uint16_t kmh)
{
    char s[6];
    rb(cv, 116, 74, 120, 66);
    sprintf(s, "%u", (unsigned)kmh);
    rtext2(cv, 176, 106, s, F3216, RC_WHITE, 2U);
    rflush(cv);
}

static void draw_gear(rcanvas *cv, uint8_t gear)
{
    char s[2];
    rb(cv, 266, 84, 44, 50);
    s[0] = (char)('0' + ((gear > 9U) ? 9U : gear));
    s[1] = '\0';
    rtext2(cv, 290, 108, s, F2412, RC_WHITE, 2U);
    rflush(cv);
}

static void draw_odo(rcanvas *cv, uint32_t odo)
{
    char s[16];
    rb(cv, 100, 156, 80, 16);
    sprintf(s, "ODO %5lu", (unsigned long)odo);
    rtext(cv, 102, 156, s, F1206, c_label());
    rflush(cv);
}

static void draw_brake(rcanvas *cv, uint8_t on)
{
    rb(cv, 4, 112, 50, 14);
    if (on) rtext(cv, 6, 114, "BRAKE", F1206, RC_RED);
    rflush(cv);
}

static void draw_dynamic_all(void)
{
    rcanvas cv;

    s_fill_rpm = 0U;
    draw_speed(&cv, s_kmh);
    draw_gear(&cv, s_gear);
    draw_odo(&cv, s_odo);
    draw_brake(&cv, s_brake);

    rb(&cv, 96, 0, 56, 20);
    draw_turn(&cv, s_turn, s_blink);
    rflush(&cv);

    rb(&cv, 296, 0, 24, 20);
    draw_warn(&cv, s_warn);
    rflush(&cv);

    rb(&cv, 12, 38, 16, 96);
    draw_shift_lights(&cv, s_rpm);
    rflush(&cv);

    tach_update(s_rpm);
}

/* ------------------------------------------------------------------ */
/* 整屏（4 条 320x43 横带）                                           */
/* ------------------------------------------------------------------ */
static void screen_wipe_bright(void)
{
    rcanvas cv;
    int16_t y;
    for (y = 129; y >= 0; y = (int16_t)(y - 43)) {
        rb(&cv, 0, y, RS_W, 43);
        draw_static(&cv);
        rflush(&cv);
        HAL_Delay(14);
    }
}

static void screen_standby_band(void)
{
    rcanvas cv;
    int16_t y;
    s_dim = 1U;
    for (y = 0; y < RS_H; y = (int16_t)(y + 43)) {
        rb(&cv, 0, y, RS_W, 43);
        draw_static(&cv);
        rflush(&cv);
    }
    rb(&cv, 104, 150, 112, 16);
    rtext2(&cv, 160, 158, "2x BRAKE", F1206, RC_DIM, 1U);
    rflush(&cv);
    s_dim = 0U;
}

static void screen_wipe_standby(void)
{
    rcanvas cv;
    int16_t y;
    s_dim = 1U;
    for (y = 0; y < RS_H; y = (int16_t)(y + 43)) {
        rb(&cv, 0, y, RS_W, 43);
        draw_static(&cv);
        rflush(&cv);
        HAL_Delay(14);
    }
    rb(&cv, 104, 150, 112, 16);
    rtext2(&cv, 160, 158, "2x BRAKE", F1206, RC_DIM, 1U);
    rflush(&cv);
    s_dim = 0U;
}

/* ------------------------------------------------------------------ */
/* 对外接口                                                           */
/* ------------------------------------------------------------------ */
void Rs_Init(lcd *plcd)
{
    s_lcd = plcd;
    s_dim = 0U;
    s_fill_rpm = 0U;
    path_build();
}

void Rs_Standby(void)
{
    screen_standby_band();
}

void Rs_PowerOn(void)
{
    uint16_t rpm;
    rcanvas cv;

    lcd_fill(s_lcd, 0, 0, (uint16_t)(RS_W - 1), (uint16_t)(RS_H - 1), RC_BLACK);
    s_dim = 0U;
    screen_wipe_bright();

    s_fill_rpm = 0U;
    for (rpm = 0; rpm <= RS_MAXRPM; rpm = (uint16_t)(rpm + 400U)) {
        s_rpm = rpm;
        tach_update(rpm);
        rb(&cv, 12, 38, 16, 96);
        draw_shift_lights(&cv, rpm);
        s_blink = 1U;
        rflush(&cv);
        HAL_Delay(6);
    }
    s_blink = 0U;
    for (rpm = RS_MAXRPM; ; rpm = (uint16_t)(rpm - 400U)) {
        s_rpm = rpm;
        tach_update(rpm);
        rb(&cv, 12, 38, 16, 96);
        draw_shift_lights(&cv, rpm);
        rflush(&cv);
        if (rpm == 0U) break;
        HAL_Delay(6);
    }

    s_rpm = 0U;
    s_kmh = 0U;
    s_gear = 1U;
    s_odo = 0U;
    s_turn = 0U;
    s_warn = 0U;
    s_brake = 0U;
    s_fill_rpm = 0U;
    draw_dynamic_all();

    s_last_kmh = 0xFFFFU;
    s_last_gear = 0xFFU;
    s_last_turn = 0xFFU;
    s_last_blink = 0xFFU;
    s_last_warn = 0xFFU;
    s_last_brake = 0xFFU;
    s_last_odo = 0xFFFFFFFFUL;
}

void Rs_PowerOff(void)
{
    uint16_t rpm = s_rpm;
    uint8_t i;

    for (i = 0; i < 12U; i++) {
        rpm = (uint16_t)((uint32_t)rpm * 11U / 12U);
        s_rpm = rpm;
        tach_update(rpm);
        HAL_Delay(14);
    }
    s_rpm = 0U;
    s_fill_rpm = 0U;
    screen_wipe_standby();
}

void Rs_Tick(const rs_view_t *v, uint32_t now)
{
    rcanvas cv;
    uint16_t rpm = (uint16_t)((v->rpm > RS_MAXRPM) ? RS_MAXRPM : v->rpm);

    s_kmh = v->kmh;
    s_gear = v->gear;
    s_odo = v->odo;
    s_turn = v->turn;
    s_blink = v->blink;
    s_warn = v->warn;
    s_brake = v->brake;
    s_rpm = rpm;
    (void)now;

    if (v->kmh != s_last_kmh) { s_last_kmh = v->kmh; draw_speed(&cv, v->kmh); }
    if (v->gear != s_last_gear) { s_last_gear = v->gear; draw_gear(&cv, v->gear); }
    if (v->odo != s_last_odo) { s_last_odo = v->odo; draw_odo(&cv, v->odo); }
    if (v->brake != s_last_brake) { s_last_brake = v->brake; draw_brake(&cv, v->brake); }
    if (v->warn != s_last_warn) {
        s_last_warn = v->warn;
        rb(&cv, 296, 0, 24, 20);
        draw_warn(&cv, v->warn);
        rflush(&cv);
    }
    if (v->turn != s_last_turn || v->blink != s_last_blink) {
        s_last_turn = v->turn;
        s_last_blink = v->blink;
        rb(&cv, 96, 0, 56, 20);
        draw_turn(&cv, v->turn, v->blink);
        rflush(&cv);
    }
    rb(&cv, 12, 38, 16, 96);
    draw_shift_lights(&cv, rpm);
    rflush(&cv);

    tach_update(rpm);
}

void Rs_OverlayTop(void)
{
    rcanvas cv;

    rb(&cv, 4, 0, 30, 22);
    draw_badge(&cv);
    rflush(&cv);

    rb(&cv, 96, 0, 56, 20);
    draw_turn(&cv, s_turn, s_blink);
    rflush(&cv);

    rb(&cv, 296, 0, 24, 20);
    draw_warn(&cv, s_warn);
    rflush(&cv);

    rb(&cv, 96, 156, 80, 16);
    {
        char s[16];
        sprintf(s, "ODO %5lu", (unsigned long)s_odo);
        rtext(&cv, 102, 156, s, F1206, c_label());
    }
    rflush(&cv);

    if (s_brake) {
        rb(&cv, 4, 112, 50, 14);
        rtext(&cv, 6, 114, "BRAKE", F1206, RC_RED);
        rflush(&cv);
    }
}
