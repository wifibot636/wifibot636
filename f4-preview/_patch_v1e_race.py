# -*- coding: utf-8 -*-
# v1e 补丁：路边参照物显眼化（跨天空带绘制 / 加粗提亮 / 护栏与横纹）
# 用法: python _patch_v1e_race.py
import io, sys

P = r'E:\6_harness\car-edc\f4_vcp_dash\Src\race_demo.c'
s = io.open(P, encoding='utf-8').read()


def rep(old, new):
    global s
    n = s.count(old)
    assert n == 1, 'match %d for: %r' % (n, old[:80])
    s = s.replace(old, new)


def rep_between(start_marker, end_marker, new):
    global s
    i = s.find(start_marker)
    j = s.find(end_marker)
    assert i >= 0 and j > i, 'markers not found: %r %r' % (start_marker[:60], end_marker[:60])
    s = s[:i] + new + s[j:]


# ---------- 1) 配色 ----------
rep('''/* v1d：路边参照物 / 路面接缝 / 速度线 */
static const uint16_t C_POLE      = C(0x2A2C33);   /* 电线杆柱身 */
static const uint16_t C_POST      = C(0xD8D4C8);   /* 反光柱白段 */
static const uint16_t C_POST_RED  = C(0xC23A32);   /* 反光柱红段 */
static const uint16_t C_BUSH      = C(0x2C3626);   /* 灌木 */
static const uint16_t C_GUARD     = C(0x575C63);   /* 护栏/杆顶横担 */
static const uint16_t C_SEAM      = C(0x3E3E48);   /* 路面横向接缝 */
static const uint16_t C_SPEEDLINE = C(0xE8E8F0);   /* 高速近场速度线 */''',
'''/* v1d/v1e：路边参照物 / 路面接缝 / 速度线 */
static const uint16_t C_POLE      = C(0x2A2C33);   /* 电线杆柱身（暗色剪影，衬托夕阳） */
static const uint16_t C_POLE_ARM  = C(0x3A3D46);   /* 电线杆横担 */
static const uint16_t C_POST      = C(0xF0ECE0);   /* 反光柱白段（v1e 提亮） */
static const uint16_t C_POST_RED  = C(0xE0483C);   /* 反光柱红段（v1e 提亮） */
static const uint16_t C_BUSH      = C(0x2C3626);   /* 灌木 */
static const uint16_t C_GUARD     = C(0x6A7078);   /* 护栏横梁/立柱（v1e 提亮） */
static const uint16_t C_SEAM      = C(0x101014);   /* 路面横向接缝（v1e 加深） */
static const uint16_t C_SPEEDLINE = C(0xE8E8F0);   /* 高速近场速度线 */''')

# ---------- 2) 宏：动态区顶部 ----------
rep('#define RACE_OBJ_MAX       16\n',
    '#define RACE_OBJ_MAX       16\n#define RACE_DYN_TOP       16U      /* v1e：动态区从 y=16 起（天空带允许画电线杆） */\n')

# ---------- 3) 状态：脏区 ----------
rep('static road_obj_t s_objs[RACE_OBJ_MAX];\nstatic uint8_t    s_obj_n;\n',
    'static road_obj_t s_objs[RACE_OBJ_MAX];\nstatic uint8_t    s_obj_n;\n\n'
    '/* v1e：天际带脏区（本带对象实际写入的 x 范围；无对象则跳过推屏） */\n'
    'static int s_dirty_x0 = RW;\n'
    'static int s_dirty_x1 = -1;\n')

