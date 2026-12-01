# v1h: fix sky-band ghost stripes (flush prev|current dirty union) + skip empty sky bands
#      + full-band flush when dirty > 60% + cheaper sky drawing (star row table)
#      + road base: fill only grass sides (overlay fills road)
import io

P = r'E:\6_harness\car-edc\f4_vcp_dash\Src\race_demo.c'
s = io.open(P, encoding='utf-8').read()


def rep(old, new, tag):
    global s
    n = s.count(old)
    assert n == 1, (tag, n)
    s = s.replace(old, new)
    print('patched:', tag)


# 1) 宏：天空带数量
rep(
    "#define RACE_SPEEDLINE_KMH 120.0f\n",
    "#define RACE_SPEEDLINE_KMH 120.0f\n"
    "#define RACE_SKY_BANDS     6        /* v1h：(HORIZON - RACE_DYN_TOP)/BAND_H = (64-16)/8 */\n",
    'macro RACE_SKY_BANDS',
)

# 2) 天际带上一帧脏区（并集推屏，清残影）
rep(
    "static int s_dirty_x0 = RW;\nstatic int s_dirty_x1 = -1;\n",
    "static int s_dirty_x0 = RW;\nstatic int s_dirty_x1 = -1;\n"
    "/* v1h：每条天空带上一次的脏区；推屏用 本帧∪上一帧 的并集，\n"
    " * 否则对象移走后，旧位置不会被当前脏区覆盖 -> 屏上留下规则竖条残影。 */\n"
    "static int s_sky_prev_x0[RACE_SKY_BANDS] = {RW, RW, RW, RW, RW, RW};\n"
    "static int s_sky_prev_x1[RACE_SKY_BANDS] = {-1, -1, -1, -1, -1, -1};\n",
    'prev dirty arrays',
)

# 3) 星星按行预分组
rep(
    "static const uint8_t s_star_y[STAR_COUNT] = {12, 26,  8,  20,   6,  30,  14,  24,   9,  28,  16,  22, 34,  35};\n",
    "static const uint8_t s_star_y[STAR_COUNT] = {12, 26,  8,  20,   6,  30,  14,  24,   9,  28,  16,  22, 34,  35};\n"
    "/* v1h：星星按行预分组（每行最多 2 颗），race_draw_sky_row 不再逐像素扫 14 颗 */\n"
    "static uint16_t s_star_row_x[HORIZON][2];\n"
    "static uint8_t  s_star_row_n[HORIZON];\n",
    'star row arrays',
)

# 4) build_sky 末尾填充按行星星表
rep(
    "        s_mtn_far[y]  = (uint8_t)clampi((int)hf, 3, 24);\n"
    "        s_mtn_near[y] = (uint8_t)clampi((int)hn, 2, 18);\n"
    "    }\n"
    "}\n",
    "        s_mtn_far[y]  = (uint8_t)clampi((int)hf, 3, 24);\n"
    "        s_mtn_near[y] = (uint8_t)clampi((int)hn, 2, 18);\n"
    "    }\n"
    "\n"
    "    /* v1h：星星按行预分组 */\n"
    "    for (y = 0; y < HORIZON; y++) s_star_row_n[y] = 0U;\n"
    "    for (y = 0; y < (int)STAR_COUNT; y++) {\n"
    "        uint8_t yy = s_star_y[y];\n"
    "        if (s_star_row_n[yy] < 2U) {\n"
    "            s_star_row_x[yy][s_star_row_n[yy]] = s_star_x[y];\n"
    "            s_star_row_n[yy]++;\n"
    "        }\n"
    "    }\n"
    "}\n",
    'build sky star rows',
)

