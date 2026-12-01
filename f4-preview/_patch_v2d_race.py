# -*- coding: utf-8 -*-
"""v2d 补丁：山丘视差 + 相机横移 + 出界体感 + 转向回中 + DEV/FORMAL 按键映射。

改动文件：
  Inc\board_config.h  -- 新增 §9 按键映射（DEV/FORMAL）
  Src\main.c          -- 横幅打印 keymap
  Src\dashboard.c     -- DEV 映射：PC13=油门 PB0=刹车 PA8/长按刹车=模式，上电直接 RUN
  Src\race_demo.c     -- 山丘层/相机横移/草地纹理/红边警示/大 OFF TRACK/尘土增多/
                         出界持续抖动/转向自动回中/keymap 输入/自动接管任一输入
断言失败即停（不会写盘）。
"""
import io

ROOT = r'E:\6_harness\car-edc\f4_vcp_dash'
steps = 0


def load(p):
    return io.open(p, encoding='utf-8', newline='').read()


def save(p, s):
    io.open(p, 'w', encoding='utf-8', newline='').write(s)


def rep(s, path, old, new):
    global steps
    assert s.count(old) == 1, '[%s] count=%d for %r' % (path, s.count(old), old[:70])
    steps += 1
    return s.replace(old, new)


# ======================= board_config.h =======================
p = ROOT + r'\Inc\board_config.h'
s = load(p)
rep(s, 'board_config.h', "#endif /* __BOARD_CONFIG_H */", """/* ------------------------------------------------------------------ */
/* 9. 按键映射（v2d，DEV/FORMAL 两套 build 用宏区分，不再硬编码）        */
/*    DEV   （开发板 build，BOARD_SELECT=VALIDATION）：                  */
/*        油门=PC13（按住有效）、刹车=PB0（编码器按下）、转向=PA6/PA7，  */
/*        模式/VC-RS=PA8（未接时用“长按刹车>=1s”切模式）；              */
/*        取消 PC13 双击待机，上电即工作（dev build）。                  */
/*    FORMAL（V3 正式版 build，BOARD_SELECT=FORMAL）：                   */
/*        油门=PB10、刹车=PB14、转向=PA6/PA7、点火=PC13、模式=PA8、     */
/*        PB0=预留 aux（本版未用）。                                    */
/* ------------------------------------------------------------------ */
#define BOARD_KEYMAP_DEV     1
#define BOARD_KEYMAP_FORMAL  2

#if (BOARD_SELECT == BOARD_FORMAL)
  #define BOARD_KEYMAP        BOARD_KEYMAP_FORMAL
  #define BOARD_KEYMAP_NAME   "FORMAL"
  #define KM_THR_PORT         GPIOB
  #define KM_THR_PIN          GPIO_PIN_10
  #define KM_BRK_PORT         GPIOB
  #define KM_BRK_PIN          GPIO_PIN_14
  #define KM_IGN_PORT         GPIOC
  #define KM_IGN_PIN          GPIO_PIN_13
  #define KM_MODE_PORT        GPIOA
  #define KM_MODE_PIN         GPIO_PIN_8
  #define KM_DEV_POWERUP_RUN  0
#else
  #define BOARD_KEYMAP        BOARD_KEYMAP_DEV
  #define BOARD_KEYMAP_NAME   "DEV"
  #define KM_THR_PORT         GPIOC
  #define KM_THR_PIN          GPIO_PIN_13
  #define KM_BRK_PORT         GPIOB
  #define KM_BRK_PIN          GPIO_PIN_0
  #define KM_MODE_PORT        GPIOA
  #define KM_MODE_PIN         GPIO_PIN_8
  #define KM_DEV_POWERUP_RUN  1
#endif

#endif /* __BOARD_CONFIG_H */""")
save(p, s)

