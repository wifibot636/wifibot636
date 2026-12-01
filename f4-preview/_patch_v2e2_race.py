# -*- coding: utf-8 -*-
# v2e rev2：可见距离 100m + 雾混；逐行曲率积分（curve_tab 每 1m int8）；世界距离条纹；
#            AI 分车道速度带 + 弱橡皮筋 + APPROACH/BLOCKED 打灯减速
import io, sys

P = r'E:\6_harness\car-edc\f4_vcp_dash\Src\race_demo.c'
s = io.open(P, encoding='utf-8').read()
n0 = len(s)
steps = []

def rep(tag, old, new, cnt=1):
    global s
    c = s.count(old)
    if c != cnt:
        print('FAIL [%s] count=%d expected=%d' % (tag, c, cnt)); print(old[:400]); sys.exit(2)
    s = s.replace(old, new, cnt); steps.append(tag)

# ---------- 1) 宏 ----------
rep('macros_cull',
'#define RACE_AI_CULL_M         45.0f      /* 超过该距离不绘制（避免地平线像素点） */',
'#define RACE_AI_CULL_M         100.0f     /* v2e2：视距画到 100m（与雾混，避免 45m 凭空冒车） */')

rep('macros_new',
'''#define RACE_AI_KIND_SEDAN     0U
#define RACE_AI_KIND_TRUCK     1U
''',
'''#define RACE_AI_KIND_SEDAN     0U
#define RACE_AI_KIND_TRUCK     1U
/* v2e2：分车道速度带（内/中/外）与弱橡皮筋 */
#define RACE_AI_SPD_INNER_MIN  28.0f
#define RACE_AI_SPD_INNER_MAX  38.0f
#define RACE_AI_SPD_MID_MIN    22.0f
#define RACE_AI_SPD_MID_MAX    30.0f
#define RACE_AI_SPD_OUTER_MIN  18.0f
#define RACE_AI_SPD_OUTER_MAX  24.0f
#define RACE_AI_RUBBER_K       0.12f      /* 弱橡皮筋：目标速度最多 ±12% */
#define RACE_AI_APPROACH_M     25.0f      /* P0-3：同车道前车 <25m -> 打灯变道 */
#define RACE_AI_BLOCK_M        10.0f      /* <10m 无路 -> BLOCKED */
#define RACE_AI_BLOCK_DECEL    4.0f       /* 被挡减速 m/s^2 */
/* v2e2：逐米曲率表 + 逐行曲率积分（1m int8，±0.85 -> ±85） */
#define RACE_CURVE_TAB_LEN     2048
#define RACE_CURVE_OFF_N       131
#define RACE_CURVE_MAX_M       130.0f
#define RACE_CURVE_PX          0.023f     /* 曲率积分 -> 像素偏移比例 */
''')

# ---------- 2) 状态 ----------
rep('state_curve_tab',
'''static float    s_hill_off_f;     /* 山丘视差低通 */
''',
'''static float    s_hill_off_f;     /* 山丘视差低通 */
/* v2e2：逐米曲率表 + 逐行积分偏移 + AI 行为状态 */
static int8_t   s_curve_tab[RACE_CURVE_TAB_LEN];
static float    s_curve_off_tab[RACE_CURVE_OFF_N];
static uint8_t  s_car_gear_state[3];   /* 0=cruise 1=approach 2=blocked */
static int8_t   s_car_signal[3];       /* -1/0/+1 打灯方向 */
''')