# 5) race_draw_sky_row：去掉逐像素星扫，行尾按表覆盖
rep(
    "        if (y < 40) {\n"
    "            uint8_t k;\n"
    "            for (k = 0U; k < STAR_COUNT; k++) {\n"
    "                if ((s_star_y[k] == y) && (s_star_x[k] == x)) { c = C_STAR; break; }\n"
    "            }\n"
    "        }\n"
    "        dst[x] = c;\n"
    "    }\n"
    "}\n",
    "        dst[x] = c;\n"
    "    }\n"
    "    /* v1h：星星按行表覆盖（每行 0~2 颗，避免逐像素扫 14 颗） */\n"
    "    if (y < 40) {\n"
    "        uint8_t k, n = s_star_row_n[y];\n"
    "        for (k = 0U; k < n; k++) dst[s_star_row_x[y][k]] = C_STAR;\n"
    "    }\n"
    "}\n",
    'sky row stars',
)

# 6) 道路行基底：只填草地两侧（overlay 填路面，省像素写）；顺带删除不再使用的 race_ground_row
rep(
    "/* v1e：地面行（草地打底，不含路面；路面在路边物体之后叠加，保证物体不被覆盖） */\n"
    "static void race_ground_row(int y, uint16_t *dst)\n"
    "{\n"
    "    int x;\n"
    "    uint16_t grassc = s_row_grass[y - HORIZON];\n"
    "    for (x = 0; x < RW; x++) dst[x] = grassc;\n"
    "}\n"
    "\n",
    "",
    'remove race_ground_row',
)

rep(
    "        if (y < HORIZON) race_draw_sky_row(y, dst);\n"
    "        else if (y < ROAD_BOTTOM) race_ground_row(y, dst);\n"
    "        else memcpy(dst, s_bottom_bg[y - ROAD_BOTTOM], (size_t)RW * 2U);\n",
    "        if (y < HORIZON) {\n"
    "            race_draw_sky_row(y, dst);\n"
    "        } else if (y < ROAD_BOTTOM) {\n"
    "            /* v1h：草地只填路两侧，路面交给 race_road_row_overlay（省约一半像素写） */\n"
    "            int i = y - HORIZON;\n"
    "            int c = (int)s_row_center[i];\n"
    "            int hw2 = (int)s_row_halfw[i] + 4;\n"
    "            uint16_t gc = s_row_grass[i];\n"
    "            race_fill_span(dst, 0, c - hw2 - 1, gc);\n"
    "            race_fill_span(dst, c + hw2 + 1, RW - 1, gc);\n"
    "        } else {\n"
    "            memcpy(dst, s_bottom_bg[y - ROAD_BOTTOM], (size_t)RW * 2U);\n"
    "        }\n",
    'road base grass spans',
)

