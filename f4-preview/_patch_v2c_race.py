# -*- coding: utf-8 -*-
"""v2c 完整补丁（对齐当前 v2b 源文件锚点）：
AI 性格 / 粒子(火花+胎烟) / 音效钩子 / 文字底框 / 天空视差云带 /
名次横幅 / 结果页增强 / 指数雾+夜色调+暗角 / 速度线增强"""
import io
import re

P = r'E:\6_harness\car-edc\f4_vcp_dash\Src\race_demo.c'
s = io.open(P, encoding='utf-8').read()
steps = []


def rep(old, new, cnt=1, tag=''):
    global s
    n = s.count(old)
    assert n == cnt, '[%s] count=%d expected %d for %r' % (tag, n, cnt, old[:100])
    s = s.replace(old, new)
    steps.append(tag)


def rrep(pat, new, tag=''):
    global s
    s2, n = re.subn(pat, new, s, count=1)
    assert n == 1, '[%s] regex not matched: %r' % (tag, pat)
    s = s2
    steps.append(tag)


# ================= 1) 配色 =================
rep(
    """static const uint16_t C_DUST      = C(0x8A7048);   /* v2a：出界尘土粒子 */
static const uint16_t C_DUST2     = C(0xC0A26A);   /* v2a：尘土亮斑 */""",
    """static const uint16_t C_DUST      = C(0x8A7048);   /* v2a：出界尘土粒子 */
static const uint16_t C_DUST2     = C(0xC0A26A);   /* v2a：尘土亮斑 */
static const uint16_t C_VEIL      = C(0x14151B);   /* v2c：文字底框（深色实心底带） */
static const uint16_t C_SPARK     = C(0xFFE08A);   /* v2c：火花（亮黄） */
static const uint16_t C_SPARK2    = C(0xFF7030);   /* v2c：火花（橙红） */
static const uint16_t C_SMOKE     = C(0xA8A8B0);   /* v2c：漂移胎烟 */
static const uint16_t C_SMOKE2    = C(0x6E6E78);   /* v2c：胎烟暗部 */
static const uint16_t C_CLOUD     = C(0xE8A98A);   /* v2c：云带（黄昏暖色） */""", tag='colors')

# ================= 2) 宏 =================
rep(
    """#define RACE_STEER_HISPD_GAIN  0.60f      /* 高速横向增益 */""",
    """#define RACE_STEER_HISPD_GAIN  0.60f      /* 高速横向增益 */
/* v2c：AI 性格（careful / aggressive / rubber-band） */
#define RACE_AI_CAREFUL        0U
#define RACE_AI_AGGRESSIVE     1U
#define RACE_AI_RUBBER         2U
#define RACE_AI_SPD_CAREFUL    16.0f      /* m/s 基准车速 */
#define RACE_AI_SPD_AGGRESSIVE 25.0f
#define RACE_AI_SPD_RUBBER     19.0f
#define RACE_AI_LANE_MIN_MS    2500U
#define RACE_AI_LANE_MAX_MS    5200U
/* v2c：粒子（火花/胎烟，上限小，保证 draw_us 不上升） */
#define RACE_SPARK_MAX         12U
#define RACE_SMOKE_MAX         16U
/* v2c：名次/超车横幅 */
#define RACE_BANNER_MS         1500U
/* v2c：音效钩子开关（默认关；开启需接 task-12 声浪引擎，未接线勿开） */
#ifndef RACE_AUDIO_HOOKS
#define RACE_AUDIO_HOOKS       0
#endif
#define RACE_AE_CRASH          1U
#define RACE_AE_OFFTRACK       2U
#define RACE_AE_FINISH         3U
#if (RACE_AUDIO_HOOKS != 0)
static void race_audio_hook_engine(uint16_t rpm, uint16_t kmh)
{
    (void)rpm; (void)kmh;   /* TODO: 接 task-12 AudioEngine 连续量控制接口 */
}
static void race_audio_hook_event(uint8_t ev)
{
    (void)ev;               /* TODO: 接 AudioEngine_PostEvent(AUDIO_EV_POP/...) */
}
#else
#define race_audio_hook_engine(rpm, kmh) ((void)0)
#define race_audio_hook_event(ev)        ((void)0)
#endif""", tag='macros')

# ================= 3) 前向声明 =================
rep(
    """static void race_state_step(uint32_t now);""",
    """static void race_state_step(uint32_t now);
/* v2c：粒子/AI 随机数前向声明 */
static uint16_t race_rand16(void);
static void race_spark_burst(int cx, int cy, int n);
static void race_smoke_puff(int cx, int cy, int outward);
static void race_particles_update(float dt);
static void race_particles_draw(int y0, int rows);
static void race_particles_reset(void);""", tag='fwd')

