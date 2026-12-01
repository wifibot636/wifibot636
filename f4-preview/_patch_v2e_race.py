# -*- coding: utf-8 -*-
# v2e：AI 自然化（世界里程 + 平滑变道 + 车型/跟车）+ 赛道分段曲率/路宽 + 抖动/速度线修正
import io, sys

P = r'E:\6_harness\car-edc\f4_vcp_dash\Src\race_demo.c'
s = io.open(P, encoding='utf-8').read()
n0 = len(s)
steps = []

def rep(tag, old, new, cnt=1):
    global s
    c = s.count(old)
    if c != cnt:
        print('FAIL [%s] count=%d expected=%d' % (tag, c, cnt))
        print('--- anchor ---')
        print(old[:400])
        sys.exit(2)
    s = s.replace(old, new, cnt)
    steps.append(tag)

RACE_CARS_UPDATE_NEW = r'''/* ---- v2e：赛道分段曲率 / 路宽（平滑滤波，最小半径由幅值+渐变保证） ---------- */
static float race_clamp01(float v)
{
    if (v < 0.0f) return 0.0f;
    if (v > 1.0f) return 1.0f;
    return v;
}

static float race_smooth01(float u)
{
    u = race_clamp01(u);
    return u * u * (3.0f - 2.0f * u);
}

static void race_track_reset(void)
{
    s_curve     = 0.0f;
    s_curve_f   = 0.0f;
    s_track_w     = 1.0f;
    s_track_w_tgt = 1.0f;
    s_track_w_next = 300.0f;
    s_track_seg_start = 0.0f;
    s_track_seg_len   = 200.0f;
    s_track_to        = 0.0f;
    s_hill_off_f      = 0.0f;
    s_hill_off        = 0;
}

/* 分段：直道/弯道交替，弯道 40m 渐入渐出 + 低通 -> 不会出现突然 S 弯，隐含最小半径 */
static void race_track_update(float dt)
{
    float u, a, b, target, k;

    if (s_dist_m >= (s_track_seg_start + s_track_seg_len)) {
        uint16_t r;
        s_track_seg_start += s_track_seg_len;
        r = race_rand16();
        if (fabsf(s_track_to) > 0.05f) {
            /* 弯道之后先给一段直道 */
            s_track_to = 0.0f;
            s_track_seg_len = 150.0f + (float)(r % 140U);
        } else if ((r % 10U) < 4U) {
            s_track_to = 0.0f;
            s_track_seg_len = 120.0f + (float)(r % 160U);
        } else {
            float amp = 0.38f + (float)((r >> 1) % 30U) * 0.011f;
            s_track_to = ((r & 1U) != 0U) ? amp : -amp;
            s_track_seg_len = 120.0f + (float)((r >> 4) % 100U);
        }
    }

    u = (s_dist_m - s_track_seg_start) / s_track_seg_len;
    a = race_clamp01(u / 0.25f);
    b = race_clamp01((1.0f - u) / 0.25f);
    target = s_track_to * race_smooth01(a) * race_smooth01(b);
    k = (dt * 3.0f > 1.0f) ? 1.0f : dt * 3.0f;
    s_curve_f += (target - s_curve_f) * k;
    s_curve = s_curve_f;

    /* 路宽缓慢变化（0.92~1.06，每 250~500m 换一个目标，0.5/s 缓变） */
    if (s_dist_m >= s_track_w_next) {
        uint16_t r = race_rand16();
        s_track_w_tgt = 0.92f + (float)(r % 15U) * (0.14f / 14.0f);
        s_track_w_next = s_dist_m + 250.0f + (float)((r >> 4) % 250U);
    }
    k = (dt * 0.5f > 1.0f) ? 1.0f : dt * 0.5f;
    s_track_w += (s_track_w_tgt - s_track_w) * k;
}

/* ---- v2e：AI 车（世界里程 + 平滑变道 + 车型/跟车） -------------------------- */
static void race_cars_place(uint8_t i)
{
    float base;
    float lane;
    uint8_t tries;

    base = s_dist_m + RACE_AI_SPAWN_MIN_M +
           (float)i * 70.0f + (float)(race_rand16() % 60U);
    lane = RACE_CAR_LANES[race_rand16() % 3U];

    /* 避免与其它 AI 同车道过近；玩家车道 30m 内不生成 */
    for (tries = 0U; tries < 3U; tries++) {
        uint8_t j;
        uint8_t ok = 1U;
        for (j = 0U; j < 3U; j++) {
            if (j == i) continue;
            if ((fabsf(s_cars[j].world - base) < 25.0f) &&
                (fabsf(s_cars[j].lane - lane) < 0.30f)) { ok = 0U; break; }
        }
        if ((fabsf(base - s_dist_m) < 30.0f) && (fabsf(lane - s_car_x) < 0.45f)) ok = 0U;
        if (ok != 0U) break;
        lane = RACE_CAR_LANES[((uint8_t)(race_rand16() + tries + 1U)) % 3U];
    }

    s_cars[i].world    = base;
    s_cars[i].dist     = base - s_dist_m;
    s_cars[i].lane     = lane;
    s_cars[i].lane_tgt = lane;
    s_cars[i].lane_v   = 0.0f;
    s_cars[i].kind = (uint8_t)((i == 1U) ? RACE_AI_KIND_TRUCK : RACE_AI_KIND_SEDAN);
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
    }
    s_cars[i].lane_t = HAL_GetTick() + RACE_AI_LANE_MIN_MS +
                       (uint32_t)(race_rand16() % 2600U);
}

static void race_cars_update(float dt)
{
    int i;
    uint32_t now = HAL_GetTick();
    float pv = s_speed_ms;

    for (i = 0; i < 3; i++) {
        float f, v_tgt;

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
        }

        /* 平滑变道：目标横向 + 横向速度/加速度限幅（不再 0 帧瞬移） */
        if (now >= s_cars[i].lane_t) {
            uint8_t r = (uint8_t)(race_rand16() % 3U);
            if (s_cars[i].persona == RACE_AI_AGGRESSIVE) {
                s_cars[i].lane_tgt = RACE_CAR_LANES[r];
            } else if (s_cars[i].persona == RACE_AI_RUBBER) {
                s_cars[i].lane_tgt = (s_car_x > 0.25f) ? 0.45f :
                                     ((s_car_x < -0.25f) ? -0.45f : 0.06f);
            } else {
                s_cars[i].lane_tgt = (s_cars[i].lane >= 0.0f) ? 0.62f : -0.62f;
            }
            s_cars[i].lane_t = now + RACE_AI_LANE_MIN_MS +
                               (uint32_t)(race_rand16() % 2600U);
        }
        {
            float dx = s_cars[i].lane_tgt - s_cars[i].lane;
            float v_want = dx * 1.6f;
            float dv;
            if (v_want > RACE_AI_LANE_VMAX) v_want = RACE_AI_LANE_VMAX;
            if (v_want < -RACE_AI_LANE_VMAX) v_want = -RACE_AI_LANE_VMAX;
            dv = v_want - s_cars[i].lane_v;
            if (dv > RACE_AI_LANE_ACC * dt) dv = RACE_AI_LANE_ACC * dt;
            if (dv < -RACE_AI_LANE_ACC * dt) dv = -RACE_AI_LANE_ACC * dt;
            s_cars[i].lane_v += dv;
            s_cars[i].lane += s_cars[i].lane_v * dt;
            if (s_cars[i].lane > 0.70f) { s_cars[i].lane = 0.70f; s_cars[i].lane_v = 0.0f; }
            if (s_cars[i].lane < -0.70f) { s_cars[i].lane = -0.70f; s_cars[i].lane_v = 0.0f; }
        }

        /* 世界里程 -> 相对距离；落后 40m 回收，重新在玩家前方 250~400m 生成 */
        s_cars[i].world += s_cars[i].speed * dt;
        s_cars[i].dist = s_cars[i].world - s_dist_m;
        if (s_cars[i].dist < RACE_AI_RECYCLE_M) {
            s_car_respawn++;
            race_cars_place((uint8_t)i);
        }

        /* 碰撞：世界纵向间距 + 横向偏移；玩家减速/抖动，AI 让位分离 */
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
                    usb_printf("[RACE] hit car=%u gap=%u lane=%d spd=%u\r\n",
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
        }

        /* 透视投影：远近裁剪，避免地平线上 1px 像素点 */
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
            off = s_curve * 90.0f * (1.0f - t) * (1.0f - t);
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
        }
    }
}

'''

