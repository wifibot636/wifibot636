# -*- coding: utf-8 -*-
"""v2d 补丁（补跑）：board_config.h / main.c / dashboard.c 的 DEV 映射与 keymap。"""
import io

ROOT = r'E:\6_harness\car-edc\f4_vcp_dash'
steps = 0


def load(p):
    return io.open(p, encoding='utf-8', newline='').read()


def save(p, s):
    io.open(p, 'w', encoding='utf-8', newline='').write(s)


def rep(s, path, old, new):
    global steps
    assert s.count(old) == 1, '[%s] count=%d for %r' % (path, s.count(old), old[:80])
    steps += 1
    return s.replace(old, new)


# board_config.h
p = ROOT + r'\Inc\board_config.h'
s = load(p)
assert 'BOARD_KEYMAP' not in s
s = rep(s, 'board_config.h', '#endif /* __BOARD_CONFIG_H */', """/* ------------------------------------------------------------------ */
/* 9. 按键映射（v2d，DEV/FORMAL 两套 build 用宏区分，不再硬编码）        */
/*    DEV   （开发板 build）：油门=PC13（按住）、刹车=PB0（编码器按下）、 */
/*        转向=PA6/PA7，模式/VC-RS=PA8（未接时用长按刹车>=1s 切模式）；  */
/*        取消 PC13 双击待机，上电即工作。                              */
/*    FORMAL（V3 正式版 build）：油门=PB10、刹车=PB14、转向=PA6/PA7、    */
/*        点火=PC13、模式=PA8、PB0=预留 aux。                           */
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

# main.c
p = ROOT + r'\Src\main.c'
s = load(p)
s = rep(s, 'main.c',
        'usb_printf("[SYS] board=%s build=v3.1\\r\\n", BOARD_NAME);',
        'usb_printf("[SYS] board=%s keymap=%s build=v3.2\\r\\n", BOARD_NAME, BOARD_KEYMAP_NAME);')
s = rep(s, 'main.c',
        'usb_printf("[SYS] race demo v0 (RACE_DEMO) spi presc=%d\\r\\n", (int)RACE_SPI_PRESC);',
        'usb_printf("[SYS] race demo v2d (RACE_DEMO) spi presc=%d keymap=%s\\r\\n",\n'
        '                       (int)RACE_SPI_PRESC, BOARD_KEYMAP_NAME);')
save(p, s)

# dashboard.c
p = ROOT + r'\Src\dashboard.c'
s = load(p)
assert 's_mode_prev' not in s
s = rep(s, 'dashboard.c',
        'static uint8_t  s_brake_prev;',
        'static uint8_t  s_brake_prev;\n'
        '#if (BOARD_SELECT == BOARD_VALIDATION)\n'
        '/* v2d DEV 映射：PA8 模式键（15ms 消抖）/ 长按刹车(PB0) 1s 备用切皮肤 */\n'
        'static uint8_t  s_mode_prev, s_mode_stable;\n'
        'static uint32_t s_mode_t;\n'
        'static uint8_t  s_brake_hold_fired;\n'
        'static uint32_t s_brake_hold_t;\n'
        '#endif')
s = rep(s, 'dashboard.c',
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
s = rep(s, 'dashboard.c',
        '    Rs_Init(s_lcd);\n    draw_standby();\n    s_last_tick = HAL_GetTick();',
        '    Rs_Init(s_lcd);\n'
        '#if (BOARD_SELECT == BOARD_VALIDATION)\n'
        '    /* v2d DEV：PC13 改为油门、PB0 改为刹车 → 取消双击待机，上电直接点火进入行车 */\n'
        '    dash_power_on();\n'
        '#else\n'
        '    draw_standby();\n'
        '#endif\n'
        '    s_last_tick = HAL_GetTick();')
s = rep(s, 'dashboard.c',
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
s = rep(s, 'dashboard.c',
        """#if (BOARD_SELECT == BOARD_VALIDATION)
    /* PC13 按住 = 刹车 */
    s_brake = (s_key_stable == 0U) ? 1U : 0U;
#else""",
        """#if (BOARD_SELECT == BOARD_VALIDATION)
    /* v2d DEV：PB0（编码器按下）按住 = 刹车；PC13 改为油门 */
    Encoder_Update();
    s_brake = (uint8_t)(Encoder_ButtonDown() ? 1U : 0U);
#else""")
s = rep(s, 'dashboard.c',
        'usb_printf("[KEY] PC13 %s\\r\\n", s_brake ? "DOWN brake" : "UP");',
        'usb_printf("[KEY] PB0 %s\\r\\n", s_brake ? "DOWN brake" : "UP");')
s = rep(s, 'dashboard.c',
        '#if (BOARD_SELECT == BOARD_VALIDATION)\n        uint8_t down = Encoder_ButtonDown();',
        '#if (BOARD_SELECT == BOARD_VALIDATION)\n        /* v2d DEV：PC13 按住 = 油门（PB0 已改为刹车） */\n        uint8_t down = (s_key_stable == 0U) ? 1U : 0U;')
save(p, s)
print('v2d board_config/main/dashboard patch applied, steps=%d' % steps)
