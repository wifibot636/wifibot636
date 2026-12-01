# -*- coding: utf-8 -*-
"""v2e3 补丁：碰撞判据/推挤响应/主动让道/相对速度/空车道生成/针孔投影/超车提示"""
import io

P = r'E:\6_harness\car-edc\f4_vcp_dash\Src\race_demo.c'
s = io.open(P, encoding='utf-8').read()
n = 0


def rep(old, new, tag):
    global s, n
    c = s.count(old)
    assert c == 1, '[%s] count=%d expected 1' % (tag, c)
    s = s.replace(old, new)
    n += 1


# ---------- 1) 碰撞判据宏 ----------
rep('''#define RACE_HIT_DIST_M        3.20f      /* v2e：撞击判据按真实车长+间距（3.2m） */
#define RACE_HIT_LANE          0.52f      /* 撞击判据：横向偏移（路宽单位） */
#define RACE_HIT_COOL_MS       600U       /* 撞击日志/减速冷却，防连发 */
#define RACE_HIT_SPEED_MUL     0.68f      /* 撞车后速度保留 68%（-32%） */''',
'''#define RACE_HIT_DIST_M        2.40f      /* v2e3：前向 <2.4m 才算撞（车身接触） */
#define RACE_HIT_LANE          0.30f      /* v2e3：横向 ±0.30 路宽才判重叠（擦身不算） */
#define RACE_HIT_COOL_MS       900U       /* v2e3：减速/日志全局冷却 900ms */
#define RACE_HIT_SPEED_MUL     0.86f      /* v2e3：推挤轻罚（-14%） */
#define RACE_HIT_REHIT_MS      2500U      /* v2e3：同一台 AI 2.5s 内不重复判撞 */
#define RACE_HIT_LANE_PUSH     0.15f      /* v2e3：撞后 AI 立即横移 0.15 路宽 */
#define RACE_HIT_SIDE_PUSH     0.05f      /* v2e3：侧撞双方各推 0.05 */
#define RACE_HIT_BOOST_MS      1200U      /* v2e3：AI 让开加速持续 1.2s */
#define RACE_HIT_BOOST_MS2     4.0f       /* v2e3：AI 让开加速 +4 m/s */''',
    'hit-macros')

# ---------- 2) 相对速度 / 让道宏（保留分车道带宏，place 仍用于 AI 初速） ----------
rep('''#define RACE_AI_RUBBER_K       0.12f      /* 弱橡皮筋：目标速度最多 ±12% */
#define RACE_AI_APPROACH_M     25.0f      /* P0-3：同车道前车 <25m -> 打灯变道 */
#define RACE_AI_BLOCK_M        10.0f      /* <10m 无路 -> BLOCKED */
#define RACE_AI_BLOCK_DECEL    4.0f       /* 被挡减速 m/s^2 */''',
'''#define RACE_AI_RUBBER_K       0.12f      /* 弱橡皮筋：目标速度最多 ±12% */
#define RACE_AI_APPROACH_M     25.0f      /* v2e3：玩家在 AI 后 25m 内 -> AI 主动让道 */
#define RACE_AI_BLOCK_M        10.0f      /* <10m 无路 -> BLOCKED */
#define RACE_AI_BLOCK_DECEL    4.0f       /* 被挡减速 m/s^2 */
/* v2e3 D：AI 目标速度 = clamp(系数 × 玩家速度, 18, 36)，保证 4~10m/s 超车差 */
#define RACE_AI_F_CAREFUL      0.72f
#define RACE_AI_F_AGGRESSIVE   0.87f
#define RACE_AI_F_RUBBER       0.80f
#define RACE_AI_SPD_MIN_MS     18.0f
#define RACE_AI_SPD_MAX_MS     36.0f
#define RACE_AI_AHEAD_F        0.95f      /* 玩家在 AI 前方（AI 落后）时 weak rubber-band */
#define RACE_AI_YIELD_SPEED_D  3.0f       /* 玩家接近速度 >3m/s 才让道 */
#define RACE_AI_YIELD_DECEL    2.0f       /* 两侧被堵：-2m/s² 让玩家从内侧过 */''',
    'ai-speed-macros')