# ======================= main.c =======================
p = ROOT + r'\Src\main.c'
s = load(p)
rep(s, 'main.c',
    'usb_printf("[SYS] board=%s build=v3.1\\r\\n", BOARD_NAME);',
    'usb_printf("[SYS] board=%s keymap=%s build=v3.2\\r\\n", BOARD_NAME, BOARD_KEYMAP_NAME);')
rep(s, 'main.c',
    'usb_printf("[SYS] race demo v0 (RACE_DEMO) spi presc=%d\\r\\n", (int)RACE_SPI_PRESC);',
    'usb_printf("[SYS] race demo v2d (RACE_DEMO) spi presc=%d keymap=%s\\r\\n",\n'
    '                       (int)RACE_SPI_PRESC, BOARD_KEYMAP_NAME);')
save(p, s)

# ======================= dashboard.c =======================
p = ROOT + r'\Src\dashboard.c'
s = load(p)
# a) DEV 状态量
rep(s, 'dashboard.c',
    'static uint8_t  s_brake_prev;',
    'static uint8_t  s_brake_prev;\n'
    '#if (BOARD_SELECT == BOARD_VALIDATION)\n'
    '/* v2d DEV 映射：PA8 模式键（15ms 消抖）/ 长按刹车(PB0) 1s 备用切皮肤 */\n'
    'static uint8_t  s_mode_prev, s_mode_stable;\n'
    'static uint32_t s_mode_t;\n'
    'static uint8_t  s_brake_hold_fired;\n'
    'static uint32_t s_brake_hold_t;\n'
    '#endif')
# b) Init 里初始化 PA8
rep(s, 'dashboard.c',
    '    /* EC11 编码器：A=PA6 / B=PA7 / PUSH=PB0 */\n    Encoder_Init();',
    '    /* EC11 编码器：A=PA6 / B=PA7 / PUSH=PB0（v2d DEV：PUSH 改为刹车） */\n    Encoder_Init();\n'
    '    /* v2d DEV：PA8 = 模式/VC-RS 切换键（上拉输入；未接时用长按刹车 1s 备用） */\n'
    '    {\n'
    '        GPIO_InitTypeDef g = {0};\n'
    '        __HAL_RCC_GPIOA_CLK_ENABLE();\n'
    '        g.Pin   = KM_MODE_PIN;\n'
    '        g.Mode  = GPIO_MODE_INPUT;\n'
    '        g.Pull  = GPIO_PULLUP;\n'
    '        g.Speed = GPIO_SPEED_FREQ_LOW;\n'
    '        HAL_GPIO_Init(KM_MODE_PORT, &g);\n'
    '    }')
# c) 上电即工作（DEV）
rep(s, 'dashboard.c',
    '    Rs_Init(s_lcd);\n    draw_standby();\n    s_last_tick = HAL_GetTick();',
    '    Rs_Init(s_lcd);\n'
    '#if (BOARD_SELECT == BOARD_VALIDATION)\n'
    '    /* v2d DEV：PC13 改为油门、PB0 改为刹车 → 取消双击待机，上电直接点火进入行车 */\n'
    '    dash_power_on();\n'
    '#else\n'
    '    draw_standby();\n'
    '#endif\n'
    '    s_last_tick = HAL_GetTick();')