# ---------- 4) 地面行 / 路面叠加行（插在 A 柱叠加之前） ----------
rep('/* A 柱叠加（道路行）：动态区不再调用 cockpit_render，这里只补两侧 A 柱 */',
'''/* v1e：地面行（草地打底，不含路面；路面在路边物体之后叠加，保证物体不被覆盖） */
static void race_ground_row(int y, uint16_t *dst)
{
    int x;
    uint16_t grassc = s_row_grass[y - HORIZON];
    for (x = 0; x < RW; x++) dst[x] = grassc;
}

/* v1e：路面行叠加（路肩/边线/沥青/中央虚线；画在路边物体之上） */
static void race_road_row_overlay(int y, uint16_t *dst)
{
    int i = y - HORIZON;
    int center = (int)s_row_center[i];
    int halfw  = (int)s_row_halfw[i];
    int hw2    = halfw + 4;

    race_fill_span(dst, center - hw2, center - halfw - 1, s_row_shoulder[i]);
    race_fill_span(dst, center + halfw + 1, center + hw2, s_row_shoulder[i]);
    race_fill_span(dst, center - halfw, center - halfw + 1, C_LINE);
    race_fill_span(dst, center + halfw - 1, center + halfw, C_LINE);
    race_fill_span(dst, center - halfw + 2, center + halfw - 2, s_row_road[i]);
    if (s_row_dash[i] != 0U) race_fill_span(dst, center - 1, center + 1, C_LINE);
}

/* A 柱叠加（道路行）：动态区不再调用 cockpit_render，这里只补两侧 A 柱 */''')

# ---------- 5) 对象初始分布（让 D=120m 时近场有杆/柱/横纹） ----------
rep_between('static void race_objs_init(void)', 'static void race_objs_update(float dt, float v)',
'''static void race_objs_init(void)
{
    s_obj_n = 0U;
    /* v1e：电线杆 32m 一循环左右交替；初始相位使 D=120m 时两根杆在 2m/5m 近场 */
    race_obj_add(OBJ_POLE, 0U, 26.0f);
    race_obj_add(OBJ_POLE, 1U, 29.0f);
    /* 白红反光柱：15m 间距两侧；D=120m 时铺在 1/3/6/9/12/14m */
    race_obj_add(OBJ_POST, 0U, 1.0f);
    race_obj_add(OBJ_POST, 1U, 3.0f);
    race_obj_add(OBJ_POST, 0U, 6.0f);
    race_obj_add(OBJ_POST, 1U, 9.0f);
    race_obj_add(OBJ_POST, 0U, 12.0f);
    race_obj_add(OBJ_POST, 1U, 14.0f);
    /* 灌木 / 护栏：低频 */
    race_obj_add(OBJ_BUSH, 0U, 12.0f);
    race_obj_add(OBJ_BUSH, 1U, 29.0f);
    race_obj_add(OBJ_GUARD, 0U, 4.0f);
    race_obj_add(OBJ_GUARD, 1U, 22.0f);
    /* 路面横向接缝：20m 一道；D=120m 时 2/9/16m */
    race_obj_add(OBJ_SEAM, 0U, 2.0f);
    race_obj_add(OBJ_SEAM, 0U, 9.0f);
    race_obj_add(OBJ_SEAM, 0U, 16.0f);
}

''')