# ---------- 3) 生成曲率表 / 偏移查询（插在动态行参数前） ----------
rep('curve_tab_fn',
'''/* ---- 动态行参数（每帧重算） ------------------------------------------------ */
static void race_prep_rows(void)
{
    int i;

    for (i = 0; i < ROAD_ROWS; i++) {
        float t = (float)i / PERS_ROWS;
        float hw = (6.0f + 119.0f * t * sqrtf(t)) * s_track_w;   /* v2e：路宽缓慢变化 */
        float off = s_curve * 90.0f * (1.0f - t) * (1.0f - t);
        /* v2d：相机随 s_car_x 横移；v2e：抖动按距离衰减，地平线不再横移 */
        int   center = 160 + (int)off + (int)((float)s_view_dx * (1.0f - t) * (1.0f - t))
                       - (int)(s_car_x * hw);
        int   halfw  = (int)(hw + 0.5f);
        float z = 1.0f / (t + 0.02f);
        uint16_t tw, grass, road, sh;

        s_row_center[i] = (int16_t)clampi(center, 0, RW - 1);
        s_row_halfw[i]  = (int16_t)clampi(halfw, 1, RW);
        s_row_dash[i]   = (uint8_t)((((int)(z * 0.85f)) & 1) == 0);

        tw = (uint16_t)(int)(t * 255.0f);
        grass = mix565(P_GRASS_FAR, P_GRASS_NEAR, tw);
        road  = mix565(P_ROAD_FAR, P_ROAD_NEAR, tw);
        sh    = (((int)(z * 0.55f)) & 1) ? P_SHOULDER_W : P_SHOULDER_R;

        /* v2c：夜色调 + 指数距离雾（地平线附近更浓） */
        grass = mix565(grass, C(0x0E0C14), 22);
        road  = mix565(road, C(0x0E0C14), 22);
        sh    = mix565(sh, C(0x0E0C14), 20);
        if (i < 20) {
            float k = 1.0f - (float)i / 20.0f;
            uint16_t fw = (uint16_t)(int)(k * k * 235.0f);
            grass = mix565(grass, P_FOG, fw);
            road  = mix565(road, P_FOG, fw);
            sh    = mix565(sh, P_FOG, fw);
        }
        s_row_grass[i]    = CSW16(grass);
        s_row_road[i]     = CSW16(road);
        s_row_shoulder[i] = CSW16(sh);
    }
}
''',
'''/* ---- v2e2：赛道曲率表（直道 80~160m / 弯道 缓入40+保持80~120+缓出40，反 S 由直道隔开） ---- */
static void race_curve_tab_build(void)
{
    static uint16_t seed = 0x2F17U;
    int pos = 0;
    seed = 0x2F17U;
    while (pos < RACE_CURVE_TAB_LEN) {
        int len, m, hold, sign;
        float amp;
        len = 80 + (int)(seed % 81U);
        for (m = 0; m < len && pos < RACE_CURVE_TAB_LEN; m++) s_curve_tab[pos++] = 0;
        seed = (uint16_t)(seed * 25173U + 13849U);
        {
            uint16_t r = seed % 3U;
            amp = (r == 0U) ? 0.30f : ((r == 1U) ? 0.55f : 0.85f);
        }
        sign = ((seed & 0x0100U) != 0U) ? 1 : -1;
        hold = 80 + (int)((seed >> 5) % 41U);
        for (m = 0; m < 40 && pos < RACE_CURVE_TAB_LEN; m++) {
            float k = amp * (float)m / 40.0f * (float)sign;
            s_curve_tab[pos++] = (int8_t)(k * 100.0f);
        }
        for (m = 0; m < hold && pos < RACE_CURVE_TAB_LEN; m++) {
            s_curve_tab[pos++] = (int8_t)(amp * (float)sign * 100.0f);
        }
        for (m = 0; m < 40 && pos < RACE_CURVE_TAB_LEN; m++) {
            float k = amp * (1.0f - (float)m / 40.0f) * (float)sign;
            s_curve_tab[pos++] = (int8_t)(k * 100.0f);
        }
        seed = (uint16_t)(seed * 25173U + 13849U);
    }
}

static float race_curve_at(float d)
{
    int i;
    if (d <= 0.0f) return 0.0f;
    i = (int)((s_dist_m + d)) % RACE_CURVE_TAB_LEN;
    return (float)s_curve_tab[i] * 0.01f;
}

static float race_curve_off(float d)
{
    int   i;
    float f;
    if (d <= 0.0f) return 0.0f;
    if (d >= (float)(RACE_CURVE_OFF_N - 1)) return s_curve_off_tab[RACE_CURVE_OFF_N - 1];
    i = (int)d;
    f = d - (float)i;
    return s_curve_off_tab[i] * (1.0f - f) + s_curve_off_tab[i + 1] * f;
}

/* ---- 动态行参数（每帧重算；v2e2：逐行曲率积分 + 世界距离条纹） ------------ */
static void race_prep_rows(void)
{
    int i;
    float slope = 0.0f;
    float xo = 0.0f;

    /* 先按 1m 积分曲率表：偏移 = ∫∫k，得到 0..130m 的横向像素偏移 */
    for (i = 0; i < RACE_CURVE_OFF_N; i++) {
        float k = (float)s_curve_tab[(int)((s_dist_m + (float)i)) % RACE_CURVE_TAB_LEN] * 0.01f;
        slope += k;
        xo += slope;
        s_curve_off_tab[i] = xo * RACE_CURVE_PX;
    }

    for (i = 0; i < ROAD_ROWS; i++) {
        float t = (float)i / PERS_ROWS;
        float tt = (t < 0.0015f) ? 0.0015f : t;
        float drow = (1.0f / tt - 0.90f) / 0.60f;      /* 该行世界距离 m */
        float hw, off, pos;
        int   center, halfw;
        uint16_t tw, grass, road, sh;

        if (drow > RACE_CURVE_MAX_M) drow = RACE_CURVE_MAX_M;
        hw = (6.0f + 119.0f * t * sqrtf(t)) * s_track_w;
        off = race_curve_off(drow);
        /* v2d：相机随 s_car_x 横移；v2e：抖动按距离衰减，地平线不再横移 */
        center = 160 + (int)off + (int)((float)s_view_dx * (1.0f - t) * (1.0f - t))
                 - (int)(s_car_x * hw);
        halfw = (int)(hw + 0.5f);
        pos = s_dist_m + drow;

        s_row_center[i] = (int16_t)clampi(center, 0, RW - 1);
        s_row_halfw[i]  = (int16_t)clampi(halfw, 1, RW);
        /* v2e2：条纹按世界距离（路肩 5m 周期、中线 4m 周期 2m 划），不再按 1/z 奇偶 */
        s_row_dash[i]   = (uint8_t)(((int)pos % 4) < 2);

        tw = (uint16_t)(int)(t * 255.0f);
        grass = mix565(P_GRASS_FAR, P_GRASS_NEAR, tw);
        road  = mix565(P_ROAD_FAR, P_ROAD_NEAR, tw);
        sh    = (((int)(pos / 5.0f)) & 1) ? P_SHOULDER_W : P_SHOULDER_R;

        /* v2c：夜色调 + 指数距离雾（地平线附近更浓） */
        grass = mix565(grass, C(0x0E0C14), 22);
        road  = mix565(road, C(0x0E0C14), 22);
        sh    = mix565(sh, C(0x0E0C14), 20);
        if (i < 20) {
            float k2 = 1.0f - (float)i / 20.0f;
            uint16_t fw = (uint16_t)(int)(k2 * k2 * 235.0f);
            grass = mix565(grass, P_FOG, fw);
            road  = mix565(road, P_FOG, fw);
            sh    = mix565(sh, P_FOG, fw);
        }
        s_row_grass[i]    = CSW16(grass);
        s_row_road[i]     = CSW16(road);
        s_row_shoulder[i] = CSW16(sh);
    }
}
''')