# ================= 4) AI 结构 =================
rep(
    """typedef struct {
    float dist;                   /* 前车相对距离 m */
    float lane;                   /* 横向 -0.7..0.7（路宽单位） */
    float speed;                  /* m/s */
} ai_car_t;""",
    """typedef struct {
    float dist;                   /* 前车相对距离 m */
    float lane;                   /* 横向 -0.7..0.7（路宽单位） */
    float speed;                  /* m/s */
    float base_speed;             /* v2c：性格基准车速 m/s */
    uint32_t lane_t;              /* v2c：下次变道时刻 ms */
    uint8_t persona;              /* v2c：0=careful 1=aggressive 2=rubber */
} ai_car_t;""", tag='ai_struct')

# ================= 5) 粒子/云/横幅状态 =================
rep(
    """static uint16_t s_dust_seed;        /* 尘土粒子 LFSR 种子 */""",
    """static uint16_t s_dust_seed;        /* 尘土粒子 LFSR 种子 */
/* v2c：火花 / 漂移胎烟（HUD 层粒子，上限小） */
typedef struct {
    uint8_t  life;                 /* 剩余 ms，0=空闲 */
    uint8_t  ttl;
    int16_t  x, y;
    int8_t   vx, vy;
} race_pfx_t;
static race_pfx_t s_sparks[RACE_SPARK_MAX];
static race_pfx_t s_smoke[RACE_SMOKE_MAX];
static uint8_t  s_spark_next;
static uint8_t  s_smoke_next;
static uint16_t s_pfx_seed = 0x1D2BU;
static uint16_t s_smoke_t;
/* v2c：天空云带视差 / 名次横幅 / 结果页分段 */
static uint8_t  s_cloud_h[512];
static int      s_cloud_off;
static int      s_cloud_prev_off;
static uint8_t  s_banner_kind;
static uint32_t s_banner_t0;
static uint8_t  s_pos_prev;
static uint32_t s_lap_t[3];""", tag='pfx_state')

# ================= 6) AI 初始化 =================
rrep(
    r"(s_cars\[2\]\.dist = 4\.2f;  s_cars\[2\]\.lane = RACE_CAR_LANES\[2\]; s_cars\[2\]\.speed = 7\.0f;)",
    r"""\1

    /* v2c：三台 AI 性格（careful / aggressive / rubber-band） */
    s_cars[0].persona = RACE_AI_CAREFUL;    s_cars[0].base_speed = RACE_AI_SPD_CAREFUL;
    s_cars[1].persona = RACE_AI_AGGRESSIVE; s_cars[1].base_speed = RACE_AI_SPD_AGGRESSIVE;
    s_cars[2].persona = RACE_AI_RUBBER;     s_cars[2].base_speed = RACE_AI_SPD_RUBBER;
    s_cars[0].lane_t = 1800U;
    s_cars[1].lane_t = 900U;
    s_cars[2].lane_t = 2600U;""", tag='ai_init')

# ================= 7) AI 行为 =================
rep(
    """        s_cars[i].dist += (s_cars[i].speed - s_speed_ms * 0.10f) * dt;""",
    """        /* v2c：按性格给目标车速（careful 慢、aggressive 快、rubber 追玩家） */
        {
            float v_tgt = s_cars[i].base_speed;
            uint32_t lnow = HAL_GetTick();

            if (s_cars[i].persona == RACE_AI_AGGRESSIVE) {
                v_tgt += 2.0f + 2.0f * (1.0f - fabsf(s_curve));
            } else if (s_cars[i].persona == RACE_AI_RUBBER) {
                float bonus = (s_speed_ms * 3.6f - 60.0f) * 0.075f;
                if (bonus > 6.0f) bonus = 6.0f;
                if (bonus < -3.0f) bonus = -3.0f;
                v_tgt += bonus;
            } else {
                v_tgt -= 15.0f * fabsf(s_curve);
            }
            if (v_tgt < 12.0f) v_tgt = 12.0f;
            if (v_tgt > 30.0f) v_tgt = 30.0f;
            {
                float adv = v_tgt - s_cars[i].speed;
                if (adv > 3.0f * dt) adv = 3.0f * dt;
                if (adv < -4.0f * dt) adv = -4.0f * dt;
                s_cars[i].speed += adv;
            }

            /* 性格变道：aggressive 频繁换道、careful 只换外侧、rubber 朝玩家车道靠 */
            if (lnow >= s_cars[i].lane_t) {
                uint8_t r = (uint8_t)(race_rand16() % 3U);
                if (s_cars[i].persona == RACE_AI_AGGRESSIVE) {
                    s_cars[i].lane = RACE_CAR_LANES[r];
                } else if (s_cars[i].persona == RACE_AI_RUBBER) {
                    float want = (s_car_x > 0.25f) ? 0.45f : ((s_car_x < -0.25f) ? -0.45f : 0.06f);
                    s_cars[i].lane += (want > s_cars[i].lane) ? 0.25f : -0.25f;
                } else {
                    s_cars[i].lane = (s_cars[i].lane >= 0.0f) ? 0.62f : -0.62f;
                }
                if (s_cars[i].lane > 0.70f) s_cars[i].lane = 0.70f;
                if (s_cars[i].lane < -0.70f) s_cars[i].lane = -0.70f;
                s_cars[i].lane_t = lnow + RACE_AI_LANE_MIN_MS +
                                   (uint32_t)(race_rand16() % 2600U);
            }
        }
        s_cars[i].dist += (s_cars[i].speed - s_speed_ms * 0.10f) * dt;""", tag='ai_behavior')