# ---------- 3) 曲率表/投影宏 ----------
rep('''#define RACE_CURVE_OFF_N       131
#define RACE_CURVE_MAX_M       130.0f
#define RACE_CURVE_PX          0.023f     /* 曲率积分 -> 像素偏移比例 */''',
'''#define RACE_CURVE_OFF_N       401        /* v2e3：0..400m 逐米曲率积分（针孔行距离用） */
#define RACE_CURVE_MAX_M       400.0f
#define RACE_CURVE_K           0.00005f   /* v2e3：tab(±85) -> 曲率 1/m */
/* v2e3 F：真实针孔投影（F=200px·m 焦距；眼高 1.30m；路半宽 5.40m；车 1.8×1.5m） */
#define RACE_PROJ_F            200.0f
#define RACE_EYE_H_M           1.30f
#define RACE_ROAD_HALF_M       5.40f
#define RACE_CAR_W_SEDAN_M     1.80f
#define RACE_CAR_H_SEDAN_M     1.50f
#define RACE_CAR_W_TRUCK_M     2.50f
#define RACE_CAR_H_TRUCK_M     2.60f
#define RACE_OBJ_CULL_M        120.0f     /* 物件可见距离 m */
#define RACE_OBJ_NEAR_M        4.4f       /* 物件近裁剪 m */''',
    'curve+proj-macros')

# ---------- 4) 新状态 ----------
rep('''static uint8_t  s_car_gear_state[3];   /* 0=cruise 1=approach 2=blocked */
static int8_t   s_car_signal[3];       /* -1/0/+1 打灯方向 */''',
'''static uint8_t  s_car_gear_state[3];   /* 0=cruise 1=approach 2=blocked */
static int8_t   s_car_signal[3];       /* -1/0/+1 打灯方向 */
/* v2e3：每台 AI 的撞车去重 / 撞后加速让开 / 超车提示计时 */
static uint32_t s_car_hit_t[3];
static uint32_t s_car_boost_ms[3];
static uint32_t s_overtake_hint_ms;''',
    'v2e3-state')

# ---------- 5) 曲率积分改米制 ----------
rep('''    /* 先按 1m 积分曲率表：偏移 = ∫∫k，得到 0..130m 的横向像素偏移 */
    for (i = 0; i < RACE_CURVE_OFF_N; i++) {
        float k = (float)s_curve_tab[(int)((s_dist_m + (float)i)) % RACE_CURVE_TAB_LEN] * 0.01f;
        slope += k;
        xo += slope;
        s_curve_off_tab[i] = xo * RACE_CURVE_PX;
    }''',
'''    /* v2e3：按 1m 积分曲率表，得到相对玩家的横向偏移（米），供针孔投影使用 */
    for (i = 0; i < RACE_CURVE_OFF_N; i++) {
        float k = (float)s_curve_tab[(int)((s_dist_m + (float)i)) % RACE_CURVE_TAB_LEN] * RACE_CURVE_K;
        slope += k;
        xo += slope;
        s_curve_off_tab[i] = xo;
    }''',
    'curve-integrate')

# ---------- 6) 逐行针孔投影 ----------
rep('''        float t = (float)i / PERS_ROWS;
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
        halfw = (int)(hw + 0.5f);''',
'''        float t = (float)i / PERS_ROWS;
        float dy = (i < 1) ? 1.0f : (float)i;              /* 行高差（像素） */
        float drow = RACE_PROJ_F * RACE_EYE_H_M / dy;       /* v2e3 针孔：行世界距离 m */
        float hw, offpx, pos, cam;
        int   center, halfw;
        uint16_t tw, grass, road, sh;

        if (drow > RACE_CURVE_MAX_M) drow = RACE_CURVE_MAX_M;
        hw = RACE_PROJ_F * RACE_ROAD_HALF_M / drow * s_track_w;
        offpx = RACE_PROJ_F * race_curve_off(drow) / drow;
        cam = RACE_PROJ_F * (s_car_x * RACE_ROAD_HALF_M) / drow;   /* 相机横移（针孔） */
        center = 160 + (int)offpx +
                 (int)((float)s_view_dx * (1.0f - t) * (1.0f - t) - cam);
        halfw = (int)(hw + 0.5f);''',
    'row-pinhole')