# ---------- 4) reset 里建表 + 清 AI 行为 ----------
rep('reset_tab',
'''static void race_track_reset(void)
{
    s_curve     = 0.0f;
    s_curve_f   = 0.0f;''',
'''static void race_track_reset(void)
{
    int ai;
    race_curve_tab_build();
    for (ai = 0; ai < 3; ai++) {
        s_car_gear_state[ai] = 0U;
        s_car_signal[ai] = 0;
    }
    s_curve     = 0.0f;
    s_curve_f   = 0.0f;''')

# ---------- 5) race_update：曲率取自表（物理与画面一致） ----------
rep('update_curve_sync',
'''    s_dist_m += s_speed_ms * dt;
    race_track_update(dt);''',
'''    s_dist_m += s_speed_ms * dt;
    race_track_update(dt);
    s_curve = (float)s_curve_tab[(int)s_dist_m % RACE_CURVE_TAB_LEN] * 0.01f;''')

# ---------- 6) 物件投影：改用曲率积分偏移 ----------
rep('obj_off',
'''    hw = (6.0f + 119.0f * t * sqrtf(t)) * s_track_w;
    center = 160 + (int)(s_curve * 90.0f * (1.0f - t) * (1.0f - t) + 0.5f) +
             (int)((float)s_view_dx * (1.0f - t) * (1.0f - t)) - (int)(s_car_x * hw);''',
'''    hw = (6.0f + 119.0f * t * sqrtf(t)) * s_track_w;
    {
        float drow = (t < 0.0015f) ? RACE_CURVE_MAX_M : ((1.0f / t - 0.90f) / 0.60f);
        center = 160 + (int)(race_curve_off(drow) + 0.5f) +
                 (int)((float)s_view_dx * (1.0f - t) * (1.0f - t)) - (int)(s_car_x * hw);
    }''')

