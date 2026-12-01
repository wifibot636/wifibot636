# -*- coding: utf-8 -*-
# v2e4：绝对里程名次 / 圈速一致性 / 滑入式超车横幅
import io, sys

P = r'E:\6_harness\car-edc\f4_vcp_dash\Src\race_demo.c'
s = io.open(P, encoding='utf-8').read()


def rep(old, new, tag):
    global s
    if new in s:
        print('skip', tag)
        return
    if s.count(old) != 1:
        print('FAIL', tag, 'count=', s.count(old))
        sys.exit(1)
    s = s.replace(old, new)
    print('ok', tag)


# 1) 速度系数 / 抬头参数（0.92~1.00×玩家，正常 3 圈不被套圈）
rep('#define RACE_AI_F_CAREFUL      0.72f\n#define RACE_AI_F_AGGRESSIVE   0.87f\n#define RACE_AI_F_RUBBER       0.80f\n#define RACE_AI_SPD_MIN_MS     18.0f\n#define RACE_AI_SPD_MAX_MS     36.0f\n#define RACE_AI_AHEAD_F        0.95f      /* 玩家在 AI 前方（AI 落后）时 weak rubber-band */',
    '#define RACE_AI_F_CAREFUL      0.92f\n#define RACE_AI_F_AGGRESSIVE   0.99f\n#define RACE_AI_F_RUBBER       0.96f\n#define RACE_AI_SPD_MIN_MS     18.0f\n#define RACE_AI_SPD_MAX_MS     42.0f\n#define RACE_AI_AHEAD_F        1.00f      /* 落后时贴住玩家速度（弱橡皮筋），>120m 再提速追 */',
    'speed factors')

# 2) v2e4 名次/追赶/套圈宏
rep('/* v2c：名次/超车横幅 */\n#define RACE_BANNER_MS         1500U',
    '/* v2e4：绝对里程名次 / 落后追赶 / 套圈判定 */\n'
    '#define RACE_AI_CATCHUP_DIST   120.0f    /* 落后玩家 >120m 提速追赶 */\n'
    '#define RACE_AI_CATCHUP_SPD_D  3.0f      /* 追赶目标 = 玩家速度 + 3 */\n'
    '#define RACE_AI_CATCHUP_MAX    42.0f     /* 追赶速度上限 */\n'
    '#define RACE_AI_LAP_GAP        1500.0f   /* 落后 >1500m 视为被套圈 */\n'
    '#define RACE_AI_LAP_SPAWN      300.0f    /* 被套圈后回到玩家前方 300m */\n'
    '/* v2e4：名次横幅滑入/停留/滑出（共 1250ms） */\n'
    '#define RACE_BANNER_IN_MS      150U\n'
    '#define RACE_BANNER_HOLD_MS    900U\n'
    '#define RACE_BANNER_OUT_MS     200U\n'
    '#define RACE_BANNER_MS         (RACE_BANNER_IN_MS + RACE_BANNER_HOLD_MS + RACE_BANNER_OUT_MS)',
    'v2e4 macros')

# 3) 音效事件号
rep('#define RACE_AE_FINISH         3U',
    '#define RACE_AE_FINISH         3U\n#define RACE_AE_OVERTAKE       4U',
    'audio event')

# 4) AI 结构：被套圈标记（在 } ai_car_t; 前插入，避免空格锚点）
if 'uint8_t  lapped;' not in s and 'uint8_t lapped;' not in s:
    if s.count('} ai_car_t;') != 1:
        print('FAIL ai struct')
        sys.exit(1)
    s = s.replace('} ai_car_t;',
                  '    uint8_t  laps;                 /* v2e4：被玩家套圈次数 */\n'
                  '    uint8_t  lapped;               /* v2e4：1=已被套圈（不参与名次/超车） */\n'
                  '} ai_car_t;')
    print('ok ai struct')
else:
    print('skip ai struct')

# 5) 新状态量
rep('static uint8_t  s_car_ahead[3];     /* 上一帧 AI 是否在玩家前方（算超车） */\nstatic uint32_t s_pass_n;           /* 超车次数 */',
    'static uint8_t  s_car_ahead[3];     /* 上一帧 AI 是否在玩家前方（算超车） */\n'
    'static uint8_t  s_car_lapped[3];    /* v2e4：AI 是否已被套圈 */\n'
    'static uint32_t s_pass_n;           /* 超车次数 */\n'
    'static uint32_t s_pass_by_n;        /* v2e4：被超次数 */',
    'state pass')