# 1) 新增宏
rep('macros',
'''#define RACE_AI_LANE_MIN_MS    2500U
#define RACE_AI_LANE_MAX_MS    5200U
''',
'''#define RACE_AI_LANE_MIN_MS    2500U
#define RACE_AI_LANE_MAX_MS    5200U
/* v2e：AI 世界里程 / 平滑变道 / 车型 / 跟车 */
#define RACE_AI_LANE_VMAX      0.42f      /* 变道横向速度上限（路宽单位/s） */
#define RACE_AI_LANE_ACC       1.10f      /* 变道横向加速度上限（路宽单位/s^2） */
#define RACE_AI_SPAWN_MIN_M    250.0f     /* 玩家前方生成距离下限 m */
#define RACE_AI_SPAWN_RND_M    150.0f
#define RACE_AI_RECYCLE_M      (-40.0f)   /* 落后玩家该距离则回收 */
#define RACE_AI_CULL_M         45.0f      /* 超过该距离不绘制（避免地平线像素点） */
#define RACE_AI_FOLLOW_M       9.0f       /* 跟车距离 */
#define RACE_AI_KIND_SEDAN     0U
#define RACE_AI_KIND_TRUCK     1U
''')

# 2) 碰撞判据改自然间距
rep('hit_dist',
'''#define RACE_HIT_DIST_M        1.15f      /* 撞击判据：世界纵向间距 m */
#define RACE_HIT_LANE          0.55f      /* 撞击判据：横向偏移（路宽单位） */''',
'''#define RACE_HIT_DIST_M        3.20f      /* v2e：撞击判据按真实车长+间距（3.2m） */
#define RACE_HIT_LANE          0.52f      /* 撞击判据：横向偏移（路宽单位） */''')