# d) RUN 态：DEV 双击熄火 → 换成模式/皮肤切换（PA8 单击 / PB0 长按 1s）
rep(s, 'dashboard.c',
    """#if (BOARD_SELECT == BOARD_VALIDATION)
    /* 行车中：双击刹车 → 熄火待机 */
    if (press != 0U) {
        if ((uint32_t)(now - s_last_press) < 400U) {
            s_last_press = now - 5000U;
            dash_power_off();
            return;
        }
        s_last_press = now;
    }
#else""",
    """#if (BOARD_SELECT == BOARD_VALIDATION)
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
            uint8_t braw = (HAL_GPIO_ReadPin(KM_BRK_PORT, KM_BRK_PIN) == GPIO_PIN_RESET) ? 1U : 0U;
            if (braw != 0U) {
                if (s_brake_hold_t == 0U) {
                    s_brake_hold_t = now;
                } else if ((s_brake_hold_fired == 0U) &&
                           ((uint32_t)(now - s_brake_hold_t) >= 1000U)) {
                    s_brake_hold_fired = 1U;
                    dash_toggle_skin();
                }
            } else {
                s_brake_hold_t = 0U;
                s_brake_hold_fired = 0U;
            }
        }
    }
#else""")
# e) 刹车 = PB0（编码器按下）
rep(s, 'dashboard.c',
    """#if (BOARD_SELECT == BOARD_VALIDATION)
    /* PC13 按住 = 刹车 */
    s_brake = (s_key_stable == 0U) ? 1U : 0U;
#else""",
    """#if (BOARD_SELECT == BOARD_VALIDATION)
    /* v2d DEV：PB0（编码器按下）按住 = 刹车；PC13 改为油门 */
    Encoder_Update();
    s_brake = (uint8_t)(Encoder_ButtonDown() ? 1U : 0U);
#else""")
# f) 刹车日志键名
rep(s, 'dashboard.c',
    'usb_printf("[KEY] PC13 %s\\r\\n", s_brake ? "DOWN brake" : "UP");',
    'usb_printf("[KEY] PB0 %s\\r\\n", s_brake ? "DOWN brake" : "UP");')
# g) 油门 = PC13 按住
rep(s, 'dashboard.c',
    '#if (BOARD_SELECT == BOARD_VALIDATION)\n        uint8_t down = Encoder_ButtonDown();',
    '#if (BOARD_SELECT == BOARD_VALIDATION)\n        /* v2d DEV：PC13 按住 = 油门（PB0 已改为刹车） */\n        uint8_t down = (s_key_stable == 0U) ? 1U : 0U;')
save(p, s)

# ======================= race_demo.c =======================
p = ROOT + r'\Src\race_demo.c'
s = load(p)
# 0) include board_config
rep(s, 'race_demo.c',
    '#include "race_demo.h"\n',
    '#include "race_demo.h"\n#include "board_config.h"\n')
# 1) 宏
rep(s, 'race_demo.c',
    "#define RACE_POS_MAX           4U         /* 3 台 AI + 玩家 */",
    "#define RACE_POS_MAX           4U         /* 3 台 AI + 玩家 */\n\n"
    "/* v2d：山丘层 / 相机横移 / 出界体感 / 转向自动回中 */\n"
    "#define RACE_HILL_TOP          30         /* 山丘层顶端（y=30..HORIZON） */\n"
    "#define RACE_HILL_OFF_Q        10        /* 山丘视差量化 px（越小越平滑但刷新更频） */\n"
    "#define RACE_CENTER_IDLE_MS    700U      /* 手动转向松手 700ms 后开始回中 */\n"
    "#define RACE_CENTER_DPS        90.0f     /* 回中速率 90°/s（控制手感层，不动物理） */")
# 2) 配色
rep(s, 'race_demo.c',
    'static const uint16_t C_CLOUD     = C(0xE8A98A);   /* v2c：云带（黄昏暖色） */',
    'static const uint16_t C_CLOUD     = C(0xE8A98A);   /* v2c：云带（黄昏暖色） */\n'
    'static const uint16_t C_HILL_FAR  = C(0x3A2E4A);   /* v2d：远景山丘（雾化暗紫） */\n'
    'static const uint16_t C_HILL_NEAR = C(0x4A3A52);   /* v2d：近景山丘（暗紫褐） */\n'
    'static const uint16_t C_DIRT      = C(0x6A5438);   /* v2d：出界土路/裸土 */')