# ---------- 7) AI place：车道速度带 ----------
rep('place_speed',
'''    s_cars[i].kind = (uint8_t)((i == 1U) ? RACE_AI_KIND_TRUCK : RACE_AI_KIND_SEDAN);
    {
        float f = 0.92f;
        float v;
        if (s_cars[i].persona == RACE_AI_CAREFUL) f = 0.86f;
        else if (s_cars[i].persona == RACE_AI_AGGRESSIVE) f = 0.98f;
        else f = 0.94f;
        if (s_cars[i].kind == RACE_AI_KIND_TRUCK) f *= 0.88f;
        f *= 0.95f + (float)(race_rand16() % 11U) * 0.01f;   /* 0.95~1.05 抖动 */
        v = s_speed_ms * f;
        if (v < 10.0f) v = 10.0f;
        if (v > 36.0f) v = 36.0f;
        s_cars[i].speed = v;
    }''',
'''    s_cars[i].kind = (uint8_t)((i == 1U) ? RACE_AI_KIND_TRUCK : RACE_AI_KIND_SEDAN);
    {
        float lo, hi, v;
        if (lane < -0.30f)      { lo = RACE_AI_SPD_INNER_MIN; hi = RACE_AI_SPD_INNER_MAX; }
        else if (lane <= 0.30f) { lo = RACE_AI_SPD_MID_MIN;   hi = RACE_AI_SPD_MID_MAX; }
        else                    { lo = RACE_AI_SPD_OUTER_MIN; hi = RACE_AI_SPD_OUTER_MAX; }
        v = lo + (hi - lo) * ((float)(race_rand16() % 101U) / 100.0f);
        if (s_cars[i].kind == RACE_AI_KIND_TRUCK) v *= 0.88f;
        s_cars[i].base_speed = v;
        s_cars[i].speed = v;
    }''')

# 生成前空位：同车道 >=30m
rep('place_gap',
'''            if ((fabsf(s_cars[j].world - base) < 25.0f) &&
                (fabsf(s_cars[j].lane - lane) < 0.30f)) { ok = 0U; break; }''',
'''            if ((fabsf(s_cars[j].world - base) < 30.0f) &&
                (fabsf(s_cars[j].lane - lane) < 0.30f)) { ok = 0U; break; }''')