# ---------- 7) AI 生成：留空车道 ----------
rep('''    base = s_dist_m + RACE_AI_SPAWN_MIN_M +
           (float)i * 70.0f + (float)(race_rand16() % 60U);
    lane = RACE_CAR_LANES[race_rand16() % 3U];

    /* 避免与其它 AI 同车道过近；玩家车道 30m 内不生成 */
    for (tries = 0U; tries < 3U; tries++) {
        uint8_t j;
        uint8_t ok = 1U;
        for (j = 0U; j < 3U; j++) {
            if (j == i) continue;
            if ((fabsf(s_cars[j].world - base) < 30.0f) &&
                (fabsf(s_cars[j].lane - lane) < 0.30f)) { ok = 0U; break; }
        }
        if ((fabsf(base - s_dist_m) < 30.0f) && (fabsf(lane - s_car_x) < 0.45f)) ok = 0U;
        if (ok != 0U) break;
        lane = RACE_CAR_LANES[((uint8_t)(race_rand16() + tries + 1U)) % 3U];
    }''',
'''    base = s_dist_m + RACE_AI_SPAWN_MIN_M +
           (float)i * 70.0f + (float)(race_rand16() % 60U);

    /* v2e3 E：至少一条空车道——优先离玩家较远的车道；
       玩家车道 ±0.35 且前方 60m 内已有 1 台则不再放入该车道。 */
    lane = RACE_CAR_LANES[(uint8_t)((2U + i) % 3U)];
    for (tries = 0U; tries < 3U; tries++) {
        uint8_t j;
        uint8_t ok = 1U;
        uint8_t in_band = 0U;
        if (fabsf(lane - s_car_x) < 0.35f) {
            for (j = 0U; j < 3U; j++) {
                if (j == i) continue;
                if ((s_cars[j].dist > 0.0f) && (s_cars[j].dist < 60.0f) &&
                    (fabsf(s_cars[j].lane - s_car_x) < 0.35f)) in_band++;
            }
            if (in_band >= 1U) ok = 0U;
        }
        for (j = 0U; j < 3U; j++) {
            if (j == i) continue;
            if ((fabsf(s_cars[j].world - base) < 30.0f) &&
                (fabsf(s_cars[j].lane - lane) < 0.30f)) { ok = 0U; break; }
        }
        if (ok != 0U) break;
        lane = RACE_CAR_LANES[(uint8_t)((i + tries + 1U) % 3U)];
    }
    if (fabsf(lane - s_car_x) < 0.30f) {
        lane = (s_car_x >= 0.0f) ? -0.62f : 0.62f;   /* 兜底：不在玩家正前方生成 */
    }''',
    'place-empty-lane')

# ---------- 8) AI 相对速度（替换速度带块） ----------
rep('''        /* v2e2：车道速度带（内 28-38/中 22-30/外 18-24 m/s）+ 弱橡皮筋 ±12% */
        v_tgt = s_cars[i].base_speed;
        if (s_cars[i].persona == RACE_AI_RUBBER) {
            float adj = (pv - v_tgt) * RACE_AI_RUBBER_K;
            float lim = v_tgt * RACE_AI_RUBBER_K;
            if (adj > lim) adj = lim;
            if (adj < -lim) adj = -lim;
            v_tgt += adj;
        }
        if (v_tgt < 8.0f) v_tgt = 8.0f;
        if (v_tgt > 40.0f) v_tgt = 40.0f;''',
'''        /* v2e3 D：目标速度相对玩家（clamp 0.70~0.88×玩家, 18~36 m/s） */
        {
            float f;
            if (s_cars[i].persona == RACE_AI_CAREFUL)         f = RACE_AI_F_CAREFUL;
            else if (s_cars[i].persona == RACE_AI_AGGRESSIVE) f = RACE_AI_F_AGGRESSIVE;
            else                                              f = RACE_AI_F_RUBBER;
            if (s_cars[i].kind == RACE_AI_KIND_TRUCK) f -= 0.08f;
            v_tgt = pv * f;
            if (v_tgt < RACE_AI_SPD_MIN_MS) v_tgt = RACE_AI_SPD_MIN_MS;
            if (v_tgt > RACE_AI_SPD_MAX_MS) v_tgt = RACE_AI_SPD_MAX_MS;
            if (s_cars[i].dist < 0.0f) v_tgt = pv * RACE_AI_AHEAD_F;   /* AI 落后：弱橡皮筋 */
            if (s_car_boost_ms[i] != 0U) v_tgt += RACE_HIT_BOOST_MS2;  /* 撞后让开 */
            if (v_tgt > 40.0f) v_tgt = 40.0f;
        }''',
    'ai-relative-speed')