# 7) 对象-天空带存在性掩码 + 重写 race_stream_sky（并集脏区 / 空带跳过 / >60% 整带推）
sky_old = (
    "/* 天际带：静态为主，只把对象脏区推屏（阻塞小包，不进 DMA） */\n"
    "static uint32_t race_stream_sky(uint32_t *bands, uint32_t *draw_cyc)\n"
    "{\n"
    "    uint32_t px = 0U;\n"
    "    int y0b, rows;\n"
    "\n"
    "    for (y0b = (int)RACE_DYN_TOP; y0b < HORIZON; y0b += BAND_H) {\n"
    "        uint32_t t0;\n"
    "        rows = ((y0b + BAND_H) <= HORIZON) ? BAND_H : (HORIZON - y0b);\n"
    "        (*bands)++;\n"
    "        t0 = DWT->CYCCNT;\n"
    "        race_render_band_dynamic(y0b, rows);\n"
    "        *draw_cyc += DWT->CYCCNT - t0;\n"
    "        if (s_dirty_x1 >= s_dirty_x0) {\n"
    "            px += race_flush_band(y0b, rows, s_dirty_x0, s_dirty_x1) / 2U;\n"
    "        }\n"
    "        race_poll_inputs();\n"
    "    }\n"
    "    return px;\n"
    "}\n"
)
sky_new = """/* v1h：本帧哪些天空带含路边对象（用与 race_obj_draw_one 一致的投影/高度估算，
 * 只用于"整带是否可跳过渲染"；宁多算不漏算，多刷一条静态天空带无副作用）。 */
static void race_sky_band_mask(uint8_t *mask)
{
    uint8_t i;
    int bi;

    for (bi = 0; bi < RACE_SKY_BANDS; bi++) mask[bi] = 0U;
    for (i = 0U; i < s_obj_n; i++) {
        const road_obj_t *o = &s_objs[i];
        float d = o->dist;
        float t;
        int yb, top, h;

        if ((d < 0.35f) || (d > 46.0f)) continue;
        if (o->type == OBJ_SEAM) continue;             /* 横纹只在路面带 */
        t = 1.0f / (0.60f * d + 0.90f);
        if (t > 0.95f) t = 0.95f;
        yb = HORIZON + (int)(PERS_ROWS * t + 0.5f);
        if (yb < HORIZON) yb = HORIZON;
        if (yb > (int)ROAD_BOTTOM - 1) yb = (int)ROAD_BOTTOM - 1;
        switch (o->type) {
        case OBJ_POLE:  h = (int)(150.0f * t + 0.5f); break;
        case OBJ_POST:  h = 2 + (int)(18.0f * t); break;
        case OBJ_BUSH:  h = (int)(16.0f * t + 1.0f); break;
        case OBJ_GUARD: h = (int)(8.0f * t + 2.0f); break;
        default:        h = 1; break;
        }
        if (h < 4) h = 4;
        top = yb - h;
        if (top < (int)RACE_DYN_TOP) top = (int)RACE_DYN_TOP;
        for (bi = 0; bi < RACE_SKY_BANDS; bi++) {
            int y0b = (int)RACE_DYN_TOP + bi * BAND_H;
            if ((yb >= y0b) && (top <= (y0b + BAND_H - 1))) mask[bi] = 1U;
        }
    }
}

/* 天际带：静态为主；只在"本帧/上一帧有对象"的带重画+推屏。
 * 推屏范围 = 本帧脏区 ∪ 上一帧脏区（清掉对象移走后留在屏上的残影）；>60% 全宽时整带一次 bulk。 */
static uint32_t race_stream_sky(uint32_t *bands, uint32_t *draw_cyc)
{
    uint32_t px = 0U;
    uint8_t mask[RACE_SKY_BANDS];
    int bi;

    race_sky_band_mask(mask);
    for (bi = 0; bi < RACE_SKY_BANDS; bi++) {
        int y0b = (int)RACE_DYN_TOP + bi * BAND_H;
        int rows = ((y0b + BAND_H) <= HORIZON) ? BAND_H : (HORIZON - y0b);
        uint32_t t0;
        int c0, c1, p0, p1, u0, u1;

        if (rows <= 0) break;
        p0 = s_sky_prev_x0[bi];
        p1 = s_sky_prev_x1[bi];
        if ((mask[bi] == 0U) && (p1 < p0)) {
            /* 本带无对象、上一帧也无残影：整带跳过（不渲染不推屏） */
            continue;
        }
        (*bands)++;
        t0 = DWT->CYCCNT;
        race_render_band_dynamic(y0b, rows);
        *draw_cyc += DWT->CYCCNT - t0;

        c0 = s_dirty_x0;
        c1 = s_dirty_x1;
        if ((c1 >= c0) || (p1 >= p0)) {
            if ((c1 >= c0) && (p1 >= p0)) {
                u0 = (c0 < p0) ? c0 : p0;
                u1 = (c1 > p1) ? c1 : p1;
            } else if (c1 >= c0) {
                u0 = c0; u1 = c1;
            } else {
                u0 = p0; u1 = p1;
            }
            if (((u1 - u0 + 1) * 100) > (RW * 60)) {
                px += race_flush_band(y0b, rows, 0, RW - 1) / 2U;
            } else {
                px += race_flush_band(y0b, rows, u0, u1) / 2U;
            }
        }
        s_sky_prev_x0[bi] = c0;
        s_sky_prev_x1[bi] = c1;
        race_poll_inputs();
    }
    return px;
}
"""
rep(sky_old, sky_new, 'race_stream_sky v1h')

io.open(P, 'w', encoding='utf-8', newline='\n').write(s)
print('done bytes=', len(s))