# 3) 赛道/AI 新状态
rep('state',
'''static float    s_dist_m;
static float    s_curve;          /* -0.9..0.9 */
''',
'''static float    s_dist_m;
static float    s_curve;          /* -0.9..0.9 */
/* v2e：分段曲率/路宽/AI 世界里程 */
static float    s_curve_f;        /* 低通后的曲率（无突变） */
static float    s_track_w;        /* 路宽系数 0.92~1.06 */
static float    s_track_w_tgt;
static float    s_track_w_next;   /* 下一次路宽变化里程 m */
static float    s_track_seg_start;
static float    s_track_seg_len;
static float    s_track_to;       /* 本段目标曲率 */
static float    s_hill_off_f;     /* 山丘视差低通 */
''')

# 4) AI 结构
rep('ai_struct',
'''typedef struct {
    float dist;                   /* 前车相对距离 m */
    float lane;                   /* 横向 -0.7..0.7（路宽单位） */
    float speed;                  /* m/s */
    float base_speed;             /* v2c：性格基准车速 m/s */
    uint32_t lane_t;              /* v2c：下次变道时刻 ms */
    uint8_t persona;              /* v2c：0=careful 1=aggressive 2=rubber */
} ai_car_t;''',
'''typedef struct {
    float world;                  /* v2e：世界绝对里程 m */
    float dist;                   /* 相对玩家距离 m（每帧由 world - s_dist_m 得到） */
    float lane;                   /* 横向 -0.7..0.7（路宽单位） */
    float lane_tgt;               /* v2e：目标横向（平滑逼近，不再瞬移） */
    float lane_v;                 /* v2e：横向速度（路宽单位/s） */
    float speed;                  /* m/s */
    float base_speed;             /* v2c：性格基准车速 m/s */
    uint32_t lane_t;              /* v2c：下次变道时刻 ms */
    uint8_t persona;              /* v2c：0=careful 1=aggressive 2=rubber */
    uint8_t kind;                 /* v2e：0=sedan 1=truck */
} ai_car_t;''')

# 5) 替换 race_cars_update 整段（含新增 helper）
i0 = s.find('/* ---- AI 车：相对运动 + 投影')
i1 = s.find('/* ---- 车辆/HUD 更新')
assert i0 > 0 and i1 > i0, (i0, i1)
s = s[:i0] + RACE_CARS_UPDATE_NEW + s[i1:]
steps.append('cars_update_block')

# 6) prep_rows 路宽/相机抖动衰减
rep('prep_rows',
'''        float hw = 6.0f + 119.0f * t * sqrtf(t);
        float off = s_curve * 90.0f * (1.0f - t) * (1.0f - t);
        /* v2d：相机随 s_car_x 横移（近处位移大、远处小），增强出界体感 */
    int   center = 160 + (int)off + (int)s_view_dx - (int)(s_car_x * hw);''',
'''        float hw = (6.0f + 119.0f * t * sqrtf(t)) * s_track_w;   /* v2e：路宽缓慢变化 */
        float off = s_curve * 90.0f * (1.0f - t) * (1.0f - t);
        /* v2d：相机随 s_car_x 横移；v2e：抖动按距离衰减，地平线不再横移 */
        int   center = 160 + (int)off + (int)((float)s_view_dx * (1.0f - t) * (1.0f - t))
                       - (int)(s_car_x * hw);''')

