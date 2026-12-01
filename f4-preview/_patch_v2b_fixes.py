# -*- coding: utf-8 -*-
"""v2b 追加修正（用户实机反馈 A~F）：接管判据/offpen 一罚/护栏防连撞/脱困辅助/转向手感/墙边低速保护"""
import io

P = r'E:\6_harness\car-edc\f4_vcp_dash\Src\race_demo.c'
s = io.open(P, encoding='utf-8').read()


def rep(old, new, cnt=1):
    n = s.count(old)
    assert n == cnt, 'count=%d expected %d for %r' % (n, cnt, old[:70])
    return s.replace(old, new)


# ---- 1) 宏：转向 8°、240°/s、接管窗口、护栏/脱困参数 ----
s = rep(
    """#define RACE_STEER_STEP_DEG   12          /* 编码器 1 格 = 12° */
#define RACE_STEER_MAX_DEG    180""",
    """#define RACE_STEER_STEP_DEG   8           /* v2b：编码器 1 格 = 8°（点按累加） */
#define RACE_STEER_MAX_DEG    180""")

s = rep(
    "#define RACE_STEER_SLEW_DPS   144.0f",
    "#define RACE_STEER_SLEW_DPS   240.0f      /* v2b：实际角以 240°/s 追目标（12° 瞬时跳变太猛） */")

s = rep(
    """#define RACE_WALL_COOL_MS      500U
#define RACE_WALL_SPEED_MUL    0.72f""",
    """#define RACE_WALL_COOL_MS      500U
#define RACE_WALL_SPEED_MUL    0.72f
/* v2b：护栏防连撞 / 脱困辅助 */
#define RACE_WALL_RECOIL_X     1.20f      /* 撞后 x 置回 ±1.20（内侧） */
#define RACE_WALL_RECOIL_VMS   0.60f      /* 横向速度反向 -0.6 m/s 向内 */
#define RACE_WALL_ASSIST_MS    300U       /* 向心转向辅助时长 */
#define RACE_WALL_LOWSPD_KMH   25.0f      /* 低于该车速贴墙只减速不弹 */
#define RACE_OFF_RECOVER_X     0.95f      /* 回到路面判据 |x|<0.95 */
#define RACE_OFF_RECOVER_MS    500U       /* 持续 0.5s 才清出界标志 */
#define RACE_OFF_PULL_MIN_MS   0.60f      /* 出界持续向心辅助下限 m/s */
#define RACE_OFF_PULL_MAX_MS   0.90f      /* 出界持续向心辅助上限 m/s */
#define RACE_STEER_HISPD_KMH   120.0f     /* 高速转向增益折减阈值 */
#define RACE_STEER_HISPD_GAIN  0.60f      /* 高速横向增益 */""")

s = rep(
    """#define RACE_AUTO_ENC_IDLE_MS 3000U       /* 编码器 3s 内有动作即视为手动 */
#define RACE_AUTO_IDLE_MS     5000U       /* 手动后 5s 无输入回 auto */""",
    """#define RACE_AUTO_ENC_IDLE_MS 3000U       /* 编码器 3s 内有动作即视为手动 */
#define RACE_AUTO_IDLE_MS     5000U       /* 手动后 5s 无输入回 auto */
#define RACE_AUTO_ENC_WIN_MS  500U        /* v2b：500ms 内 ≥2 格才接管 */
#define RACE_AUTO_ENC_MIN     2U          /* v2b：最小格数 */""")

# ---- 2) 状态变量 ----
s = rep(
    """static uint8_t  s_off;              /* 1=当前在草地 */
static uint8_t  s_off_pen_done;     /* 本次出界已触发惩罚 */""",
    """static uint8_t  s_off;              /* 1=当前在草地 */
static uint8_t  s_off_pen_done;     /* 本次出界已触发惩罚（一次一罚） */
static uint32_t s_off_pen_n;        /* v2b：本局累计出界罚款次数 offn= */
static uint32_t s_off_recover_ms;   /* v2b：回路面持续计时（|x|<0.95） */
static uint32_t s_wall_assist_ms;   /* v2b：撞墙后向心辅助剩余 ms */
static float    s_lat_v;            /* v2b：横向速度估计（m/s，正=向右） */
static uint8_t  s_enc_ev_n;         /* v2b：500ms 窗口内编码器格数 */
static uint32_t s_enc_ev_t;         /* v2b：最近一格时刻 */""")