# 3) 状态
rep(s, 'race_demo.c',
    'static uint8_t  s_cloud_dirty_now;    /* v2c：本帧云带是否需要整宽刷新 */',
    'static uint8_t  s_cloud_dirty_now;    /* v2c：本帧云带是否需要整宽刷新 */\n'
    '/* v2d：山丘视差层 / 转向回中 / 草地纹理 */\n'
    'static uint8_t  s_hill_h_f[512];\n'
    'static uint8_t  s_hill_h_n[512];\n'
    'static int      s_hill_off;\n'
    'static int      s_hill_prev_off;\n'
    'static uint8_t  s_hill_dirty_now;\n'
    'static uint32_t s_enc_idle_t;         /* 最近编码器格数变化时刻 */\n'
    'static int16_t  s_enc_idle_last;\n'
    'static uint16_t s_grass_dark_csw;\n'
    'static uint16_t s_dirt_csw;')
# 4) build_sky：山丘高度表
rep(s, 'race_demo.c',
    '    race_build_clouds();\n',
    '    race_build_clouds();\n\n'
    '    /* v2d：两层山丘高度（比远山高，位于远山之后/天空之前），视差偏移采样 */\n'
    '    {\n'
    '        int i;\n'
    '        for (i = 0; i < 512; i++) {\n'
    '            float xx = (float)i;\n'
    '            float hf = 17.0f + 9.0f * sinf(xx * 0.019f) + 6.0f * sinf(xx * 0.0073f + 1.1f) +\n'
    '                       3.0f * sinf(xx * 0.041f + 2.4f);\n'
    '            float hn = 10.0f + 6.0f * sinf(xx * 0.027f + 0.8f) + 4.0f * sinf(xx * 0.011f + 2.9f) +\n'
    '                       2.0f * sinf(xx * 0.063f + 0.3f);\n'
    '            s_hill_h_f[i] = (uint8_t)clampi((int)hf, 6, 34);\n'
    '            s_hill_h_n[i] = (uint8_t)clampi((int)hn, 4, 20);\n'
    '        }\n'
    '        s_grass_dark_csw = CSW16(mix565(P_GRASS_NEAR, RGB565(0x1A2414), 110));\n'
    '        s_dirt_csw = C(0x6A5438);\n'
    '    }\n')
# 5) gpio init：keymap 引脚
rep(s, 'race_demo.c',
    """    /* PB0 = 油门按钮（按下接地） */
    gpio.Pin = GPIO_PIN_0;
    HAL_GPIO_Init(GPIOB, &gpio);

    /* PC13 = 刹车按钮（按下接地） */
    gpio.Pin = GPIO_PIN_13;
    HAL_GPIO_Init(GPIOC, &gpio);""",
    """    /* v2d：按键映射来自 board_config.h（DEV: PC13 油门 / PB0 刹车 / PA8 模式；
     *      FORMAL: PB10 油门 / PB14 刹车 / PA8 模式） */
    gpio.Pin = KM_THR_PIN;
    HAL_GPIO_Init(KM_THR_PORT, &gpio);
    gpio.Pin = KM_BRK_PIN;
    HAL_GPIO_Init(KM_BRK_PORT, &gpio);
    gpio.Pin = KM_MODE_PIN;
    HAL_GPIO_Init(KM_MODE_PORT, &gpio);""")
# 6) poll inputs：keymap + 编码器空闲计时
rep(s, 'race_demo.c',
    """    s_thr_held = (uint8_t)((HAL_GPIO_ReadPin(GPIOB, GPIO_PIN_0) == GPIO_PIN_RESET) ? 1U : 0U);
    s_brk_held = (uint8_t)((HAL_GPIO_ReadPin(GPIOC, GPIO_PIN_13) == GPIO_PIN_RESET) ? 1U : 0U);""",
    """    /* v2d：油门/刹车按 keymap（DEV: PC13/PB0；FORMAL: PB10/PB14），全部上拉按下=低 */
    s_thr_held = (uint8_t)((HAL_GPIO_ReadPin(KM_THR_PORT, KM_THR_PIN) == GPIO_PIN_RESET) ? 1U : 0U);
    s_brk_held = (uint8_t)((HAL_GPIO_ReadPin(KM_BRK_PORT, KM_BRK_PIN) == GPIO_PIN_RESET) ? 1U : 0U);
    /* v2d：手动转向自动回中——记录编码器最近动作时刻 */
    if (s_enc_steps != s_enc_idle_last) {
        s_enc_idle_last = s_enc_steps;
        s_enc_idle_t = HAL_GetTick();
    }""")