# 7) 物件投影：路宽 + 抖动衰减
rep('obj_center',
'''    hw = 6.0f + 119.0f * t * sqrtf(t);
    center = 160 + (int)(s_curve * 90.0f * (1.0f - t) * (1.0f - t) + 0.5f) +
             (int)s_view_dx - (int)(s_car_x * hw);''',
'''    hw = (6.0f + 119.0f * t * sqrtf(t)) * s_track_w;
    center = 160 + (int)(s_curve * 90.0f * (1.0f - t) * (1.0f - t) + 0.5f) +
             (int)((float)s_view_dx * (1.0f - t) * (1.0f - t)) - (int)(s_car_x * hw);''')

# 8) 曲率/路宽/山丘低通；抖动幅度与频率
rep('curve_track',
'''    /* 行驶距离 -> 弯道曲率（确定性缓变） */
    s_dist_m += s_speed_ms * dt;
    s_curve = 0.60f * sinf(s_dist_m * 0.012f) + 0.30f * sinf(s_dist_m * 0.0047f + 1.9f);
    /* v2c：云带视差偏移（转向/弯道为主，缓慢滚动） */
    s_cloud_off = (int)(s_car_x * 46.0f + s_curve * 58.0f + s_dist_m * 0.35f);
    /* v2d：山丘层视差（相机横移为主 + 弯道 + 缓慢滚动） */
    s_hill_off = (int)(s_car_x * 34.0f + s_curve * 52.0f + s_dist_m * 0.18f);''',
'''    /* 行驶距离 -> 分段弯道/路宽（v2e：平滑滤波 + 渐变，无突然 S 弯） */
    s_dist_m += s_speed_ms * dt;
    race_track_update(dt);
    /* v2c：云带视差偏移（转向/弯道为主，缓慢滚动） */
    s_cloud_off = (int)(s_car_x * 46.0f + s_curve * 58.0f + s_dist_m * 0.35f);
    /* v2d/v2e：山丘层视差（低通后量化 6px，消除刷新闪烁） */
    s_hill_off_f += ((s_car_x * 34.0f + s_curve * 52.0f + s_dist_m * 0.18f) - s_hill_off_f) *
                    ((dt * 2.0f > 1.0f) ? 1.0f : dt * 2.0f);
    s_hill_off = ((int)(s_hill_off_f / 6.0f)) * 6;''')

rep('shake',
'''            int amp = 1 + (int)(s_shake_ms / 90U);
            if (amp > 5) amp = 5;
            s_view_dx = (int)(sinf((float)HAL_GetTick() * 0.07f) * (float)amp);''',
'''            int amp = 1 + (int)(s_shake_ms / 110U);
            if (amp > 3) amp = 3;      /* v2e：抖动收敛，减少地平线晃动 */
            s_view_dx = (int)(sinf((float)HAL_GetTick() * 0.050f) * (float)amp);''')

rep('shake_off',
'''        /* v2d：出界期间持续轻微抖动（2px），增强"在草地上"的体感 */
        s_view_dx = (int)(sinf((float)HAL_GetTick() * 0.055f) * 2.0f);''',
'''        /* v2d/v2e：出界期间持续轻微抖动（2px，频率降低） */
        s_view_dx = (int)(sinf((float)HAL_GetTick() * 0.045f) * 2.0f);''')

# 9) 速度线：高档位 + 高速
rep('speedline',
'''    if (s_hud_speed < RACE_SPEEDLINE_KMH) return;
    n = (s_hud_speed > 180U) ? 10 : 6;      /* v2c：>180 加强 */''',
'''    /* v2e：只有高档位高速才出速度线（避免低速/低档噪点） */
    if ((s_hud_gear < 5U) || (s_hud_speed < 140U)) return;
    n = (s_hud_speed > 180U) ? 8 : 4;''')

