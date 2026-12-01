# -*- coding: utf-8 -*-
"""v2d 补丁（续）：仅 race_demo.c（board_config.h/main.c/dashboard.c 已由 _patch_v2d_race.py 写入）。"""
import io

p = r'E:\6_harness\car-edc\f4_vcp_dash\Src\race_demo.c'
s = io.open(p, encoding='utf-8', newline='').read()
steps = 0


def rep(old, new):
    global steps
    assert s.count(old) == 1, 'count=%d for %r' % (s.count(old), old[:80])
    steps += 1
    return s.replace(old, new)


s = rep('#include "race_demo.h"\n', '#include "race_demo.h"\n#include "board_config.h"\n')

s = rep('#define RACE_POS_MAX           4U         /* 3 台 AI + 玩家 */',
        '#define RACE_POS_MAX           4U         /* 3 台 AI + 玩家 */\n\n'
        '/* v2d：山丘层 / 相机横移 / 出界体感 / 转向自动回中 */\n'
        '#define RACE_HILL_TOP          30         /* 山丘层顶端（y=30..HORIZON） */\n'
        '#define RACE_HILL_OFF_Q        10         /* 山丘视差量化 px */\n'
        '#define RACE_CENTER_IDLE_MS    700U       /* 手动转向松手 700ms 后开始回中 */\n'
        '#define RACE_CENTER_DPS        90.0f      /* 回中速率 90°/s（控制手感层） */')

s = rep('static const uint16_t C_CLOUD     = C(0xE8A98A);   /* v2c：云带（黄昏暖色） */',
        'static const uint16_t C_CLOUD     = C(0xE8A98A);   /* v2c：云带（黄昏暖色） */\n'
        'static const uint16_t C_HILL_FAR  = C(0x3A2E4A);   /* v2d：远景山丘（雾化暗紫） */\n'
        'static const uint16_t C_HILL_NEAR = C(0x4A3A52);   /* v2d：近景山丘（暗紫褐） */\n'
        'static const uint16_t C_DIRT      = C(0x6A5438);   /* v2d：出界土路/裸土 */')