# ---- 3) 接管判据 ----
s = rep(
    """static void race_auto_update(uint32_t now)
{
    uint8_t input = 0U;

    if ((s_thr_held != 0U) || (s_brk_held != 0U)) input = 1U;

    if (s_enc_steps != s_enc_last_steps) {
        s_enc_last_steps = s_enc_steps;
        s_enc_move_t = now;
    }
    if ((uint32_t)(now - s_enc_move_t) < RACE_AUTO_ENC_IDLE_MS) input = 1U;

    if (input != 0U) s_input_t0 = now;

    if ((input != 0U) && (s_auto != 0U)) {
        s_auto = 0U;
        s_auto_thr = 0U;
        usb_printf("[RACE] takeover manual\\r\\n");
    } else if ((s_auto == 0U) && ((uint32_t)(now - s_input_t0) >= RACE_AUTO_IDLE_MS)) {
        s_auto = 1U;
        s_auto_thr = 0U;
        usb_printf("[RACE] takeover auto\\r\\n");
    }
}""",
    """static void race_auto_update(uint32_t now)
{
    uint8_t input = 0U;
    const char *why = "btn";

    /* v2b：PB0/PC13 按下直接接管 */
    if ((s_thr_held != 0U) || (s_brk_held != 0U)) {
        input = 1U;
        why = "btn";
    }

    /* v2b：编码器 500ms 内 ≥2 格才接管；单格只做转向微调（auto 时被 P 控制覆盖） */
    if (s_enc_steps != s_enc_last_steps) {
        s_enc_last_steps = s_enc_steps;
        if ((uint32_t)(now - s_enc_ev_t) <= RACE_AUTO_ENC_WIN_MS) {
            if (s_enc_ev_n < 255U) s_enc_ev_n++;
        } else {
            s_enc_ev_n = 1U;
        }
        s_enc_ev_t = now;
        s_enc_move_t = now;
        s_input_t0 = now;
    }
    if ((s_enc_ev_n >= RACE_AUTO_ENC_MIN) &&
        ((uint32_t)(now - s_enc_ev_t) <= RACE_AUTO_ENC_WIN_MS)) {
        input = 1U;
        why = "enc2";
    }

    if (input != 0U) s_input_t0 = now;

    if ((input != 0U) && (s_auto != 0U)) {
        s_auto = 0U;
        s_auto_thr = 0U;
        s_enc_ev_n = 0U;
        usb_printf("[RACE] takeover manual why=%s\\r\\n", why);
    } else if ((s_auto == 0U) && ((uint32_t)(now - s_input_t0) >= RACE_AUTO_IDLE_MS)) {
        s_auto = 1U;
        s_auto_thr = 0U;
        s_enc_ev_n = 0U;
        usb_printf("[RACE] takeover auto\\r\\n");
    }
}""")

# ---- 4) 横向运动 + 护栏 + 出界（整块替换） ----
s = rep(
    """    /* 横向：转向 + 弯道离心 */
    s_car_x += (s_steer_s / 180.0f) * (s_speed_ms / 18.0f) * 1.10f * dt *
               ((s_off != 0U) ? RACE_OFF_GRIP : 1.0f);
    s_car_x -= s_curve * (s_speed_ms / 45.0f) * 0.55f * dt;
    if (fabsf(s_car_x) > RACE_CAR_HALF_LIMIT) {
        s_car_x = (s_car_x < 0.0f) ? -RACE_CAR_HALF_LIMIT : RACE_CAR_HALF_LIMIT;
    }""",
    """    /* 横向：转向 + 弯道离心（v2b：>120km/h 横向增益 0.6） */
    {
        float lat_gain = ((s_speed_ms * 3.6f) > RACE_STEER_HISPD_KMH) ? RACE_STEER_HISPD_GAIN : 1.0f;
        float lat_v = (s_steer_s / 180.0f) * (s_speed_ms / 18.0f) * 1.10f * lat_gain *
                      ((s_off != 0U) ? RACE_OFF_GRIP : 1.0f);
        lat_v -= s_curve * (s_speed_ms / 45.0f) * 0.55f;
        s_lat_v = lat_v;
        s_car_x += lat_v * dt;
        if (fabsf(s_car_x) > RACE_CAR_HALF_LIMIT) {
            s_car_x = (s_car_x < 0.0f) ? -RACE_CAR_HALF_LIMIT : RACE_CAR_HALF_LIMIT;
        }
    }""")