# ---------- 6) 脏区/对象像素写入 + 对象绘制重写 ----------
rep_between('static void race_obj_draw_one(int y0, int rows, const road_obj_t *o)',
            '/* 高速近场速度线（>120km/h，左右边缘白色短线） */',
'''/* v1e：重置本条带的脏区 */
static void race_dirty_reset(void)
{
    s_dirty_x0 = RW;
    s_dirty_x1 = -1;
}

/* v1e：对象像素写入（只落在当前带内），并记录当前带脏区 x 范围 */
static void race_obj_span(int y0, int rows, int x, int y, int w, uint16_t col)
{
    int yy = y - y0;
    int x0 = x, x1 = x + w - 1, k;
    uint16_t *dst;

    if ((yy < 0) || (yy >= rows) || (w <= 0)) return;
    if ((x1 < 0) || (x0 > RW - 1)) return;
    if (x0 < 0) x0 = 0;
    if (x1 > RW - 1) x1 = RW - 1;
    dst = &s_strip[yy * RW];
    for (k = x0; k <= x1; k++) dst[k] = col;
    if (x0 < s_dirty_x0) s_dirty_x0 = x0;
    if (x1 > s_dirty_x1) s_dirty_x1 = x1;
}

/* v1e：参照物绘制。允许跨越天空/草地带（y 从 RACE_DYN_TOP 起），
   电线杆高耸过地平线、反光柱加粗提亮、护栏带立柱、路面横纹加深。 */
static void race_obj_draw_one(int y0, int rows, const road_obj_t *o)
{
    float d = o->dist;
    float t, hw;
    int yb, center, xb, w, h, k, side;

    if ((d < 0.35f) || (d > 46.0f)) return;
    t = 1.0f / (0.60f * d + 0.90f);
    if (t > 0.95f) t = 0.95f;
    yb = HORIZON + (int)(PERS_ROWS * t + 0.5f);
    if (yb < HORIZON) yb = HORIZON;
    if (yb > ROAD_BOTTOM - 1) yb = ROAD_BOTTOM - 1;
    hw = 6.0f + 119.0f * t * sqrtf(t);
    center = 160 + (int)(s_curve * 90.0f * (1.0f - t) * (1.0f - t) + 0.5f);
    side = (o->side != 0U) ? 1 : -1;

    switch (o->type) {
    case OBJ_POLE: {
        int top, arm_w;
        xb = center + side * (int)(hw + 8.0f + 10.0f * t);
        h = (int)(125.0f * t + 0.5f);
        if (h < 4) h = 4;
        top = yb - h;
        if (top < (int)RACE_DYN_TOP) top = (int)RACE_DYN_TOP;
        w = 1 + (int)(4.0f * t);
        for (k = top; k <= yb; k++) race_obj_span(y0, rows, xb, k, w, C_POLE);
        arm_w = 3 + (int)(2.4f * t);
        if (arm_w > 5) arm_w = 5;
        k = top + 8;
        if (k <= yb) race_obj_span(y0, rows, xb - arm_w / 2, k, arm_w, C_POLE_ARM);
        break;
    }
    case OBJ_POST: {
        int off, rh;
        off = 6 + (int)(4.0f * t);                       /* 路缘外侧 2..6px（路肩外） */
        xb = center + side * (int)(hw + 4.0f + off);
        h = 2 + (int)(18.0f * t);
        if (h > 16) h = 16;
        w = (t > 0.35f) ? 3 : ((t > 0.18f) ? 2 : 1);
        for (k = yb - h; k <= yb; k++) race_obj_span(y0, rows, xb, k, w, C_POST);
        rh = (t > 0.35f) ? 3 : 2;                        /* 顶部红反光段 */
        if (rh > h) rh = h;
        for (k = yb - h; k < yb - h + rh; k++) race_obj_span(y0, rows, xb, k, w, C_POST_RED);
        break;
    }
    case OBJ_BUSH: {
        h = (int)(16.0f * t + 1.0f);
        w = (int)(12.0f * t + 2.0f);
        for (k = 0; k < h; k++) {
            int yy = yb - h + 1 + k;
            int ww = w - (k % 3) * (w / 4);
            race_obj_span(y0, rows, xb - ww / 2, yy, ww, C_BUSH);
        }
        break;
    }
    case OBJ_GUARD: {
        int gx0, gx1, rh, posth;
        h = (int)(8.0f * t + 2.0f);                      /* 梁高（近 6~9px） */
        w = (int)(hw * 1.18f + 4.0f);                    /* 连续几米的横梁 */
        if (side > 0) { gx0 = center + (int)(hw * 1.02f); gx1 = gx0 + w; }
        else          { gx1 = center - (int)(hw * 1.02f); gx0 = gx1 - w; }
        rh = (t > 0.30f) ? 2 : 1;                        /* 横梁 1~2px */
        for (k = 0; k < rh; k++) race_obj_span(y0, rows, gx0, yb - h + k, gx1 - gx0, C_GUARD);
        posth = h + 4;                                   /* 立柱 */
        race_obj_span(y0, rows, gx0 + 1, yb - posth, 2, C_GUARD);
        race_obj_span(y0, rows, gx1 - 3, yb - posth, 2, C_GUARD);
        break;
    }
    default: { /* OBJ_SEAM：路面横向接缝（画在路面之后，近处 2~3px，远处 1px） */
        int halfw = (int)s_row_halfw[yb - HORIZON];
        int x0 = center - halfw + 2;
        int x1 = center + halfw - 2;
        int th = (t > 0.35f) ? 3 : ((t > 0.18f) ? 2 : 1);
        if (x1 <= x0) break;
        for (k = 0; k < th; k++) {
            if ((yb - k) < HORIZON) break;
            race_obj_span(y0, rows, x0, yb - k, x1 - x0, C_SEAM);
        }
        break;
    }
    }
}

/* v1e：分两批绘制——先杆/柱/灌木/护栏（路面之前），后接缝（路面之后） */
static void race_objs_draw_kind(int y0, int rows, uint8_t want_seam)
{
    uint8_t i;
    for (i = 0U; i < s_obj_n; i++) {
        const road_obj_t *o = &s_objs[i];
        uint8_t is_seam = (uint8_t)((o->type == OBJ_SEAM) ? 1U : 0U);
        if (is_seam == want_seam) race_obj_draw_one(y0, rows, o);
    }
}

''')