s = rep('static uint8_t  s_cloud_dirty_now;    /* v2c：本帧云带是否需要整宽刷新 */',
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

s = rep('    race_build_clouds();\n',
        '    race_build_clouds();\n\n'
        '    /* v2d：两层山丘高度（位于远山之后/天空之前），视差偏移采样 */\n'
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

s = rep('    gpio.Pin = GPIO_PIN_0;\n    HAL_GPIO_Init(GPIOB, &gpio);',
        '    /* v2d：按键映射来自 board_config.h（DEV: PC13 油门 / PB0 刹车；\n'
        '     *      FORMAL: PB10 油门 / PB14 刹车）。PA8 模式键两边都初始化。 */\n'
        '    gpio.Pin = KM_THR_PIN;\n    HAL_GPIO_Init(KM_THR_PORT, &gpio);\n'
        '    gpio.Pin = KM_BRK_PIN;\n    HAL_GPIO_Init(KM_BRK_PORT, &gpio);\n'
        '    gpio.Pin = KM_MODE_PIN;\n    HAL_GPIO_Init(KM_MODE_PORT, &gpio);')

s = rep('    s_thr_held = (uint8_t)((HAL_GPIO_ReadPin(GPIOB, GPIO_PIN_0) == GPIO_PIN_RESET) ? 1U : 0U);\n'
        '    s_brk_held = (uint8_t)((HAL_GPIO_ReadPin(GPIOC, GPIO_PIN_13) == GPIO_PIN_RESET) ? 1U : 0U);',
        '    /* v2d：油门/刹车按 keymap（DEV: PC13/PB0；FORMAL: PB10/PB14），全部上拉按下=低 */\n'
        '    s_thr_held = (uint8_t)((HAL_GPIO_ReadPin(KM_THR_PORT, KM_THR_PIN) == GPIO_PIN_RESET) ? 1U : 0U);\n'
        '    s_brk_held = (uint8_t)((HAL_GPIO_ReadPin(KM_BRK_PORT, KM_BRK_PIN) == GPIO_PIN_RESET) ? 1U : 0U);\n'
        '    /* v2d：手动转向自动回中——记录编码器最近动作时刻 */\n'
        '    if (s_enc_steps != s_enc_idle_last) {\n'
        '        s_enc_idle_last = s_enc_steps;\n'
        '        s_enc_idle_t = HAL_GetTick();\n'
        '    }')

s = rep('    int   center = 160 + (int)off + (int)s_view_dx;',
        '    /* v2d：相机随 s_car_x 横移（近处位移大、远处小），增强出界体感 */\n'
        '    int   center = 160 + (int)off + (int)s_view_dx - (int)(s_car_x * hw);')

s = rep('            xc = 160.0f + off + s_cars[i].lane * hw + (float)s_view_dx;',
        '            xc = 160.0f + off + s_cars[i].lane * hw + (float)s_view_dx - s_car_x * hw;')

s = rep('    center = 160 + (int)(s_curve * 90.0f * (1.0f - t) * (1.0f - t) + 0.5f) + (int)s_view_dx;',
        '    center = 160 + (int)(s_curve * 90.0f * (1.0f - t) * (1.0f - t) + 0.5f) +\n'
        '             (int)s_view_dx - (int)(s_car_x * hw);')

s = rep('    /* v2b：编码器 500ms 内 ≥2 格才接管；单格只做转向微调（auto 时被 P 控制覆盖） */\n'
        '    if (s_enc_steps != s_enc_last_steps) {\n'
        '        s_enc_last_steps = s_enc_steps;\n'
        '        if ((uint32_t)(now - s_enc_ev_t) <= RACE_AUTO_ENC_WIN_MS) {\n'
        '            if (s_enc_ev_n < 255U) s_enc_ev_n++;\n'
        '        } else {\n'
        '            s_enc_ev_n = 1U;\n'
        '        }\n'
        '        s_enc_ev_t = now;\n'
        '        s_enc_move_t = now;\n'
        '        s_input_t0 = now;\n'
        '    }\n'
        '    if ((s_enc_ev_n >= RACE_AUTO_ENC_MIN) &&\n'
        '        ((uint32_t)(now - s_enc_ev_t) <= RACE_AUTO_ENC_WIN_MS)) {\n'
        '        input = 1U;\n'
        '        why = "enc2";\n'
        '    }',
        '    /* v2d：任一转向输入（编码器任意一格）立即接管（原 500ms≥2 格太钝） */\n'
        '    if (s_enc_steps != s_enc_last_steps) {\n'
        '        s_enc_last_steps = s_enc_steps;\n'
        '        s_enc_ev_n = 1U;\n'
        '        s_enc_ev_t = now;\n'
        '        s_enc_move_t = now;\n'
        '        s_input_t0 = now;\n'
        '        input = 1U;\n'
        '        why = "enc";\n'
        '    }')

s = rep('        thr = s_thr_held;\n        brk = s_brk_held;\n        tgt = (float)s_steer_target;',
        '        thr = s_thr_held;\n        brk = s_brk_held;\n'
        '        /* v2d：转向目标自动回中（松手 >=700ms 后 90°/s 回 0，并同步格数）。\n'
        '         * 控制手感层：不改抓地/拉力/限速，只避免"车永远打方向"。 */\n'
        '        if ((uint32_t)(HAL_GetTick() - s_enc_idle_t) >= RACE_CENTER_IDLE_MS) {\n'
        '            int32_t step = (int32_t)(RACE_CENTER_DPS * dt + 0.5f);\n'
        '            if (step < 1) step = 1;\n'
        '            if (s_steer_target > 0) {\n'
        '                s_steer_target -= step;\n'
        '                if (s_steer_target < 0) s_steer_target = 0;\n'
        '            } else if (s_steer_target < 0) {\n'
        '                s_steer_target += step;\n'
        '                if (s_steer_target > 0) s_steer_target = 0;\n'
        '            }\n'
        '            s_enc_steps = (int16_t)(s_steer_target / RACE_STEER_STEP_DEG);\n'
        '            s_enc_last_steps = s_enc_steps;   /* 回中不算玩家输入 */\n'
        '        }\n'
        '        tgt = (float)s_steer_target;')

s = rep('    } else {\n        s_view_dx = 0;\n    }\n\n    /* 行驶距离 -> 弯道曲率（确定性缓变） */',
        '    } else if (s_off != 0U) {\n'
        '        /* v2d：出界期间持续轻微抖动（2px），增强"在草地上"的体感 */\n'
        '        s_view_dx = (int)(sinf((float)HAL_GetTick() * 0.055f) * 2.0f);\n'
        '    } else {\n        s_view_dx = 0;\n    }\n\n    /* 行驶距离 -> 弯道曲率（确定性缓变） */')

s = rep('    s_cloud_off = (int)(s_car_x * 46.0f + s_curve * 58.0f + s_dist_m * 0.35f);',
        '    s_cloud_off = (int)(s_car_x * 46.0f + s_curve * 58.0f + s_dist_m * 0.35f);\n'
        '    /* v2d：山丘层视差（相机横移为主 + 弯道 + 缓慢滚动） */\n'
        '    s_hill_off = (int)(s_car_x * 34.0f + s_curve * 52.0f + s_dist_m * 0.18f);')

s = rep('        if (y >= HORIZON - (int)s_mtn_far[x])  c = C_MTN_FAR;',
        '        /* v2d：两层山丘（远层偏移 1/2、近层全偏移），画在远山之前（远山覆盖其下缘） */\n'
        '        if (y >= RACE_HILL_TOP) {\n'
        '            if (y >= HORIZON - (int)s_hill_h_f[(x + (s_hill_off >> 1)) & 511]) c = C_HILL_FAR;\n'
        '            if (y >= HORIZON - (int)s_hill_h_n[(x + s_hill_off) & 511])       c = C_HILL_NEAR;\n'
        '        }\n'
        '        if (y >= HORIZON - (int)s_mtn_far[x])  c = C_MTN_FAR;')

s = rep('static void race_apillar_road(int y0, int rows)',
        '/* v2d：出界体感——草地暗纹 + 近场裸土（只画路面外侧，不碰路面） */\n'
        'static void race_grass_tex(int y0, int rows)\n'
        '{\n'
        '    int r;\n\n'
        '    for (r = 0; r < rows; r++) {\n'
        '        int y = y0 + r;\n'
        '        int i, c, hw2, step, xo, x;\n'
        '        uint16_t *dst;\n'
        '        if ((y < HORIZON) || (y >= ROAD_BOTTOM)) continue;\n'
        '        i = y - HORIZON;\n'
        '        dst = &s_strip[r * RW];\n'
        '        c = (int)s_row_center[i];\n'
        '        hw2 = (int)s_row_halfw[i] + 6;\n'
        '        step = (i > 30) ? 5 : 9;\n'
        '        xo = (i * 7 + ((int)(s_car_x * 30.0f) & 15)) % step;\n'
        '        for (x = xo; x < c - hw2; x += step) dst[x] = s_grass_dark_csw;\n'
        '        x = c + hw2 + xo;\n'
        '        for (; x < RW; x += step) dst[x] = s_grass_dark_csw;\n'
        '        if ((s_off != 0U) && (i >= 26)) {\n'
        '            int span = 6 + (i - 26);\n'
        '            int sd;\n'
        '            for (sd = -1; sd <= 1; sd += 2) {\n'
        '                int x0 = c + sd * (int)(s_row_halfw[i] + 4 + (i % 3) * 2) -\n'
        '                         ((sd < 0) ? span : 0);\n'
        '                race_fill_span(dst, x0, x0 + span - 1, s_dirt_csw);\n'
        '            }\n'
        '        }\n'
        '    }\n'
        '}\n\n'
        'static void race_apillar_road(int y0, int rows)')

s = rep('    for (i = 0; i < 18; i++) {',
        '    int n = (s_off != 0U) ? 30 : 18;\n\n    for (i = 0; i < n; i++) {')

s = rep('        /* 4) 路面横纹（在路面之上） */\n        race_objs_draw_kind(y0, rows, 1U);',
        '        /* 4) 路面横纹（在路面之上）+ v2d 草地纹理/土路 */\n'
        '        race_objs_draw_kind(y0, rows, 1U);\n'
        '        race_grass_tex(y0, rows);\n'
        '        /* v2d：出界时屏幕左右红色边缘警示（2.5Hz 闪） */\n'
        '        if ((s_off != 0U) && (((HAL_GetTick() / 400U) & 1U) == 0U)) {\n'
        '            int rr;\n'
        '            for (rr = 0; rr < rows; rr++) {\n'
        '                int y = y0 + rr;\n'
        '                uint16_t *d;\n'
        '                if ((y < HORIZON) || (y >= ROAD_BOTTOM)) continue;\n'
        '                d = &s_strip[rr * RW];\n'
        '                d[0] = C_LED_RED; d[1] = C_LED_RED; d[2] = C_LED_RED;\n'
        '                d[RW - 1] = C_LED_RED; d[RW - 2] = C_LED_RED; d[RW - 3] = C_LED_RED;\n'
        '            }\n'
        '        }')

s = rep('    hud_small_text(y0, rows, 141, 70, "OFF TRACK", C_LED_RED);',
        '    /* v2d：放大到 2 倍 5x7 + 暗影，放在路面上方空白区 */\n'
        '    hud_text5(y0, rows, 101, 75, 2, "OFF TRACK", C_CAR_SHAD);\n'
        '    hud_text5(y0, rows, 100, 74, 2, "OFF TRACK", C_LED_RED);')

s = rep('        s_cloud_dirty_now = cloud_dirty;\n    }',
        '        s_cloud_dirty_now = cloud_dirty;\n    }\n'
        '    /* v2d：山丘视差——偏移量化变化时把山丘所在天空带（band 1..5）标脏整宽刷新 */\n'
        '    {\n'
        '        int hill_dirty = 0;\n'
        '        if (((s_hill_off - s_hill_prev_off) >= RACE_HILL_OFF_Q) ||\n'
        '            ((s_hill_prev_off - s_hill_off) >= RACE_HILL_OFF_Q)) {\n'
        '            int k;\n'
        '            hill_dirty = 1;\n'
        '            s_hill_prev_off = s_hill_off;\n'
        '            for (k = 1; k < RACE_SKY_BANDS; k++) mask[k] = 1U;\n'
        '        }\n'
        '        s_hill_dirty_now = (uint8_t)hill_dirty;\n'
        '    }')

s = rep('        if ((s_cloud_dirty_now != 0U) && (bi <= 2)) {\n            c0 = 0;\n            c1 = RW - 1;                     /* v2c：云带整宽刷新 */\n        }',
        '        if ((s_cloud_dirty_now != 0U) && (bi <= 2)) {\n            c0 = 0;\n            c1 = RW - 1;                     /* v2c：云带整宽刷新 */\n        }\n'
        '        if ((s_hill_dirty_now != 0U) && (bi >= 1)) {\n            c0 = 0;\n            c1 = RW - 1;                     /* v2d：山丘带整宽刷新 */\n        }')

s = rep('    race_prep_rows();\n    race_cars_update(0.0f);',
        '    s_hill_off = 0;\n'
        '    s_hill_prev_off = 0;\n'
        '    s_enc_idle_t = HAL_GetTick();\n'
        '    s_enc_idle_last = s_enc_steps;\n\n'
        '    race_prep_rows();\n    race_cars_update(0.0f);')

s = rep('    usb_printf("[RACE] demo init spi=%s presc=%d frame_ms=%d auto=%u\\r\\n",\n'
        '               s_spi_label, (int)RACE_SPI_PRESC, (int)RACE_FRAME_MS, (unsigned)s_auto);',
        '    usb_printf("[RACE] demo init spi=%s presc=%d frame_ms=%d auto=%u keymap=%s\\r\\n",\n'
        '               s_spi_label, (int)RACE_SPI_PRESC, (int)RACE_FRAME_MS, (unsigned)s_auto,\n'
        '               BOARD_KEYMAP_NAME);\n'
        '    usb_printf("[RACE] keymap=%s thr=%s brk=%s steer=ENCA/B mode=PA8\\r\\n",\n'
        '               BOARD_KEYMAP_NAME,\n'
        '               (BOARD_KEYMAP == BOARD_KEYMAP_DEV) ? "PC13" : "PB10",\n'
        '               (BOARD_KEYMAP == BOARD_KEYMAP_DEV) ? "PB0" : "PB14");')

io.open(p, 'w', encoding='utf-8', newline='').write(s)
print('v2d race_demo patch applied, steps=%d, bytes=%d' % (steps, len(s.encode('utf-8'))))