# ---------- 9) 主动让道 + 信号 ----------
rep('''        s_car_signal[i] = (s_car_gear_state[i] == 1U) ?
                          (int8_t)((s_cars[i].lane_tgt >= 0.0f) ? 1 : -1) : 0;''',
'''        /* v2e3 C：玩家在 AI 后方 25m 内且接近 >3m/s -> 选空间大的一侧让道；
           两侧都堵 -> 减速 2m/s² 让玩家从内侧过。 */
        {
            uint8_t yielding = 0U;
            if ((s_cars[i].dist > 0.0f) && (s_cars[i].dist < RACE_AI_APPROACH_M) &&
                ((pv - s_cars[i].speed) > RACE_AI_YIELD_SPEED_D)) {
                float col_l = (s_car_x < 0.20f) ? 1.0f : 0.0f;   /* 左侧空间 */
                float col_r = (s_car_x > -0.20f) ? 1.0f : 0.0f;  /* 右侧空间 */
                uint8_t j;
                for (j = 0U; j < 3U; j++) {
                    if (j == i) continue;
                    if (fabsf(s_cars[j].dist - s_cars[i].dist) < 30.0f) {
                        if (fabsf(s_cars[j].lane + 0.62f) < 0.30f) col_l = 0.0f;
                        if (fabsf(s_cars[j].lane - 0.62f) < 0.30f) col_r = 0.0f;
                    }
                }
                if ((col_l == 0.0f) && (col_r == 0.0f)) {
                    v_tgt -= RACE_AI_YIELD_DECEL;
                    if (v_tgt < 8.0f) v_tgt = 8.0f;
                } else {
                    s_cars[i].lane_tgt = (s_car_x >= 0.0f) ? -0.62f : 0.62f;
                    s_cars[i].lane_t = now + 1200U;   /* 玩家接近期间不回玩家车道 */
                    yielding = 1U;
                }
            }
            if (s_car_gear_state[i] == 1U) {
                s_car_signal[i] = (int8_t)((s_cars[i].lane_tgt >= 0.0f) ? 1 : -1);
            } else if (yielding != 0U) {
                s_car_signal[i] = (int8_t)((s_cars[i].lane_tgt >= 0.0f) ? 1 : -1);
            } else {
                s_car_signal[i] = 0;
            }
        }''',
    'ai-yield')

# ---------- 10) boost 计时 ----------
rep('''        s_cars[i].world += s_cars[i].speed * dt;
        s_cars[i].dist = s_cars[i].world - s_dist_m;
        if (s_cars[i].dist < RACE_AI_RECYCLE_M) {''',
'''        s_cars[i].world += s_cars[i].speed * dt;
        s_cars[i].dist = s_cars[i].world - s_dist_m;
        if (s_car_boost_ms[i] != 0U) {
            uint32_t el = (uint32_t)(dt * 1000.0f);
            if (el == 0U) el = 1U;
            s_car_boost_ms[i] = (s_car_boost_ms[i] > el) ? (s_car_boost_ms[i] - el) : 0U;
        }
        if (s_cars[i].dist < RACE_AI_RECYCLE_M) {''',
    'boost-timer')