rep(
    """            s_cars[i].dist = 1.5f + 0.35f * (float)((s_car_respawn + i) % 4);
            s_cars[i].lane = RACE_CAR_LANES[s_car_respawn % 3];
            s_car_respawn++;""",
    """            s_cars[i].dist = 1.5f + 0.35f * (float)((s_car_respawn + i) % 4);
            s_cars[i].lane = RACE_CAR_LANES[s_car_respawn % 3];
            s_cars[i].lane_t = HAL_GetTick() + RACE_AI_LANE_MIN_MS +
                               (uint32_t)((s_car_respawn * 733U) % 2000U);
            s_car_respawn++;""", tag='ai_respawn')

# ================= 8) 粒子函数（插在 v2b 出界提示函数前） =================
rep(
    """/* v2b：出界提示改为上方空白区居中小字（3x5，2.5Hz 闪）；不再压车/路 */""",
    """/* v2c：粒子（火花/胎烟）——道路带顶部近场散点，数量上限小 */
static uint16_t race_rand16(void)
{
    uint16_t v = s_pfx_seed;
    v ^= (uint16_t)(v << 7);
    v ^= (uint16_t)(v >> 9);
    v ^= (uint16_t)(v << 8);
    s_pfx_seed = v;
    return v;
}

static void race_spark_burst(int cx, int cy, int n)
{
    int i;
    for (i = 0; i < n; i++) {
        race_pfx_t *p = &s_sparks[s_spark_next];
        s_spark_next = (uint8_t)((s_spark_next + 1U) % RACE_SPARK_MAX);
        p->x = (int16_t)clampi(cx + (int)(race_rand16() % 15U) - 7, 2, RW - 2);
        p->y = (int16_t)clampi(cy + (int)(race_rand16() % 7U) - 3, HORIZON + 8, ROAD_BOTTOM - 1);
        p->vx = (int8_t)((int)(race_rand16() % 9U) - 4);
        p->vy = (int8_t)(-1 - (int)(race_rand16() % 3U));
        p->ttl = (uint8_t)(120U + (race_rand16() % 220U));   /* 120~340ms */
        p->life = p->ttl;
    }
}

static void race_smoke_puff(int cx, int cy, int outward)
{
    race_pfx_t *p = &s_smoke[s_smoke_next];
    s_smoke_next = (uint8_t)((s_smoke_next + 1U) % RACE_SMOKE_MAX);
    p->x = (int16_t)clampi(cx + (int)(race_rand16() % 7U) - 3, 2, RW - 2);
    p->y = (int16_t)clampi(cy + (int)(race_rand16() % 6U), HORIZON + 20, ROAD_BOTTOM - 2);
    p->vx = (int8_t)(outward + (int)((int)(race_rand16() % 3U) - 1));
    p->vy = (int8_t)(-1 - (int)(race_rand16() % 2U));
    p->ttl = (uint8_t)(220U + (race_rand16() % 220U));       /* 220~440ms */
    p->life = p->ttl;
}

static void race_particles_update(float dt)
{
    uint32_t ms = (uint32_t)(dt * 1000.0f);
    int i;
    if (ms == 0U) ms = 1U;
    for (i = 0; i < (int)RACE_SPARK_MAX; i++) {
        race_pfx_t *p = &s_sparks[i];
        if (p->life == 0U) continue;
        p->vy = (int8_t)clampi((int)p->vy + 1, -8, 8);       /* 重力 */
        p->x = (int16_t)clampi((int)p->x + (int)p->vx, 0, RW - 1);
        p->y = (int16_t)clampi((int)p->y + (int)p->vy, HORIZON, ROAD_BOTTOM - 1);
        p->life = (p->life > ms) ? (uint8_t)(p->life - ms) : 0U;
    }
    for (i = 0; i < (int)RACE_SMOKE_MAX; i++) {
        race_pfx_t *p = &s_smoke[i];
        if (p->life == 0U) continue;
        p->x = (int16_t)clampi((int)p->x + (int)p->vx, 0, RW - 1);
        p->y = (int16_t)clampi((int)p->y + (int)p->vy, HORIZON, ROAD_BOTTOM - 2);
        p->life = (p->life > ms) ? (uint8_t)(p->life - ms) : 0U;
    }
}

static void race_particles_draw(int y0, int rows)
{
    int i;
    for (i = 0; i < (int)RACE_SPARK_MAX; i++) {
        const race_pfx_t *p = &s_sparks[i];
        if (p->life == 0U) continue;
        hud_span(y0, rows, p->x, p->y, 1, ((p->life >> 6) & 1U) ? C_SPARK2 : C_SPARK);
        if (p->life > 240U) hud_span(y0, rows, p->x + 1, p->y, 1, C_SPARK);
    }
    for (i = 0; i < (int)RACE_SMOKE_MAX; i++) {
        const race_pfx_t *p = &s_smoke[i];
        if (p->life == 0U) continue;
        if (p->y <= (HORIZON + 24)) continue;                /* 只近场 */
        hud_span(y0, rows, p->x, p->y, 2, ((p->life >> 7) & 1U) ? C_SMOKE2 : C_SMOKE);
        if (p->life > 260U) hud_span(y0, rows, p->x + 1, p->y - 1, 1, C_SMOKE2);
    }
}

static void race_particles_reset(void)
{
    int i;
    for (i = 0; i < (int)RACE_SPARK_MAX; i++) { s_sparks[i].life = 0U; }
    for (i = 0; i < (int)RACE_SMOKE_MAX; i++) { s_smoke[i].life = 0U; }
    s_smoke_t = 0U;
}

/* v2b：出界提示改为上方空白区居中小字（3x5，2.5Hz 闪）；不再压车/路 */""", tag='particles')