# 10) 卡车双联尾灯
rep('truck_tails',
'''                for (xx = xr; (xx < xr + tlw) && (xx < RW); xx++) {
                    if (xx >= 0) s_strip[(yy - y0) * RW + xx] = C_TAIL;
                }
            }
        }
    }
}''',
'''                for (xx = xr; (xx < xr + tlw) && (xx < RW); xx++) {
                    if (xx >= 0) s_strip[(yy - y0) * RW + xx] = C_TAIL;
                }
            }
        }

        /* v2e：卡车多一对尾灯（双联），远处也能分辨车型 */
        if (s_cars[i].kind == RACE_AI_KIND_TRUCK) {
            int ty0 = ybot - 7;
            int ty1 = ybot - 6;
            int tlw = (w >= 14) ? 3 : 2;
            int xl = x0 + 2;
            int xr = x1 - tlw - 1;
            int yy, xx;
            if (ty0 < ytop + 1) ty0 = ytop + 1;
            if (ty1 < ty0) ty1 = ty0;
            for (yy = ty0; yy <= ty1; yy++) {
                if (yy < y0 || yy >= y0 + rows) continue;
                for (xx = xl; (xx < xl + tlw) && (xx < RW); xx++) {
                    if (xx >= 0) s_strip[(yy - y0) * RW + xx] = C_TAIL;
                }
                for (xx = xr; (xx < xr + tlw) && (xx < RW); xx++) {
                    if (xx >= 0) s_strip[(yy - y0) * RW + xx] = C_TAIL;
                }
            }
        }
    }
}''')

# 11) Init：track reset + AI 世界里程初值
rep('init_track',
'''    s_curve = 0.0f;
    s_car_respawn = 0U;''',
'''    s_curve = 0.0f;
    s_car_respawn = 0U;
    race_track_reset();''')

rep('init_ai',
'''    s_cars[0].dist = 1.6f;  s_cars[0].lane = RACE_CAR_LANES[0]; s_cars[0].speed = 8.0f;
    s_cars[1].dist = 2.6f;  s_cars[1].lane = RACE_CAR_LANES[1]; s_cars[1].speed = 11.0f;
    s_cars[2].dist = 4.2f;  s_cars[2].lane = RACE_CAR_LANES[2]; s_cars[2].speed = 7.0f;

    /* v2c：三台 AI 性格（careful / aggressive / rubber-band） */
    s_cars[0].persona = RACE_AI_CAREFUL;    s_cars[0].base_speed = RACE_AI_SPD_CAREFUL;
    s_cars[1].persona = RACE_AI_AGGRESSIVE; s_cars[1].base_speed = RACE_AI_SPD_AGGRESSIVE;
    s_cars[2].persona = RACE_AI_RUBBER;     s_cars[2].base_speed = RACE_AI_SPD_RUBBER;
    s_cars[0].lane_t = 1800U;
    s_cars[1].lane_t = 900U;
    s_cars[2].lane_t = 2600U;
''',
'''    /* v2c：三台 AI 性格（careful / aggressive / rubber-band） */
    s_cars[0].persona = RACE_AI_CAREFUL;    s_cars[0].base_speed = RACE_AI_SPD_CAREFUL;
    s_cars[1].persona = RACE_AI_AGGRESSIVE; s_cars[1].base_speed = RACE_AI_SPD_AGGRESSIVE;
    s_cars[2].persona = RACE_AI_RUBBER;     s_cars[2].base_speed = RACE_AI_SPD_RUBBER;

    /* v2e：世界里程模型初始化（玩家前方 60/130/200m，轿车/卡车混搭） */
    {
        int ai;
        for (ai = 0; ai < 3; ai++) {
            s_cars[ai].world    = 60.0f + (float)ai * 70.0f;
            s_cars[ai].dist     = s_cars[ai].world;
            s_cars[ai].lane     = RACE_CAR_LANES[ai];
            s_cars[ai].lane_tgt = s_cars[ai].lane;
            s_cars[ai].lane_v   = 0.0f;
            s_cars[ai].speed    = 14.0f + (float)ai * 3.0f;
            s_cars[ai].kind     = (ai == 1) ? RACE_AI_KIND_TRUCK : RACE_AI_KIND_SEDAN;
            s_cars[ai].lane_t   = HAL_GetTick() + 1500U + (uint32_t)ai * 900U;
        }
    }
''')

s = s.replace('\r\n', '\n') if '\r\n' in s else s
io.open(P, 'w', encoding='utf-8', newline='').write(s)
print('v2e race patch applied, steps=%d, size %d -> %d' % (len(steps), n0, len(s)))
for t in steps:
    print('  ok', t)