# ---------- 11) 碰撞：推挤响应 ----------
rep('''        /* 碰撞：世界纵向间距 + 横向偏移；玩家减速/抖动，AI 让位分离 */
        {
            float lane_d = s_cars[i].lane - s_car_x;
            if (lane_d < 0.0f) lane_d = -lane_d;
            if ((s_cars[i].dist < RACE_HIT_DIST_M) && (s_cars[i].dist > -1.0f) &&
                (lane_d < RACE_HIT_LANE)) {
                if ((uint32_t)(now - s_hit_last_ms) >= RACE_HIT_COOL_MS) {
                    s_hit_last_ms = now;
                    s_hit_n++;
                    s_speed_ms *= RACE_HIT_SPEED_MUL;
                    s_shake_ms = 280U;
                    {
                        int cxp = ((int)s_car_x0[i] + (int)s_car_x1[i]) / 2;
                        race_spark_burst(cxp, (int)s_car_ybot[i] - 2, 8);
                    }
                    race_audio_hook_event(RACE_AE_CRASH);
                    usb_printf("[RACE] hit car=%u gap=%u lane=%d spd=%u\\r\\n",
                               (unsigned)i, (unsigned)s_cars[i].dist,
                               (int)((s_cars[i].lane - s_car_x) * 100.0f),
                               (unsigned)(s_speed_ms * 3.6f + 0.5f));
                }
                /* 让位：目标车道远离玩家 + 加速分离，不改当前横向值（避免跳变） */
                s_cars[i].lane_tgt = (s_cars[i].lane >= s_car_x) ? 0.70f : -0.70f;
                s_cars[i].speed += 2.0f;
                if (s_cars[i].speed > 36.0f) s_cars[i].speed = 36.0f;
                s_cars[i].world = s_dist_m + RACE_HIT_DIST_M + 0.60f + 0.10f * (float)i;
                s_cars[i].dist  = s_cars[i].world - s_dist_m;
            }
        }''',
'''        /* v2e3 A/B：真实车身判据 + 推挤（不瞬移世界位置、不重罚玩家） */
        {
            float lane_d = s_cars[i].lane - s_car_x;
            float ad = (lane_d < 0.0f) ? -lane_d : lane_d;
            if ((s_cars[i].dist > -1.0f) && (s_cars[i].dist < RACE_HIT_DIST_M) &&
                (ad < RACE_HIT_LANE) &&
                ((uint32_t)(now - s_car_hit_t[i]) >= RACE_HIT_REHIT_MS)) {
                float away = (s_cars[i].lane >= s_car_x) ? 1.0f : -1.0f;
                s_car_hit_t[i] = now;
                s_hit_n++;
                s_speed_ms *= RACE_HIT_SPEED_MUL;      /* -14% 轻罚 */
                s_shake_ms = 220U;
                {
                    int cxp = ((int)s_car_x0[i] + (int)s_car_x1[i]) / 2;
                    race_spark_burst(cxp, (int)s_car_ybot[i] - 2, 8);
                }
                race_audio_hook_event(RACE_AE_CRASH);
                if ((uint32_t)(now - s_hit_last_ms) >= RACE_HIT_COOL_MS) {
                    s_hit_last_ms = now;
                    usb_printf("[RACE] hit car=%u gap=%d lane=%d spd=%u\\r\\n",
                               (unsigned)i, (int)(s_cars[i].dist * 10.0f),
                               (int)(lane_d * 100.0f),
                               (unsigned)(s_speed_ms * 3.6f + 0.5f));
                }
                /* 推挤：AI 横移让开 + 加速 1.2s，不瞬移 world；侧撞双方各推一点 */
                s_cars[i].lane += away * RACE_HIT_LANE_PUSH;
                if (s_cars[i].lane > 0.70f)  s_cars[i].lane = 0.70f;
                if (s_cars[i].lane < -0.70f) s_cars[i].lane = -0.70f;
                s_cars[i].lane_v = away * 0.20f;
                s_cars[i].lane_tgt = (away > 0.0f) ? 0.70f : -0.70f;
                s_car_boost_ms[i] = RACE_HIT_BOOST_MS;
                if (s_cars[i].speed < 34.0f) s_cars[i].speed += 2.0f;
                if (s_cars[i].dist < 0.0f) {
                    float sd = (s_car_x >= s_cars[i].lane) ? 1.0f : -1.0f;
                    s_car_x += sd * RACE_HIT_SIDE_PUSH;
                    s_cars[i].lane -= sd * RACE_HIT_SIDE_PUSH;
                }
            }
        }''',
    'collision-push')