# 6) 追赶逻辑：在让道块之后、跟车之前插入
rep('        /* 跟车：同车道前车 9m 内不超车 */',
    '        /* v2e4：落后 >120m 提速追赶（目标=玩家+3，上限 42），直到落后 <25m */\n'
    '        if ((s_cars[i].lapped == 0U) && (s_cars[i].dist < -RACE_AI_CATCHUP_DIST)) {\n'
    '            v_tgt = pv + RACE_AI_CATCHUP_SPD_D;\n'
    '            if (v_tgt > RACE_AI_CATCHUP_MAX) v_tgt = RACE_AI_CATCHUP_MAX;\n'
    '            if (v_tgt < 8.0f) v_tgt = 8.0f;\n'
    '        }\n'
    '        /* 跟车：同车道前车 9m 内不超车 */',
    'catchup')

# 7) 回收规则：不再瞬移前方；只有落后 >1500m（套圈）才放到玩家前方 300m 并标记 LAP
rep('        if (s_cars[i].dist < RACE_AI_RECYCLE_M) {\n'
    '            s_car_respawn++;\n'
    '            race_cars_place((uint8_t)i);\n'
    '        }',
    '        /* v2e4：不再瞬移到玩家前方。落后 >1500m（被套圈）才重新放到前方 300m，\n'
    '         * 标记 LAP 后该车不参与名次/超车计数；正常 3 圈内 AI 0.92~1.00×玩家速度不会被套圈。 */\n'
    '        if ((s_cars[i].lapped == 0U) && (s_cars[i].dist < -RACE_AI_LAP_GAP)) {\n'
    '            s_car_respawn++;\n'
    '            race_cars_place((uint8_t)i);\n'
    '            s_cars[i].laps++;\n'
    '            s_cars[i].lapped = 1U;\n'
    '            s_car_lapped[i] = 1U;\n'
    '            s_cars[i].world = s_race_dist + RACE_AI_LAP_SPAWN;\n'
    '            s_cars[i].dist = s_cars[i].world - s_dist_m;\n'
    '            s_car_boost_ms[i] = 0U;\n'
    '            usb_printf("[RACE] lap car=%u laps=%u rel=%d\\r\\n",\n'
    '                       (unsigned)i, (unsigned)s_cars[i].laps,\n'
    '                       (int)(s_cars[i].dist * 10.0f));\n'
    '        }',
    'recycle')

# 8) 名次/超车：绝对里程排名 + 双向计数 + 横幅 + 音效
rep('    /* 名次/超车：AI 相对距离由正变负 = 完成一次超车 */\n'
    '    s_pos = 1U;\n'
    '    for (i = 0; i < 3; i++) {\n'
    '        uint8_t ahead = (s_cars[i].dist > 0.0f) ? 1U : 0U;\n'
    '        if ((ahead != 0U) && (s_car_ahead[i] == 0U)) {\n'
    '            /* 车又跑到前面：只更新标志，不算超车 */\n'
    '        }\n'
    '        if ((ahead == 0U) && (s_car_ahead[i] != 0U)) {\n'
    '            s_pass_n++;\n'
    '        }\n'
    '        s_car_ahead[i] = ahead;\n'
    '        if (ahead != 0U) s_pos++;\n'
    '    }\n'
    '    if (s_pos > RACE_POS_MAX) s_pos = RACE_POS_MAX;\n'
    '    /* v2c：名次变化 -> 右上角 1.5s 横幅（超车/被超） */\n'
    '    if ((s_pos_prev != 0U) && (s_pos != s_pos_prev)) {\n'
    '        s_banner_kind = (s_pos < s_pos_prev) ? 1U : 2U;\n'
    '        s_banner_t0 = now;\n'
    '    }\n'
    '    s_pos_prev = s_pos;',
    '    /* v2e4：绝对里程排名（AI world 单调递增；被套圈车不参与名次/超车计数） */\n'
    '    s_pos = 1U;\n'
    '    for (i = 0; i < 3; i++) {\n'
    '        uint8_t ahead = 0U;\n'
    '        if ((s_car_lapped[i] == 0U) && (s_cars[i].world > s_race_dist)) ahead = 1U;\n'
    '        if ((ahead == 0U) && (s_car_ahead[i] != 0U)) {\n'
    '            s_pass_n++;\n'
    '            usb_printf("[RACE] pass car=%u n=%lu pos=%u\\r\\n",\n'
    '                       (unsigned)i, (unsigned long)s_pass_n, (unsigned)s_pos);\n'
    '        } else if ((ahead != 0U) && (s_car_ahead[i] == 0U)) {\n'
    '            s_pass_by_n++;\n'
    '            usb_printf("[RACE] passed car=%u by=%lu\\r\\n",\n'
    '                       (unsigned)i, (unsigned long)s_pass_by_n);\n'
    '        }\n'
    '        s_car_ahead[i] = ahead;\n'
    '        if (ahead != 0U) s_pos++;\n'
    '    }\n'
    '    if (s_pos > RACE_POS_MAX) s_pos = RACE_POS_MAX;\n'
    '    /* v2e4：名次变化 -> 滑入式横幅（超车绿 / 被超红）+ 音效钩子 */\n'
    '    if ((s_pos_prev != 0U) && (s_pos != s_pos_prev)) {\n'
    '        s_banner_kind = (s_pos < s_pos_prev) ? 1U : 2U;\n'
    '        s_banner_t0 = now;\n'
    '        race_audio_hook_event(RACE_AE_OVERTAKE);\n'
    '    }\n'
    '    s_pos_prev = s_pos;',
    'ranking')