# ================= 9) 天空云带 + 夜色调/暗角 =================
rep(
    """/* 黄昏天顶固定星星（参考图风格，确定性位置） */""",
    """/* v2c：1~2 层可横移云带（预计算高度表，运行时按视差偏移取样） */
static void race_build_clouds(void)
{
    int x;
    for (x = 0; x < 512; x++) {
        float xx = (float)x;
        float h = 9.0f + 5.0f * sinf(xx * 0.031f) + 4.0f * sinf(xx * 0.017f + 1.7f) +
                  3.0f * sinf(xx * 0.071f + 0.4f);
        s_cloud_h[x] = (uint8_t)clampi((int)h, 0, 22);
    }
}

/* 黄昏天顶固定星星（参考图风格，确定性位置） */""", tag='clouds_fn')

rep(
    """        {
            uint16_t plain = mix565(S_SKY_STOP[i], S_SKY_STOP[i + 1], f);
            s_sky_plain[y] = plain;
            s_sky_csw[y]   = CSW16(plain);
        }
    }""",
    """        {
            uint16_t plain = mix565(S_SKY_STOP[i], S_SKY_STOP[i + 1], f);
            /* v2c：夜色调（轻微压暗偏紫）+ 上下暗角 */
            int dx = y - HORIZON / 2;
            uint16_t vig = (uint16_t)clampi((dx * dx * 420) / (HORIZON * HORIZON), 0, 120);
            plain = mix565(plain, C(0x120E1A), 26);
            plain = mix565(plain, C(0x000000), vig);
            s_sky_plain[y] = plain;
            s_sky_csw[y]   = CSW16(plain);
        }
    }
    race_build_clouds();""", tag='sky_tint')

rep(
    """    /* v1h：星星按行表覆盖（每行 0~2 颗，避免逐像素扫 14 颗） */""",
    """    /* v2c：1~2 层云带视差（只在上半天空、避开太阳与山体） */
    if ((y >= 10) && (y <= 38)) {
        int off1 = s_cloud_off;
        int off2 = (s_cloud_off / 2) + 200;
        int x;
        for (x = 0; x < RW; x++) {
            int h1 = (int)s_cloud_h[(x + off1) & 511];
            int h2 = (int)s_cloud_h[(x + off2) & 511];
            int y1 = 30 - (h1 * 2) / 3;
            int y2 = 38 - (h2 * 2) / 3;
            int f = 0;
            int dxs = x - 236;
            int dys = y - 44;
            if ((y >= y1) && (y <= 30)) f = 140;
            else if ((y >= y2) && (y <= 38)) f = 85;
            if ((f != 0) && ((dxs * dxs + dys * dys) > 700)) {
                dst[x] = CSW16(mix565(s_sky_plain[y], C_CLOUD, (uint16_t)f));
            }
        }
    }
    /* v1h：星星按行表覆盖（每行 0~2 颗，避免逐像素扫 14 颗） */""", tag='cloud_draw')

# ================= 10) 道路指数雾 + 夜色调 =================
rep(
    """        /* 地平线附近混雾，远处淡出 */
        if (i < 14) {
            uint16_t fw = (uint16_t)(int)((1.0f - (float)i / 14.0f) * 190.0f);
            grass = mix565(grass, P_FOG, fw);
            road  = mix565(road, P_FOG, fw);
            sh    = mix565(sh, P_FOG, fw);
        }""",
    """        /* v2c：夜色调 + 指数距离雾（地平线附近更浓） */
        grass = mix565(grass, C(0x0E0C14), 22);
        road  = mix565(road, C(0x0E0C14), 22);
        sh    = mix565(sh, C(0x0E0C14), 20);
        if (i < 20) {
            float k = 1.0f - (float)i / 20.0f;
            uint16_t fw = (uint16_t)(int)(k * k * 235.0f);
            grass = mix565(grass, P_FOG, fw);
            road  = mix565(road, P_FOG, fw);
            sh    = mix565(sh, P_FOG, fw);
        }""", tag='road_fog')