# ---------- 12) 针孔投影 + 超车提示 ----------
rep('''        /* 透视投影：远近裁剪，避免地平线上 1px 像素点 */
        {
            float d = s_cars[i].dist;
            float yc, t, hw, off, w, xc;
            int   x0, x1, ybot, ytop, h;

            if ((d < 0.60f) || (d > RACE_AI_CULL_M)) {
                s_car_x0[i] = s_car_x1[i] = -2;
                s_car_ytop[i] = s_car_ybot[i] = (int16_t)HORIZON;
                continue;
            }
            yc = (float)HORIZON + PERS_ROWS / (d * 0.60f + 0.90f);
            t  = (yc - (float)HORIZON) / PERS_ROWS;
            t  = (t < 0.0f) ? 0.0f : ((t > 1.0f) ? 1.0f : t);
            hw = (6.0f + 119.0f * t * sqrtf(t)) * s_track_w;
            off = race_curve_off(d);
            w  = 8.0f + 60.0f / (d + 1.2f);
            if (s_cars[i].kind == RACE_AI_KIND_TRUCK) w *= 1.25f;
            xc = 160.0f + off + s_cars[i].lane * hw +
                 (float)s_view_dx * (1.0f - t) * (1.0f - t) - s_car_x * hw;

            x0 = (int)(xc - w * 0.5f);
            x1 = (int)(xc + w * 0.5f);
            ybot = (int)yc;
            h = (int)(w * 0.62f);
            if (s_cars[i].kind == RACE_AI_KIND_TRUCK) h = (int)((float)h * 1.35f);
            if (h < 3) h = 3;
            ytop = ybot - h;

            s_car_x0[i]   = (int16_t)clampi(x0, -2, RW);
            s_car_x1[i]   = (int16_t)clampi(x1, -2, RW);
            s_car_ytop[i] = (int16_t)clampi(ytop, HORIZON, ROAD_BOTTOM - 1);
            s_car_ybot[i] = (int16_t)clampi(ybot, HORIZON, ROAD_BOTTOM - 1);
        }''',
'''        /* v2e3 F：真实针孔投影（F=200、眼高 1.3m、车 1.8×1.5m / 卡车 2.5×2.6m） */
        {
            float d = s_cars[i].dist;
            float yc, t, hw, offpx, w, xc, cam;
            int   x0, x1, ybot, ytop, h;

            if (d > RACE_AI_CULL_M) {
                s_car_x0[i] = s_car_x1[i] = -2;
                s_car_ytop[i] = s_car_ybot[i] = (int16_t)HORIZON;
                continue;
            }
            if (d < 0.60f) d = 0.60f;
            yc = (float)HORIZON + RACE_PROJ_F * RACE_EYE_H_M / d;
            t  = (yc - (float)HORIZON) / PERS_ROWS;
            if (t > 1.0f) t = 1.0f;
            hw = RACE_PROJ_F * RACE_ROAD_HALF_M / d * s_track_w;
            offpx = RACE_PROJ_F * race_curve_off(d) / d;
            cam = RACE_PROJ_F * (s_car_x * RACE_ROAD_HALF_M) / d;
            w = RACE_PROJ_F * ((s_cars[i].kind == RACE_AI_KIND_TRUCK) ?
                               RACE_CAR_W_TRUCK_M : RACE_CAR_W_SEDAN_M) / d;
            xc = 160.0f + offpx + s_cars[i].lane * hw +
                 ((float)s_view_dx * (1.0f - t) * (1.0f - t)) - cam;
            x0 = (int)(xc - w * 0.5f);
            x1 = (int)(xc + w * 0.5f);
            ybot = (int)yc;
            h = (int)(RACE_PROJ_F * ((s_cars[i].kind == RACE_AI_KIND_TRUCK) ?
                                     RACE_CAR_H_TRUCK_M : RACE_CAR_H_SEDAN_M) / d);
            if (h < 3) h = 3;
            ytop = ybot - h;
            if (ybot > ROAD_BOTTOM - 1) ybot = ROAD_BOTTOM - 1;
            if (ytop < HORIZON) ytop = HORIZON;

            s_car_x0[i]   = (int16_t)clampi(x0, -2, RW);
            s_car_x1[i]   = (int16_t)clampi(x1, -2, RW);
            s_car_ytop[i] = (int16_t)clampi(ytop, HORIZON, ROAD_BOTTOM - 1);
            s_car_ybot[i] = (int16_t)clampi(ybot, HORIZON, ROAD_BOTTOM - 1);
        }
        /* v2e3 G：超车窗口提示（玩家在 AI 后 10~25m 且差速 >2m/s） */
        if ((s_cars[i].dist > 10.0f) && (s_cars[i].dist < 25.0f) &&
            ((pv - s_cars[i].speed) > 2.0f)) {
            s_overtake_hint_ms = now + 400U;
        }''',
    'pinhole-cars')