# ---------- 7) 横带渲染：天空/地面 -> 物体 -> 道路 -> 接缝 -> 车/速度线/A柱 ----------
rep_between('static void race_render_band_dynamic(int y0, int rows)',
            '/* ==== v1d：一帧横带推屏（整宽或仪表屏窗口；返回字节数） ==================== */',
'''static void race_render_band_dynamic(int y0, int rows)
{
    int r;

    /* 1) 静态天空 / 草地地面（路面稍后叠加）/ 仪表台缓存 */
    for (r = 0; r < rows; r++) {
        int y = y0 + r;
        uint16_t *dst = &s_strip[r * RW];
        if (y < HORIZON) race_draw_sky_row(y, dst);
        else if (y < ROAD_BOTTOM) race_ground_row(y, dst);
        else memcpy(dst, s_bottom_bg[y - ROAD_BOTTOM], (size_t)RW * 2U);
    }

    race_dirty_reset();
    if (y0 < ROAD_BOTTOM) {
        /* 2) 路边物体（可跨越天空/草地带；记录脏区供天际带推屏） */
        race_objs_draw_kind(y0, rows, 0U);
        /* 3) 路面叠加（在物体之上，避免杆脚被草地吃掉） */
        for (r = 0; r < rows; r++) {
            int y = y0 + r;
            if ((y >= HORIZON) && (y < ROAD_BOTTOM)) race_road_row_overlay(y, &s_strip[r * RW]);
        }
        /* 4) 路面横纹（在路面之上） */
        race_objs_draw_kind(y0, rows, 1U);
        /* 5) 速度线 / AI 车 / A 柱（只在道路区） */
        if ((y0 + rows) > HORIZON) {
            race_speed_lines_draw(y0, rows);
            race_cars_overlay(y0, rows);
            race_apillar_road(y0, rows);
        }
    }
    if ((y0 + rows) > ROAD_BOTTOM) race_cluster_dynamic(y0, rows);
}

''')

# ---------- 8) Race_Loop：从 RACE_DYN_TOP 起渲；天际带只推脏区 ----------
rep('''        /* v1d：道路区整宽横带（y=64..117）+ 仪表屏窗口横带（y=118..171, x=28..291） */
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
        }''',
'''        /* v1e：天际带 y=16..63（只推对象脏区）+ 道路区整宽 y=64..117 + 仪表屏窗口 y=118..171 */
        for (y0b = (int)RACE_DYN_TOP; y0b < ROAD_BOTTOM; y0b += BAND_H) {
            int rows = ((y0b + BAND_H) <= ROAD_BOTTOM) ? BAND_H : (ROAD_BOTTOM - y0b);
            uint32_t t0;
            bands++;
            t0 = DWT->CYCCNT;
            race_render_band_dynamic(y0b, rows);
            draw_cyc += DWT->CYCCNT - t0;
            t0 = DWT->CYCCNT;
            if ((y0b + rows) <= HORIZON) {
                if (s_dirty_x1 >= s_dirty_x0) {
                    px += race_flush_band(y0b, rows, s_dirty_x0, s_dirty_x1) / 2U;
                }
            } else {
                px += race_flush_band(y0b, rows, 0, RW - 1) / 2U;
            }
            spi_cyc += DWT->CYCCNT - t0;
            race_poll_inputs();
        }''')

io.open(P, 'w', encoding='utf-8', newline='').write(s)
print('patched -> %d bytes' % len(s.encode('utf-8')))