# ================= 11) 碰撞/出界粒子 & 音效事件 =================
rep(
    """                s_shake_ms = 280U;
                usb_printf("[RACE] hit car=%u gap=%u lane=%d spd=%u\\r\\n",""",
    """                s_shake_ms = 280U;
                {
                    int cxp = ((int)s_car_x0[i] + (int)s_car_x1[i]) / 2;
                    race_spark_burst(cxp, (int)s_car_ybot[i] - 2, 8);
                }
                race_audio_hook_event(RACE_AE_CRASH);
                usb_printf("[RACE] hit car=%u gap=%u lane=%d spd=%u\\r\\n",""", tag='hit_fx')

rep(
    """            s_shake_ms = 240U;
            usb_printf("[RACE] wall side=%d spd=%u n=%lu\\r\\n", side,""",
    """            s_shake_ms = 240U;
            race_spark_burst(160 + side * 110, ROAD_BOTTOM - 6, 10);
            race_audio_hook_event(RACE_AE_CRASH);
            usb_printf("[RACE] wall side=%d spd=%u n=%lu\\r\\n", side,""", tag='wall_fx')

rep(
    """            s_shake_ms = 320U;
            usb_printf("[RACE] offpen t=%lums spd=%u offn=%lu\\r\\n",""",
    """            s_shake_ms = 320U;
            race_smoke_puff(160, ROAD_BOTTOM - 10, 0);
            race_smoke_puff(150, ROAD_BOTTOM - 8, -1);
            race_smoke_puff(172, ROAD_BOTTOM - 9, 1);
            race_audio_hook_event(RACE_AE_OFFTRACK);
            usb_printf("[RACE] offpen t=%lums spd=%u offn=%lu\\r\\n",""", tag='offpen_fx')

rep(
    """    usb_printf("[RACE] finish total=%lums best=%lums pos=%u pass=%lu\\r\\n",""",
    """    race_audio_hook_event(RACE_AE_FINISH);
    usb_printf("[RACE] finish total=%lums best=%lums pos=%u pass=%lu\\r\\n",""", tag='finish_fx')

# ================= 12) race_update 尾部：云视差 + 漂移胎烟 + 粒子 + 音效 + 横幅计时 =================
rep(
    """    /* 行驶距离 -> 弯道曲率（确定性缓变） */
    s_dist_m += s_speed_ms * dt;
    s_curve = 0.60f * sinf(s_dist_m * 0.012f) + 0.30f * sinf(s_dist_m * 0.0047f + 1.9f);

    race_cars_update(dt);
    race_game_update(dt);
    race_hud_update();""",
    """    /* 行驶距离 -> 弯道曲率（确定性缓变） */
    s_dist_m += s_speed_ms * dt;
    s_curve = 0.60f * sinf(s_dist_m * 0.012f) + 0.30f * sinf(s_dist_m * 0.0047f + 1.9f);
    /* v2c：云带视差偏移（转向/弯道为主，缓慢滚动） */
    s_cloud_off = (int)(s_car_x * 46.0f + s_curve * 58.0f + s_dist_m * 0.35f);

    /* v2c：漂移胎烟（横向速度大时后轮附近，70ms 一撮） */
    if ((fabsf(s_lat_v) > 1.15f) && (s_speed_ms > 14.0f)) {
        s_smoke_t = (uint16_t)(s_smoke_t + (uint32_t)(dt * 1000.0f));
        if (s_smoke_t >= 70U) {
            s_smoke_t = 0U;
            race_smoke_puff((s_lat_v > 0.0f) ? 168 : 152, 108, (s_lat_v > 0.0f) ? -1 : 1);
        }
    }
    race_particles_update(dt);
    race_audio_hook_engine(s_hud_rpm, (uint16_t)(s_speed_ms * 3.6f + 0.5f));

    /* v2c：名次横幅 1.5s 后消失 */
    if ((s_banner_kind != 0U) &&
        ((uint32_t)(HAL_GetTick() - s_banner_t0) >= RACE_BANNER_MS)) {
        s_banner_kind = 0U;
    }
    race_cars_update(dt);
    race_game_update(dt);
    race_hud_update();""", tag='update_tail')

# ================= 13) 渲染：粒子插入（车后、A 柱前） =================
rep(
    """            race_speed_lines_draw(y0, rows);
            race_cars_overlay(y0, rows);
            race_apillar_road(y0, rows);""",
    """            race_speed_lines_draw(y0, rows);
            race_cars_overlay(y0, rows);
            race_particles_draw(y0, rows);
            race_apillar_road(y0, rows);""", tag='render_pfx')