# ---------- 13) 物件针孔投影 ----------
rep('''    if ((d < 0.35f) || (d > 46.0f)) return;
    t = 1.0f / (0.60f * d + 0.90f);
    if (t > 0.95f) t = 0.95f;
    yb = HORIZON + (int)(PERS_ROWS * t + 0.5f);
    if (yb < HORIZON) yb = HORIZON;
    if (yb > ROAD_BOTTOM - 1) yb = ROAD_BOTTOM - 1;
    hw = (6.0f + 119.0f * t * sqrtf(t)) * s_track_w;
    {
        float drow = (t < 0.0015f) ? RACE_CURVE_MAX_M : ((1.0f / t - 0.90f) / 0.60f);
        center = 160 + (int)(race_curve_off(drow) + 0.5f) +
                 (int)((float)s_view_dx * (1.0f - t) * (1.0f - t)) - (int)(s_car_x * hw);
    }
    side = (o->side != 0U) ? 1 : -1;
    xb = center + side * (int)(hw * 1.10f + 0.5f);''',
'''    if ((d < RACE_OBJ_NEAR_M) || (d > RACE_OBJ_CULL_M)) return;
    yb = HORIZON + (int)(RACE_PROJ_F * RACE_EYE_H_M / d + 0.5f);
    t = (float)(yb - HORIZON) / PERS_ROWS;
    if (t > 1.0f) t = 1.0f;
    if (yb < HORIZON) yb = HORIZON;
    if (yb > ROAD_BOTTOM - 1) yb = ROAD_BOTTOM - 1;
    hw = RACE_PROJ_F * RACE_ROAD_HALF_M / d * s_track_w;
    center = 160 + (int)(RACE_PROJ_F * race_curve_off(d) / d + 0.5f) +
             (int)((float)s_view_dx * (1.0f - t) * (1.0f - t)) -
             (int)(RACE_PROJ_F * (s_car_x * RACE_ROAD_HALF_M) / d);
    side = (o->side != 0U) ? 1 : -1;
    xb = center + side * (int)(hw + 0.5f);''',
    'obj-pinhole')

rep('''        xb = center + side * (int)(hw + 8.0f + 10.0f * t);
        h = (int)(150.0f * t + 0.5f);
        if (h < 4) h = 4;
        top = yb - h;
        if (top < (int)RACE_DYN_TOP) top = (int)RACE_DYN_TOP;
        w = 1 + (int)(5.0f * t);
        for (k = top; k <= yb; k++) race_obj_span(y0, rows, xb, k, w, C_POLE);
        arm_w = 3 + (int)(2.4f * t);
        if (arm_w > 5) arm_w = 5;
        k = top + 8;''',
'''        xb = center + side * (int)(hw + 0.6f);
        h = (int)(RACE_PROJ_F * 7.5f / d + 0.5f);          /* 7.5m 高电杆 */
        if (h < 4) h = 4;
        top = yb - h;
        if (top < (int)RACE_DYN_TOP) top = (int)RACE_DYN_TOP;
        w = 1 + (int)(RACE_PROJ_F * 0.22f / d);            /* 0.22m 杆径 */
        for (k = top; k <= yb; k++) race_obj_span(y0, rows, xb, k, w, C_POLE);
        arm_w = 2 + (int)(RACE_PROJ_F * 1.20f / d);        /* 1.2m 横担 */
        if (arm_w > 9) arm_w = 9;
        k = top + 2 + (int)(RACE_PROJ_F * 0.90f / d);''',
    'obj-pole')

rep('''        off = 6 + (int)(4.0f * t);                       /* 路缘外侧 2..6px（路肩外） */
        xb = center + side * (int)(hw + 4.0f + off);
        h = 2 + (int)(18.0f * t);
        if (h > 16) h = 16;
        w = (t > 0.28f) ? 3 : ((t > 0.15f) ? 2 : 1);
        for (k = yb - h; k <= yb; k++) race_obj_span(y0, rows, xb, k, w, C_POST);
        rh = (t > 0.35f) ? 3 : 2;                        /* 顶部红反光段 */''',
'''        off = 2 + (int)(RACE_PROJ_F * 0.35f / d);         /* 路缘外侧 0.35m */
        xb = center + side * (int)(hw + off);
        h = (int)(RACE_PROJ_F * 0.90f / d);               /* 0.9m 柱高 */
        if (h < 2) h = 2;
        w = (int)(RACE_PROJ_F * 0.12f / d);               /* 0.12m 宽 */
        if (w < 1) w = 1;
        for (k = yb - h; k <= yb; k++) race_obj_span(y0, rows, xb, k, w, C_POST);
        rh = h / 3;
        if (rh < 2) rh = 2;                               /* 顶部红反光段 */''',
    'obj-post')