# 7) prep_rows：相机横移
rep(s, 'race_demo.c',
    '        int   center = 160 + (int)off + (int)s_view_dx;',
    '        /* v2d：相机随 s_car_x 横移（近处位移大、远处小），用于出界视觉反馈 */\n'
    '        int   center = 160 + (int)off + (int)s_view_dx - (int)(s_car_x * hw);')
# 8) AI 车投影：同样减 car_x*hw
rep(s, 'race_demo.c',
    '            xc = 160.0f + off + s_cars[i].lane * hw + (float)s_view_dx;',
    '            xc = 160.0f + off + s_cars[i].lane * hw + (float)s_view_dx - s_car_x * hw;')
# 9) 对象投影中心：减 car_x*hw
rep(s, 'race_demo.c',
    '        center = 160 + (int)(s_curve * 90.0f * (1.0f - t) * (1.0f - t) + 0.5f) + (int)s_view_dx;',
    '        center = 160 + (int)(s_curve * 90.0f * (1.0f - t) * (1.0f - t) + 0.5f) +\n'
    '                 (int)s_view_dx - (int)(s_car_x * hw);')
# 10) auto takeover：任一输入立即手动
rep(s, 'race_demo.c',
    """    /* v2b：编码器 500ms 内 ≥2 格才接管；单格只做转向微调（auto 时被 P 控制覆盖） */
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
    }""",
    """    /* v2d：任一转向输入（编码器任意一格）立即接管（原 500ms≥2 格太钝） */
    if (s_enc_steps != s_enc_last_steps) {
        s_enc_last_steps = s_enc_steps;
        s_enc_ev_n = 1U;
        s_enc_ev_t = now;
        s_enc_move_t = now;
        s_input_t0 = now;
        input = 1U;
        why = "enc";
    }""")
# 11) 手动转向自动回中（race_update manual 分支）
rep(s, 'race_demo.c',
    """        thr = s_thr_held;
        brk = s_brk_held;
        tgt = (float)s_steer_target;""",
    """        thr = s_thr_held;
        brk = s_brk_held;
        /* v2d：转向目标自动回中（松手 >=700ms 后以 90°/s 回 0，并同步格数）。
         * 这是控制手感层：不改抓地/拉力/限速，只避免"车永远打方向"。 */
        if ((uint32_t)(HAL_GetTick() - s_enc_idle_t) >= RACE_CENTER_IDLE_MS) {
            int32_t step = (int32_t)(RACE_CENTER_DPS * dt + 0.5f);
            if (step < 1) step = 1;
            if (s_steer_target > 0) {
                s_steer_target -= step;
                if (s_steer_target < 0) s_steer_target = 0;
            } else if (s_steer_target < 0) {
                s_steer_target += step;
                if (s_steer_target > 0) s_steer_target = 0;
            }
            s_enc_steps = (int16_t)(s_steer_target / RACE_STEER_STEP_DEG);
            s_enc_last_steps = s_enc_steps;   /* 回中不算玩家输入，避免接管抖动 */
        }
        tgt = (float)s_steer_target;""")
# 12) 抖动：出界时持续轻微抖动
rep(s, 'race_demo.c',
    """    } else {
        s_view_dx = 0;
    }

    /* 行驶距离 -> 弯道曲率（确定性缓变） */""",
    """    } else if (s_off != 0U) {
        /* v2d：出界期间持续轻微抖动（2px），增强"在草地上"的体感 */
        s_view_dx = (int)(sinf((float)HAL_GetTick() * 0.055f) * 2.0f);
    } else {
        s_view_dx = 0;
    }

    /* 行驶距离 -> 弯道曲率（确定性缓变） */""")