# ================= 14) 字体：加 '^' 'v' =================
rep("""static const uint8_t FONT5X7_UP[30][7] = {""",
    """static const uint8_t FONT5X7_UP[32][7] = {""", tag='font_size')
rep("""    { 0x1F, 0x01, 0x02, 0x04, 0x08, 0x10, 0x1F },  /* Z */""",
    """    { 0x1F, 0x01, 0x02, 0x04, 0x08, 0x10, 0x1F },  /* Z */
    { 0x04, 0x0A, 0x11, 0x00, 0x00, 0x00, 0x00 },  /* ^ v2c 名次上升 */
    { 0x00, 0x00, 0x00, 0x11, 0x0A, 0x04, 0x00 },  /* v v2c 名次下降 */""", tag='font_rows')
rep("""    case '/': return 28;
    default:  return 29;""",
    """    case '/': return 28;
    case '^': return 30;
    case 'v': return 31;
    default:  return 29;""", tag='font_index')

# ================= 15) 速度线增强（>180km/h） =================
rep(
    """    int i;
    if (s_hud_speed < RACE_SPEEDLINE_KMH) return;
    for (i = 0; i < 6; i++) {
        float ph = s_dist_m * 6.0f + (float)i * 11.7f;
        int y = 88 + (int)fmodf(ph * 3.1f, 26.0f);
        int len = 10 + (int)fmodf(ph * 5.3f, 12.0f);""",
    """    int i;
    int n;
    if (s_hud_speed < RACE_SPEEDLINE_KMH) return;
    n = (s_hud_speed > 180U) ? 10 : 6;      /* v2c：>180 加强 */
    for (i = 0; i < n; i++) {
        float ph = s_dist_m * 6.0f + (float)i * 11.7f;
        int y = 88 + (int)fmodf(ph * 3.1f, 30.0f);
        int len = 10 + (int)fmodf(ph * 5.3f, 12.0f) +
                  ((s_hud_speed > 180U) ? 6 : 0);""", tag='speedlines')

# 保留 i 的用法不变，循环尾部仍是 hud_span；无需改

# ================= 16) 文字底框/阴影 helpers =================
rep(
    """/* MENU / COUNTDOWN / FINISH 叠加层（画在道路带内，GPS 每帧刷新） */
static void race_state_overlay(int y0, int rows)""",
    """/* v2c：文字底框（深色实心底带，替代半透明） */
static void hud_panel(int y0, int rows, int x, int y, int w, int h)
{
    int j;
    for (j = y; j < y + h; j++) hud_span(y0, rows, x, j, w, C_VEIL);
}

/* v2c：带 1px 暗影的大字（黄昏背景可读性） */
static void hud_text5_shadow(int y0, int rows, int x, int y, int scale, const char *t, uint16_t col)
{
    hud_text5(y0, rows, x + 1, y + 1, scale, t, C_CAR_SHAD);
    hud_text5(y0, rows, x, y, scale, t, col);
}

/* MENU / COUNTDOWN / FINISH 叠加层（画在道路带内，GPS 每帧刷新） */
static void race_state_overlay(int y0, int rows)""", tag='panel_helpers')