# 9) 箭头绘制 helper：插在 hud_panel 之前
rep('/* v2c：文字底框（深色实心底带，替代半透明） */\nstatic void hud_panel(int y0, int rows, int x, int y, int w, int h)',
    '/* v2e4：名次横幅三角箭头（up=1 上三角 / 0 下三角，4 行高） */\n'
    'static void hud_arrow(int y0, int rows, int cx, int ytop, uint8_t up, uint16_t col)\n'
    '{\n'
    '    int r;\n'
    '    for (r = 0; r < 4; r++) {\n'
    '        int w = (up != 0U) ? (1 + 2 * r) : (7 - 2 * r);\n'
    '        hud_span(y0, rows, cx - (w - 1) / 2, ytop + r, w, col);\n'
    '    }\n'
    '}\n'
    '\n'
    '/* v2c：文字底框（深色实心底带，替代半透明） */\nstatic void hud_panel(int y0, int rows, int x, int y, int w, int h)',
    'hud_arrow')

# 10) POS 数字在横幅期间闪烁
rep('    hud_text5(y0, rows, 250 + 4 * 6, 66, 1, buf, C_TACH_WHITE);',
    '    {\n'
    '        uint16_t pc = C_TACH_WHITE;\n'
    '        if (s_banner_kind != 0U) {\n'
    '            uint32_t be = (uint32_t)(HAL_GetTick() - s_banner_t0);\n'
    '            if (((be / 120U) & 1U) == 0U) pc = C_LED_AMBER;\n'
    '        }\n'
    '        hud_text5(y0, rows, 250 + 4 * 6, 66, 1, buf, pc);\n'
    '    }',
    'pos flash')

# 11) 横幅绘制：滑入/停留/滑出
rep('        if (s_banner_kind != 0U) {\n'
    '            char bb[8];\n'
    '            bb[0] = \'P\';\n'
    '            bb[1] = (char)(\'0\' + (char)s_pos);\n'
    '            bb[2] = (s_banner_kind == 1U) ? \'^\' : \'v\';\n'
    '            bb[3] = \'\\0\';\n'
    '            hud_panel(y0, rows, 246, 86, 62, 10);\n'
    '            hud_text5(y0, rows, 250, 88, 1, bb,\n'
    '                      (s_banner_kind == 1U) ? C_LED_GREEN : C_LED_RED);\n'
    '        }',
    '        if (s_banner_kind != 0U) {\n'
    '            uint32_t el = now - s_banner_t0;\n'
    '            int dx = 0;\n'
    '            if (el < RACE_BANNER_IN_MS) {\n'
    '                dx = (int)((RACE_BANNER_IN_MS - el) * 64U / RACE_BANNER_IN_MS);\n'
    '            } else if (el >= (RACE_BANNER_IN_MS + RACE_BANNER_HOLD_MS)) {\n'
    '                uint32_t e2 = el - RACE_BANNER_IN_MS - RACE_BANNER_HOLD_MS;\n'
    '                dx = (int)(e2 * 64U / RACE_BANNER_OUT_MS);\n'
    '            }\n'
    '            if (dx < 64) {\n'
    '                uint16_t bc = (s_banner_kind == 1U) ? C_LED_GREEN : C_LED_RED;\n'
    '                int bx = 246 + dx;\n'
    '                char bb[8];\n'
    '                hud_panel(y0, rows, bx, 86, 62, 12);\n'
    '                hud_arrow(y0, rows, bx + 6, 88, (s_banner_kind == 1U) ? 1U : 0U, bc);\n'
    '                bb[0] = \'P\'; bb[1] = (char)(\'0\' + (char)s_pos); bb[2] = \'\\0\';\n'
    '                hud_text5(y0, rows, bx + 12, 88, 1, bb, bc);\n'
    '            }\n'
    '        }',
    'banner anim')