rep('''        h = (int)(16.0f * t + 1.0f);
        w = (int)(12.0f * t + 2.0f);''',
'''        h = (int)(RACE_PROJ_F * 1.20f / d + 0.5f);
        if (h < 2) h = 2;
        w = (int)(RACE_PROJ_F * 1.70f / d + 0.5f);
        if (w < 2) w = 2;''',
    'obj-bush')

rep('''        h = (int)(8.0f * t + 2.0f);                      /* 梁高（近 6~9px） */
        w = (int)(hw * 1.18f + 4.0f);                    /* 连续几米的横梁 */
        if (side > 0) { gx0 = center + (int)(hw * 1.02f); gx1 = gx0 + w; }
        else          { gx1 = center - (int)(hw * 1.02f); gx0 = gx1 - w; }
        rh = (t > 0.30f) ? 2 : 1;                        /* 横梁 1~2px */''',
'''        h = (int)(RACE_PROJ_F * 0.75f / d + 0.5f);       /* 0.75m 梁高 */
        if (h < 2) h = 2;
        w = (int)(RACE_PROJ_F * 7.0f / d + 0.5f);        /* 连续 7m 横梁 */
        if (w < 4) w = 4;
        if (side > 0) { gx0 = center + (int)(hw * 1.02f); gx1 = gx0 + w; }
        else          { gx1 = center - (int)(hw * 1.02f); gx0 = gx1 - w; }
        rh = (h > 3) ? 2 : 1;                            /* 横梁 1~2px */''',
    'obj-guard')

rep('''        int th = (t > 0.35f) ? 3 : ((t > 0.18f) ? 2 : 1);''',
'''        int th = (int)(RACE_PROJ_F * 0.10f / d + 0.5f);   /* 10cm 接缝厚 */
        if (th < 1) th = 1;
        if (th > 4) th = 4;''',
    'obj-seam')

# ---------- 14) 天空带 mask 同步针孔 ----------
rep('''        if ((d < 0.35f) || (d > 46.0f)) continue;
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
        }''',
'''        if ((d < RACE_OBJ_NEAR_M) || (d > RACE_OBJ_CULL_M)) continue;
        if (o->type == OBJ_SEAM) continue;             /* 横纹只在路面带 */
        yb = HORIZON + (int)(RACE_PROJ_F * RACE_EYE_H_M / d + 0.5f);
        if (yb < HORIZON) yb = HORIZON;
        if (yb > (int)ROAD_BOTTOM - 1) yb = (int)ROAD_BOTTOM - 1;
        switch (o->type) {
        case OBJ_POLE:  h = (int)(RACE_PROJ_F * 7.5f / d + 0.5f); break;
        case OBJ_POST:  h = (int)(RACE_PROJ_F * 0.9f / d + 0.5f); break;
        case OBJ_BUSH:  h = (int)(RACE_PROJ_F * 1.2f / d + 0.5f); break;
        case OBJ_GUARD: h = (int)(RACE_PROJ_F * 0.75f / d + 0.5f); break;
        default:        h = 1; break;
        }''',
    'sky-mask-pinhole')

# ---------- 15) 超车提示 HUD ----------
rep('''        race_race_hud(y0, rows);
        if (s_off != 0U) race_offtrack_hud(y0, rows);''',
'''        race_race_hud(y0, rows);
        /* v2e3 G：超车提示（玩家接近前车 10~25m 且差速 >2m/s，HUD 闪绿色上箭头） */
        if ((int32_t)(s_overtake_hint_ms - now) > 0) {
            hud_text5(y0, rows, 152, 86, 1, "^", C_LED_GREEN);
        }
        if (s_off != 0U) race_offtrack_hud(y0, rows);''',
    'overtake-hint')

# ---------- 16) 复位 ----------
rep('''    for (ai = 0; ai < 3; ai++) {
        s_car_gear_state[ai] = 0U;
        s_car_signal[ai] = 0;
    }''',
'''    for (ai = 0; ai < 3; ai++) {
        s_car_gear_state[ai] = 0U;
        s_car_signal[ai] = 0;
        s_car_hit_t[ai] = 0U;
        s_car_boost_ms[ai] = 0U;
    }
    s_overtake_hint_ms = 0U;''',
    'reset-v2e3')

io.open(P, 'w', encoding='utf-8', newline='').write(s)
print('v2e3 C patch applied, steps=%d, bytes=%d' % (n, len(s.encode('utf-8'))))