# ================= 17) 菜单/倒计时/完赛布局 =================
rep(
    """    if (s_state == RACE_ST_MENU) {
        hud_text5(y0, rows, 82, 70, 2, "RACE DEMO", C_TACH_WHITE);
        hud_text5(y0, rows, 100, 94, 1, "HOLD BRAKE", C_LED_AMBER);
        hud_text5(y0, rows, 100, 102, 1, "TO START", C_LED_AMBER);
        hud_text5(y0, rows, 88, 110, 1, "3 LAPS 1500M", C_LABEL);
    } else if (s_state == RACE_ST_COUNTDOWN) {
        uint32_t el = now - s_cd_t0;
        int step = (int)(el / 1000U);
        char big[4];
        if (step <= 2) big[0] = (char)('3' - step); else big[0] = 'G';
        big[1] = '\\0';
        if (step <= 2) {
            hud_text5(y0, rows, 145, 74, 6, big, C_LED_RED);
        } else {
            hud_text5(y0, rows, 142, 74, 6, "GO", C_LED_GREEN);
        }
        hud_text5(y0, rows, 110, 64, 1, "GET READY", C_LABEL);
    } else if (s_state == RACE_ST_RACE) {
        if ((uint32_t)(now - s_race_t0) < RACE_GO_MS) {
            hud_text5(y0, rows, 142, 74, 6, "GO", C_LED_GREEN);
        }
        race_race_hud(y0, rows);
        if (s_off != 0U) race_offtrack_hud(y0, rows);""",
    """    if (s_state == RACE_ST_MENU) {
        /* v2c：标题暗影 + 底框；提示两行与 LAPS 行拉开间距（全部 > y64 道路带） */
        hud_text5_shadow(y0, rows, 82, 66, 2, "RACE DEMO", C_TACH_WHITE);
        hud_panel(y0, rows, 70, 84, 180, 32);
        hud_text5(y0, rows, 100, 88, 1, "HOLD BRAKE", C_LED_AMBER);
        hud_text5(y0, rows, 100, 96, 1, "TO START", C_LED_AMBER);
        hud_text5(y0, rows, 88, 108, 1, "3 LAPS 1500M", C_TACH_WHITE);
    } else if (s_state == RACE_ST_COUNTDOWN) {
        uint32_t el = now - s_cd_t0;
        int step = (int)(el / 1000U);
        char big[4];
        if (step <= 2) big[0] = (char)('3' - step); else big[0] = 'G';
        big[1] = '\\0';
        hud_panel(y0, rows, 100, 64, 120, 10);
        hud_text5(y0, rows, 110, 66, 1, "GET READY", C_TACH_WHITE);
        if (step <= 2) {
            hud_text5_shadow(y0, rows, 147, 78, 5, big, C_LED_RED);
        } else {
            hud_text5_shadow(y0, rows, 130, 78, 5, "GO", C_LED_GREEN);
        }
    } else if (s_state == RACE_ST_RACE) {
        if ((uint32_t)(now - s_race_t0) < RACE_GO_MS) {
            hud_text5_shadow(y0, rows, 130, 78, 5, "GO", C_LED_GREEN);
        }
        race_race_hud(y0, rows);
        if (s_off != 0U) race_offtrack_hud(y0, rows);
        if (s_banner_kind != 0U) {
            char bb[8];
            bb[0] = 'P';
            bb[1] = (char)('0' + (char)s_pos);
            bb[2] = (s_banner_kind == 1U) ? '^' : 'v';
            bb[3] = '\\0';
            hud_panel(y0, rows, 246, 86, 62, 10);
            hud_text5(y0, rows, 250, 88, 1, bb,
                      (s_banner_kind == 1U) ? C_LED_GREEN : C_LED_RED);
        }""", tag='overlay_menu_countdown_race')

rep(
    """    } else if (s_state == RACE_ST_FINISH) {
        hud_text5(y0, rows, 100, 66, 3, "FINISH", C_TACH_WHITE);
        race_fmt_time(buf, s_total_ms);
        hud_text5(y0, rows, 70, 92, 1, "TOTAL ", C_TACH_WHITE);
        hud_text5(y0, rows, 70 + 6 * 6, 92, 1, buf, C_TACH_WHITE);
        race_fmt_time(buf, s_best_lap);
        hud_text5(y0, rows, 70, 100, 1, "BEST  ", C_TACH_WHITE);
        hud_text5(y0, rows, 70 + 6 * 6, 100, 1, buf, C_LED_AMBER);
        {
            char b2[16];
            b2[0] = 'P'; b2[1] = 'O'; b2[2] = 'S'; b2[3] = ' ';
            b2[4] = (char)('0' + s_pos);
            b2[5] = '/';
            b2[6] = '0' + (char)RACE_POS_MAX;
            b2[7] = '\\0';
            hud_text5(y0, rows, 70, 108, 1, b2, C_TACH_WHITE);
        }
        if (((now / 400U) & 1U) == 0U) {
            hud_text5(y0, rows, 190, 108, 1, "PRESS KEY", C_LED_RED);
        }
    }""",
    """    } else if (s_state == RACE_ST_FINISH) {
        int li;
        /* v2c：结果页增强——底框、TOTAL/BEST、POS 大字、LAP1/2/3 分段 */
        hud_panel(y0, rows, 52, 64, 218, 54);
        hud_text5_shadow(y0, rows, 100, 66, 2, "FINISH", C_TACH_WHITE);
        race_fmt_time(buf, s_total_ms);
        hud_text5(y0, rows, 62, 82, 1, "TOTAL ", C_TACH_WHITE);
        hud_text5(y0, rows, 62 + 6 * 6, 82, 1, buf, C_TACH_WHITE);
        race_fmt_time(buf, s_best_lap);
        hud_text5(y0, rows, 62, 90, 1, "BEST  ", C_TACH_WHITE);
        hud_text5(y0, rows, 62 + 6 * 6, 90, 1, buf, C_LED_AMBER);
        for (li = 0; li < 3; li++) {
            char lb[12];
            lb[0] = 'L'; lb[1] = (char)('1' + li); lb[2] = ' ';
            if (s_lap_t[li] != 0U) {
                race_fmt_time(&lb[3], s_lap_t[li]);
            } else {
                lb[3] = '-'; lb[4] = '-'; lb[5] = '-'; lb[6] = '\\0';
            }
            hud_text5(y0, rows, 62, 98 + li * 6, 1, lb,
                      (s_lap_t[li] != 0U) ? C_TACH_WHITE : C_LABEL);
        }
        {
            char b2[8];
            b2[0] = 'P'; b2[1] = (char)('0' + s_pos); b2[2] = '\\0';
            hud_text5(y0, rows, 246, 66, 2, b2,
                      (s_pos == 1U) ? C_LED_AMBER : C_TACH_WHITE);
        }
        if (((now / 400U) & 1U) == 0U) {
            hud_text5(y0, rows, 200, 110, 1, "PRESS KEY", C_LED_RED);
        }
    }""", tag='finish_page')