# 13) 云偏移后加山丘视差偏移
rep(s, 'race_demo.c',
    '    s_cloud_off = (int)(s_car_x * 46.0f + s_curve * 58.0f + s_dist_m * 0.35f);',
    '    s_cloud_off = (int)(s_car_x * 46.0f + s_curve * 58.0f + s_dist_m * 0.35f);\n'
    '    /* v2d：山丘层视差（相机横移为主 + 弯道 + 缓慢滚动），量化刷新 */\n'
    '    s_hill_off = (int)(s_car_x * 34.0f + s_curve * 52.0f + s_dist_m * 0.18f);')
# 14) 天空：先画山丘层（在远山之前）
rep(s, 'race_demo.c',
    """        if (y >= HORIZON - (int)s_mtn_far[x])  c = C_MTN_FAR;
        if (y >= HORIZON - (int)s_mtn_near[x]) c = C_MTN_NEAR;""",
    """        /* v2d：两层山丘（远层偏移 1/2、近层全偏移），画在远山之前（远山覆盖其下缘） */
        if (y >= RACE_HILL_TOP) {
            if (y >= HORIZON - (int)s_hill_h_f[(x + (s_hill_off >> 1)) & 511]) c = C_HILL_FAR;
            if (y >= HORIZON - (int)s_hill_h_n[(x + s_hill_off) & 511])       c = C_HILL_NEAR;
        }
        if (y >= HORIZON - (int)s_mtn_far[x])  c = C_MTN_FAR;
        if (y >= HORIZON - (int)s_mtn_near[x]) c = C_MTN_NEAR;""")
# 15) 草地纹理/土路函数（插在 race_road_row_overlay 之后）
rep(s, 'race_demo.c',
    'static void race_apillar_road(int y0, int rows)',
    """/* v2d：出界体感——草地暗纹 + 近场裸土（只画路面外侧，不碰路面） */
static void race_grass_tex(int y0, int rows)
{
    int r;

    for (r = 0; r < rows; r++) {
        int y = y0 + r;
        int i, c, hw2, step, xo, x;
        uint16_t *dst;
        if ((y < HORIZON) || (y >= ROAD_BOTTOM)) continue;
        i = y - HORIZON;
        dst = &s_strip[r * RW];
        c = (int)s_row_center[i];
        hw2 = (int)s_row_halfw[i] + 6;
        step = (i > 30) ? 5 : 9;
        xo = (i * 7 + ((int)(s_car_x * 30.0f) & 15)) % step;
        for (x = xo; x < c - hw2; x += step) dst[x] = s_grass_dark_csw;
        x = c + hw2 + xo;
        for (; x < RW; x += step) dst[x] = s_grass_dark_csw;
        if ((s_off != 0U) && (i >= 26)) {
            int span = 6 + (i - 26);
            int sd;
            for (sd = -1; sd <= 1; sd += 2) {
                int x0 = c + sd * (int)(s_row_halfw[i] + 4 + (i % 3) * 2) -
                         ((sd < 0) ? span : 0);
                race_fill_span(dst, x0, x0 + span - 1, s_dirt_csw);
            }
        }
    }
}

static void race_apillar_road(int y0, int rows)""")
# 16) 尘土数量随出界加强
rep(s, 'race_demo.c',
    '    for (i = 0; i < 18; i++) {',
    '    int n = (s_off != 0U) ? 30 : 18;\n\n    for (i = 0; i < n; i++) {')