s = rep(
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
    }""",
    """    /* ---- v2b：护栏防连撞：仅"横向速度朝墙外 + 穿越阈值"时判一次 ---------- */
    if (fabsf(s_car_x) >= (RACE_CAR_HALF_LIMIT - 0.001f)) {
        uint32_t tnow = HAL_GetTick();
        int side = (s_car_x > 0.0f) ? 1 : -1;
        int moving_out = ((side > 0) && (s_lat_v > 0.02f)) ||
                         ((side < 0) && (s_lat_v < -0.02f));

        if ((s_speed_ms * 3.6f) < RACE_WALL_LOWSPD_KMH) {
            /* 低速保护：贴墙只减速/回正，不判碰撞、不弹 */
            s_car_x = (float)side * (RACE_CAR_HALF_LIMIT - 0.04f);
            s_speed_ms *= 0.995f;
            s_wall_assist_ms = RACE_WALL_ASSIST_MS;
        } else if (moving_out && ((uint32_t)(tnow - s_wall_last_ms) >= RACE_WALL_COOL_MS)) {
            s_wall_last_ms = tnow;
            s_wall_n++;
            s_speed_ms *= RACE_WALL_SPEED_MUL;
            s_car_x = (float)side * RACE_WALL_RECOIL_X;       /* 置回内侧 */
            s_lat_v = (float)(-side) * RACE_WALL_RECOIL_VMS;  /* 横向速度反向向内 */
            s_wall_assist_ms = RACE_WALL_ASSIST_MS;
            s_shake_ms = 240U;
            usb_printf("[RACE] wall side=%d spd=%u n=%lu\\r\\n", side,
                       (unsigned)(s_speed_ms * 3.6f + 0.5f),
                       (unsigned long)s_wall_n);
        }
    }
    /* 撞墙后 300ms 向心转向辅助 */
    if (s_wall_assist_ms > 0U) {
        uint32_t wd = (uint32_t)(dt * 1000.0f);
        if (wd > s_wall_assist_ms) wd = s_wall_assist_ms;
        s_wall_assist_ms -= wd;
        s_car_x -= ((s_car_x > 0.0f) ? 1.0f : -1.0f) * 0.8f * dt;
    }""")

# ---- 5) 出界（episode / 一次一罚 / 持续脱困辅助） ----
s = rep(
    """    /* ---- v2a：出界（草地）判定：阻力/限速/抖动/惩罚 ------------------------ */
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
    }""",
    """    /* ---- v2b：出界（草地）判定：阻力/限速/一次一罚 + 持续脱困辅助 ---------- */
    if (fabsf(s_car_x) > 1.0f) {
        uint32_t tnow = HAL_GetTick();
        int side = (s_car_x > 0.0f) ? 1 : -1;
        if (s_off == 0U) {
            s_off = 1U;
            s_off_t0 = tnow;
            s_off_pen_done = 0U;
            s_off_recover_ms = 0U;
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
            s_off_pen_done = 1U;            /* 本次出界只罚一次，直到回路面并稳定 0.5s */
            s_off_pen_n++;
            s_speed_ms *= RACE_OFF_PEN_MUL;
            s_pen_pull_ms = RACE_OFF_PULL_MS;
            s_shake_ms = 320U;
            usb_printf("[RACE] offpen t=%lums spd=%u offn=%lu\\r\\n",
                       (unsigned long)s_off_ms,
                       (unsigned)(s_speed_ms * 3.6f + 0.5f),
                       (unsigned long)s_off_pen_n);
        }
        /* v2b：出界期间持续向路心辅助（速度越快越强 0.6~0.9 m/s） */
        {
            float pull = RACE_OFF_PULL_MIN_MS +
                (RACE_OFF_PULL_MAX_MS - RACE_OFF_PULL_MIN_MS) *
                ((s_speed_ms > 50.0f) ? 1.0f : (s_speed_ms / 50.0f));
            s_car_x -= (float)side * pull * dt;
        }
    } else {
        if (fabsf(s_car_x) < RACE_OFF_RECOVER_X) {
            s_off_recover_ms += (uint32_t)(dt * 1000.0f);
        } else {
            s_off_recover_ms = 0U;
        }
        if (s_off_recover_ms >= RACE_OFF_RECOVER_MS) {
            s_off = 0U;
            s_off_ms = 0U;
            s_off_pen_done = 0U;
            s_off_recover_ms = 0U;
        }
    }""")

# ---- 6) 1Hz 日志：off 仍是出界 episode，另加 offn / walln ----
s = rep(
    """        usb_printf("[RACE] fps=%lu min=%lu draw_us=%lu spi_us=%lu wait_us=%lu bands=%lu px=%lu spi_err=%lu dma=%u presc=%u spd=%u gear=%u thr=%u brk=%u enc=%d steer=%d auto=%u col=%lu off=%lu lap=%u cp=%u state=%u\\r\\n",""",
    """        usb_printf("[RACE] fps=%lu min=%lu draw_us=%lu spi_us=%lu wait_us=%lu bands=%lu px=%lu spi_err=%lu dma=%u presc=%u spd=%u gear=%u thr=%u brk=%u enc=%d steer=%d auto=%u col=%lu off=%lu offn=%lu walln=%lu lap=%u cp=%u state=%u\\r\\n",""")

s = rep(
    """                   (unsigned)s_auto, (unsigned long)s_hit_n, (unsigned long)s_off_n,
                   (unsigned)s_lap, (unsigned)s_cp, (unsigned)s_state);""",
    """                   (unsigned)s_auto, (unsigned long)s_hit_n, (unsigned long)s_off_n,
                   (unsigned long)s_off_pen_n, (unsigned long)s_wall_n,
                   (unsigned)s_lap, (unsigned)s_cp, (unsigned)s_state);""")

# ---- 7) Race_Init 复位新状态 ----
s = rep(
    """    s_hit_n = 0U;
    s_wall_n = 0U;
    s_off_n = 0U;""",
    """    s_hit_n = 0U;
    s_wall_n = 0U;
    s_off_n = 0U;
    s_off_pen_n = 0U;
    s_off_recover_ms = 0U;
    s_wall_assist_ms = 0U;
    s_lat_v = 0.0f;
    s_enc_ev_n = 0U;
    s_enc_ev_t = 0U;""", 2)   # Race_Init + race_start_countdown 两处复位

io.open(P, 'w', encoding='utf-8', newline='').write(s)
print('v2b fixes applied')