# ---------- 8) cars_update：速度带/弱橡皮筋 + APPROACH/BLOCKED + 跟车 ----------
rep('cars_speed_block',
'''        float f, v_tgt;

        /* 相对速度：车流按玩家速度的 0.75~1.05 倍（±20-25%），卡车更慢 */
        if (s_cars[i].persona == RACE_AI_CAREFUL) f = 0.86f;
        else if (s_cars[i].persona == RACE_AI_AGGRESSIVE) f = 0.98f;
        else f = 0.94f;
        if (s_cars[i].kind == RACE_AI_KIND_TRUCK) f *= 0.88f;
        v_tgt = pv * f;
        if (v_tgt < 10.0f) v_tgt = 10.0f;
        if (v_tgt > 36.0f) v_tgt = 36.0f;
        {
            float adv = v_tgt - s_cars[i].speed;
            if (adv > 3.0f * dt) adv = 3.0f * dt;
            if (adv < -4.0f * dt) adv = -4.0f * dt;
            s_cars[i].speed += adv;
        }

        /* 跟车：同车道前车 9m 内不超车（简单避让，避免重叠） */
        {
            uint8_t j;
            for (j = 0U; j < 3U; j++) {
                if (j == i) continue;
                if ((s_cars[j].dist > s_cars[i].dist) &&
                    ((s_cars[j].dist - s_cars[i].dist) < RACE_AI_FOLLOW_M) &&
                    (fabsf(s_cars[j].lane - s_cars[i].lane) < 0.25f)) {
                    if (s_cars[i].speed > s_cars[j].speed) s_cars[i].speed = s_cars[j].speed;
                }
            }
        }''',
'''        float v_tgt;

        /* v2e2：车道速度带（内 28-38/中 22-30/外 18-24 m/s）+ 弱橡皮筋 ±12% */
        v_tgt = s_cars[i].base_speed;
        if (s_cars[i].persona == RACE_AI_RUBBER) {
            float adj = (pv - v_tgt) * RACE_AI_RUBBER_K;
            float lim = v_tgt * RACE_AI_RUBBER_K;
            if (adj > lim) adj = lim;
            if (adj < -lim) adj = -lim;
            v_tgt += adj;
        }
        if (v_tgt < 8.0f) v_tgt = 8.0f;
        if (v_tgt > 40.0f) v_tgt = 40.0f;

        /* P0-3：同车道前车 <25m -> 打灯变道；<10m 无路 -> BLOCKED 减速 4m/s² */
        {
            uint8_t j;
            float gap = 999.0f;
            s_car_gear_state[i] = 0U;
            for (j = 0U; j < 3U; j++) {
                if (j == i) continue;
                if ((s_cars[j].dist > s_cars[i].dist) &&
                    (fabsf(s_cars[j].lane - s_cars[i].lane) < 0.30f)) {
                    float g = s_cars[j].dist - s_cars[i].dist;
                    if (g < gap) gap = g;
                }
            }
            if (gap < RACE_AI_APPROACH_M) {
                s_car_gear_state[i] = 1U;
                s_cars[i].lane_tgt = (s_cars[i].lane >= 0.0f) ? -0.62f : 0.62f;
                s_cars[i].lane_t = now + RACE_AI_LANE_MIN_MS;
                if (gap < RACE_AI_BLOCK_M) {
                    s_car_gear_state[i] = 2U;
                    v_tgt = s_cars[i].speed - RACE_AI_BLOCK_DECEL * dt;
                    if (v_tgt < 8.0f) v_tgt = 8.0f;
                }
            }
        }
        s_car_signal[i] = (s_car_gear_state[i] == 1U) ?
                          (int8_t)((s_cars[i].lane_tgt >= 0.0f) ? 1 : -1) : 0;

        /* 跟车：同车道前车 9m 内不超车 */
        {
            uint8_t j;
            for (j = 0U; j < 3U; j++) {
                if (j == i) continue;
                if ((s_cars[j].dist > s_cars[i].dist) &&
                    ((s_cars[j].dist - s_cars[i].dist) < RACE_AI_FOLLOW_M) &&
                    (fabsf(s_cars[j].lane - s_cars[i].lane) < 0.25f)) {
                    if (v_tgt > s_cars[j].speed) v_tgt = s_cars[j].speed;
                }
            }
        }
        {
            float adv = v_tgt - s_cars[i].speed;
            if (adv > 3.0f * dt) adv = 3.0f * dt;
            if (adv < -4.0f * dt) adv = -4.0f * dt;
            s_cars[i].speed += adv;
            if (s_cars[i].speed < 8.0f) s_cars[i].speed = 8.0f;
        }''')