# 17) 渲染带：草地纹理 + 红边警示
rep(s, 'race_demo.c',
    """        /* 4) 路面横纹（在路面之上） */
        race_objs_draw_kind(y0, rows, 1U);""",
    """        /* 4) 路面横纹（在路面之上）+ v2d 草地纹理/土路 */
        race_objs_draw_kind(y0, rows, 1U);
        race_grass_tex(y0, rows);
        /* v2d：出界时屏幕左右红色边缘警示（2.5Hz 闪） */
        if ((s_off != 0U) && (((HAL_GetTick() / 400U) & 1U) == 0U)) {
            int rr;
            for (rr = 0; rr < rows; rr++) {
                int y = y0 + rr;
                uint16_t *d;
                if ((y < HORIZON) || (y >= ROAD_BOTTOM)) continue;
                d = &s_strip[rr * RW];
                d[0] = C_LED_RED; d[1] = C_LED_RED; d[2] = C_LED_RED;
                d[RW - 1] = C_LED_RED; d[RW - 2] = C_LED_RED; d[RW - 3] = C_LED_RED;
            }
        }""")
# 18) 大号 OFF TRACK（替换 3x5 小字）
rep(s, 'race_demo.c',
    '    hud_small_text(y0, rows, 141, 70, "OFF TRACK", C_LED_RED);',
    '    /* v2d：放大到 2 倍 5x7 + 暗影，放在路面上方空白区 */\n'
    '    hud_text5(y0, rows, 101, 75, 2, "OFF TRACK", C_CAR_SHAD);\n'
    '    hud_text5(y0, rows, 100, 74, 2, "OFF TRACK", C_LED_RED);')
# 19) stream_sky：山丘脏带刷新
rep(s, 'race_demo.c',
    """        s_cloud_dirty_now = cloud_dirty;
    }""",
    """        s_cloud_dirty_now = cloud_dirty;
    }
    /* v2d：山丘视差——偏移量化变化时把山丘所在天空带（band 1..5）标脏整宽刷新 */
    {
        int hill_dirty = 0;
        if (((s_hill_off - s_hill_prev_off) >= RACE_HILL_OFF_Q) ||
            ((s_hill_prev_off - s_hill_off) >= RACE_HILL_OFF_Q)) {
            int k;
            hill_dirty = 1;
            s_hill_prev_off = s_hill_off;
            for (k = 1; k < RACE_SKY_BANDS; k++) mask[k] = 1U;
        }
        s_hill_dirty_now = (uint8_t)hill_dirty;
    }""")
rep(s, 'race_demo.c',
    """        if ((s_cloud_dirty_now != 0U) && (bi <= 2)) {
            c0 = 0;
            c1 = RW - 1;                     /* v2c：云带整宽刷新 */
        }""",
    """        if ((s_cloud_dirty_now != 0U) && (bi <= 2)) {
            c0 = 0;
            c1 = RW - 1;                     /* v2c：云带整宽刷新 */
        }
        if ((s_hill_dirty_now != 0U) && (bi >= 1)) {
            c0 = 0;
            c1 = RW - 1;                     /* v2d：山丘带整宽刷新 */
        }""")
# 20) 初始化/日志：keymap 与新增复位
rep(s, 'race_demo.c',
    """    usb_printf("[RACE] demo init spi=%s presc=%d frame_ms=%d auto=%u\\r\\n",""",
    """    s_hill_off = 0;
    s_hill_prev_off = 0;
    s_enc_idle_t = HAL_GetTick();
    s_enc_idle_last = s_enc_steps;

    usb_printf("[RACE] demo init spi=%s presc=%d frame_ms=%d auto=%u keymap=%s\\r\\n",""")
rep(s, 'race_demo.c',
    """               (unsigned)s_auto);
}""",
    """               (unsigned)s_auto, BOARD_KEYMAP_NAME);
    usb_printf("[RACE] keymap=%s thr=%s brk=%s steer=ENCA/B mode=PA8\\r\\n",
               BOARD_KEYMAP_NAME,
               (BOARD_KEYMAP == BOARD_KEYMAP_DEV) ? "PC13" : "PB10",
               (BOARD_KEYMAP == BOARD_KEYMAP_DEV) ? "PB0" : "PB14");
}""")

save(p, s)
print('v2d patch applied, steps=%d' % steps)