# ================= 18) 逻辑：分段成绩 / 名次横幅 =================
rep(
    """        if (s_cp >= RACE_CP_PER_LAP) {
            uint32_t lap_ms = now - s_lap_t0;
            if ((s_best_lap == 0U) || (lap_ms < s_best_lap)) s_best_lap = lap_ms;""",
    """        if (s_cp >= RACE_CP_PER_LAP) {
            uint32_t lap_ms = now - s_lap_t0;
            if (s_lap <= 3U) s_lap_t[s_lap - 1U] = lap_ms;      /* v2c：分段成绩 */
            if ((s_best_lap == 0U) || (lap_ms < s_best_lap)) s_best_lap = lap_ms;""", tag='lap_split')

rep(
    """    if (s_pos > RACE_POS_MAX) s_pos = RACE_POS_MAX;
}""",
    """    if (s_pos > RACE_POS_MAX) s_pos = RACE_POS_MAX;
    /* v2c：名次变化 -> 右上角 1.5s 横幅（超车/被超） */
    if ((s_pos_prev != 0U) && (s_pos != s_pos_prev)) {
        s_banner_kind = (s_pos < s_pos_prev) ? 1U : 2U;
        s_banner_t0 = now;
    }
    s_pos_prev = s_pos;
}""", tag='pos_banner')

# ================= 19) 状态复位 =================
rep(
    """    s_dust_seed = 0xACE1U;
    usb_printf("[RACE] state=COUNTDOWN\\r\\n");""",
    """    s_dust_seed = 0xACE1U;
    race_particles_reset();
    s_banner_kind = 0U;
    s_pos_prev = 0U;
    {
        int li;
        for (li = 0; li < 3; li++) s_lap_t[li] = 0U;
    }
    usb_printf("[RACE] state=COUNTDOWN\\r\\n");""", tag='countdown_reset')

rep(
    """    s_pos = 1U;
    s_car_ahead[0] = s_car_ahead[1] = s_car_ahead[2] = 1U;""",
    """    s_pos = 1U;
    s_car_ahead[0] = s_car_ahead[1] = s_car_ahead[2] = 1U;
    /* v2c：粒子/横幅/分段/云偏移初始化 */
    race_particles_reset();
    s_banner_kind = 0U;
    s_pos_prev = 0U;
    s_cloud_off = 0;
    s_cloud_prev_off = 0;
    {
        int li;
        for (li = 0; li < 3; li++) s_lap_t[li] = 0U;
    }""", tag='init_reset')

# ================= 20) 天空带：云脏区触发 =================
rep(
    """    race_sky_band_mask(mask);
    for (bi = 0; bi < RACE_SKY_BANDS; bi++) {""",
    """    race_sky_band_mask(mask);
    /* v2c：云带视差——偏移变化 >=8px 时把云带所在 3 条天空带标脏并整宽刷新 */
    {
        int k;
        int cloud_dirty = 0;
        if (((s_cloud_off - s_cloud_prev_off) >= 8) ||
            ((s_cloud_prev_off - s_cloud_off) >= 8)) {
            cloud_dirty = 1;
            s_cloud_prev_off = s_cloud_off;
            for (k = 0; k < 3; k++) mask[k] = 1U;
        }
        s_cloud_dirty_now = cloud_dirty;
    }
    for (bi = 0; bi < RACE_SKY_BANDS; bi++) {""", tag='cloud_dirty')

# 需要全局/静态变量存当前帧云脏标记：改在状态区加，或直接用局部静态。
rep(
    """static int      s_cloud_prev_off;""",
    """static int      s_cloud_prev_off;
static uint8_t  s_cloud_dirty_now;    /* v2c：本帧云带是否需要整宽刷新 */""", tag='cloud_dirty_var')

# 渲染后覆盖推屏范围
rep(
    """        c0 = s_dirty_x0;
        c1 = s_dirty_x1;""",
    """        c0 = s_dirty_x0;
        c1 = s_dirty_x1;
        if ((s_cloud_dirty_now != 0U) && (bi <= 2)) {
            c0 = 0;
            c1 = RW - 1;                     /* v2c：云带整宽刷新 */
        }""", tag='cloud_flush')

io.open(P, 'w', encoding='utf-8', newline='').write(s)
print('v2c C patch applied, steps=%d, len=%d' % (len(steps), len(s)))