# ---------- 9) 投影：曲率积分偏移 ----------
rep('cars_off',
'''            hw = (6.0f + 119.0f * t * sqrtf(t)) * s_track_w;
            off = s_curve * 90.0f * (1.0f - t) * (1.0f - t);''',
'''            hw = (6.0f + 119.0f * t * sqrtf(t)) * s_track_w;
            off = race_curve_off(d);''')

# ---------- 10) 车 overlay：雾混 + 打灯 ----------
rep('overlay_fog',
'''        int wh = (h >= 6) ? (h / 3) : 2;   /* 后窗/顶棚高 */
        int y;
''',
'''        int wh = (h >= 6) ? (h / 3) : 2;   /* 后窗/顶棚高 */
        int y;
        uint16_t c_body, c_win, c_shad, c_tail, c_blink;
        {
            int fade = (int)((s_cars[i].dist - 40.0f) * 3.6f);
            if (fade < 0) fade = 0;
            if (fade > 235) fade = 235;
            c_body = CSW16(mix565(RGB565(0x191B21), P_FOG, (uint16_t)fade));
            c_win  = CSW16(mix565(RGB565(0x343A46), P_FOG, (uint16_t)fade));
            c_shad = CSW16(mix565(RGB565(0x0C0D10), P_FOG, (uint16_t)(fade / 2)));
            c_tail = CSW16(mix565(RGB565(0xFF2020), P_FOG, (uint16_t)(fade / 3)));
            c_blink = CSW16(mix565(RGB565(0xE0A030), P_FOG, (uint16_t)fade));
        }
''')

rep('overlay_colors',
'''                if (y == ybot) c = C_CAR_SHAD;              /* 车底阴影 */
                else if (y <= ytop + wh) c = C_CAR_WIN;     /* 后窗/顶棚 */
                else c = C_CAR_BODY;                        /* 深色车身 */''',
'''                if (y == ybot) c = c_shad;                  /* 车底阴影 */
                else if (y <= ytop + wh) c = c_win;         /* 后窗/顶棚 */
                else c = c_body;                            /* 深色车身 */''')

rep('overlay_blink',
'''        /* v2e：卡车多一对尾灯（双联），远处也能分辨车型 */''',
'''        /* v2e2：APPROACH 打转向灯（对应侧黄灯 2Hz 闪） */
        if ((s_car_signal[i] != 0) && (((HAL_GetTick() / 250U) & 1U) == 0U)) {
            int yy0 = ybot - 4;
            int xx0 = (s_car_signal[i] > 0) ? (x1 - 3) : x0;
            int yy, xx;
            for (yy = yy0; yy <= yy0 + 1; yy++) {
                if (yy < y0 || yy >= y0 + rows) continue;
                for (xx = xx0; xx <= xx0 + 2; xx++) {
                    if ((xx >= 0) && (xx < RW)) s_strip[(yy - y0) * RW + xx] = c_blink;
                }
            }
        }

        /* v2e：卡车多一对尾灯（双联），远处也能分辨车型 */''')

# 尾灯统一用雾混后的 c_tail（含卡车双联）
rep('tail_colors', '= C_TAIL;', '= c_tail;', 4)

# ---------- 11) Init：AI 初值用速度带 ----------
rep('init_ai_speed',
'''            s_cars[ai].speed    = 14.0f + (float)ai * 3.0f;''',
'''            {
                float lo, hi;
                if (s_cars[ai].lane < -0.30f)      { lo = RACE_AI_SPD_INNER_MIN; hi = RACE_AI_SPD_INNER_MAX; }
                else if (s_cars[ai].lane <= 0.30f) { lo = RACE_AI_SPD_MID_MIN;   hi = RACE_AI_SPD_MID_MAX; }
                else                               { lo = RACE_AI_SPD_OUTER_MIN; hi = RACE_AI_SPD_OUTER_MAX; }
                s_cars[ai].base_speed = lo + (hi - lo) * 0.5f;
                s_cars[ai].speed      = s_cars[ai].base_speed;
            }''')

io.open(P, 'w', encoding='utf-8', newline='').write(s)
print('v2e2 race patch applied, steps=%d, size %d -> %d' % (len(steps), n0, len(s)))
for t in steps: print('  ok', t)