# 12) 重置：COUNTDOWN 开始
rep('            s_pass_n = 0U;\n            s_car_ahead[0] = s_car_ahead[1] = s_car_ahead[2] = 1U;',
    '            s_pass_n = 0U;\n            s_pass_by_n = 0U;\n            s_car_ahead[0] = s_car_ahead[1] = s_car_ahead[2] = 1U;\n'
    '            s_car_lapped[0] = s_car_lapped[1] = s_car_lapped[2] = 0U;',
    'reset countdown')

# 13) 重置：Race_Init
rep('    s_pass_n = 0U;\n    s_pos = 1U;\n    s_car_ahead[0] = s_car_ahead[1] = s_car_ahead[2] = 1U;',
    '    s_pass_n = 0U;\n    s_pass_by_n = 0U;\n    s_pos = 1U;\n    s_car_ahead[0] = s_car_ahead[1] = s_car_ahead[2] = 1U;\n'
    '    s_car_lapped[0] = s_car_lapped[1] = s_car_lapped[2] = 0U;',
    'reset init')

# 14) AI 初值：laps/lapped
rep('            s_cars[ai].kind     = (ai == 1) ? RACE_AI_KIND_TRUCK : RACE_AI_KIND_SEDAN;\n'
    '            s_cars[ai].lane_t   = HAL_GetTick() + 1500U + (uint32_t)ai * 900U;',
    '            s_cars[ai].kind     = (ai == 1) ? RACE_AI_KIND_TRUCK : RACE_AI_KIND_SEDAN;\n'
    '            s_cars[ai].laps     = 0U;\n'
    '            s_cars[ai].lapped   = 0U;\n'
    '            s_cars[ai].lane_t   = HAL_GetTick() + 1500U + (uint32_t)ai * 900U;',
    'ai init')

# 15) finish 日志加被超次数
rep('    usb_printf("[RACE] finish total=%lums best=%lums pos=%u pass=%lu\\r\\n",\n'
    '               (unsigned long)s_total_ms, (unsigned long)s_best_lap,\n'
    '               (unsigned)s_pos, (unsigned long)s_pass_n);',
    '    usb_printf("[RACE] finish total=%lums best=%lums pos=%u pass=%lu passby=%lu\\r\\n",\n'
    '               (unsigned long)s_total_ms, (unsigned long)s_best_lap,\n'
    '               (unsigned)s_pos, (unsigned long)s_pass_n, (unsigned long)s_pass_by_n);',
    'finish log')

# 16) 1Hz race 行加 passby
rep('        usb_printf("[RACE] race rt=%lums lap_ms=%lums best=%lums pos=%u pass=%lu dist=%um\\r\\n",\n'
    '                   (unsigned long)((s_state == RACE_ST_RACE) ? (now - s_race_t0) : s_total_ms),\n'
    '                   (unsigned long)s_lap_ms, (unsigned long)s_best_lap,\n'
    '                   (unsigned)s_pos, (unsigned long)s_pass_n,\n'
    '                   (unsigned)(s_race_dist + 0.5f));',
    '        usb_printf("[RACE] race rt=%lums lap_ms=%lums best=%lums pos=%u pass=%lu passby=%lu dist=%um\\r\\n",\n'
    '                   (unsigned long)((s_state == RACE_ST_RACE) ? (now - s_race_t0) : s_total_ms),\n'
    '                   (unsigned long)s_lap_ms, (unsigned long)s_best_lap,\n'
    '                   (unsigned)s_pos, (unsigned long)s_pass_n, (unsigned long)s_pass_by_n,\n'
    '                   (unsigned)(s_race_dist + 0.5f));',
    '1Hz log')

io.open(P, 'w', encoding='utf-8', newline='').write(s)
print('v2e4 patch applied')
