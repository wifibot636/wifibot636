# -*- coding: utf-8 -*-
"""v2e4 预览补丁：滑入式超车横幅（进入/停留/滑出/被超四帧）"""
import io, sys

P = r'E:\6_harness\car-edc\f4-preview\_sim_race_preview.py'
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


# 1) 箭头 helper
rep("def draw_text_shadow(img, x, y, txt, col, scale=1):\n    draw_text5(img, x+1, y+1, txt, C_CAR_SHAD, scale)\n    draw_text5(img, x, y, txt, col, scale)",
    "def draw_text_shadow(img, x, y, txt, col, scale=1):\n    draw_text5(img, x+1, y+1, txt, C_CAR_SHAD, scale)\n    draw_text5(img, x, y, txt, col, scale)\n\n"
    "def draw_arrow(img, cx, ytop, up, col):\n    # v2e4：4 行高三角箭头（上/下）\n    for r in range(4):\n        w = (1 + 2*r) if up else (7 - 2*r)\n        img.span(cx - (w-1)//2, ytop + r, w, col)",
    'arrow helper')

# 2) POS 闪烁支持
rep("def draw_race_hud(img, lap, pos, lap_ms, best_ms, lap_dist):\n    draw_text5(img, 4, 66, 'LAP ', C_TACH_WHITE)\n    draw_text5(img, 4 + 5*6, 66, '%d/%d' % (lap, 3), C_TACH_WHITE)\n    draw_text5(img, 250, 66, 'POS ', C_TACH_WHITE)\n    draw_text5(img, 250 + 4*6, 66, '%d/4' % pos, C_TACH_WHITE)",
    "def draw_race_hud(img, lap, pos, lap_ms, best_ms, lap_dist, pos_flash=False):\n    draw_text5(img, 4, 66, 'LAP ', C_TACH_WHITE)\n    draw_text5(img, 4 + 5*6, 66, '%d/%d' % (lap, 3), C_TACH_WHITE)\n    draw_text5(img, 250, 66, 'POS ', C_TACH_WHITE)\n    draw_text5(img, 250 + 4*6, 66, '%d/4' % pos, C_LED_AMBER if pos_flash else C_TACH_WHITE)",
    'hud flash')

# 3) 横幅动画（含 banner_el 参数）
rep("def draw_state_overlay(img, state, off, blink, lap, pos, lap_ms, best_ms,\n                       total_ms, lap_dist, cd_step, go,\n                       banner_kind=0, banner_pos=0, lap_times=()):",
    "def draw_state_overlay(img, state, off, blink, lap, pos, lap_ms, best_ms,\n                       total_ms, lap_dist, cd_step, go,\n                       banner_kind=0, banner_pos=0, lap_times=(), banner_el=999999):",
    'overlay sig')

rep("        draw_race_hud(img, lap, pos, lap_ms, best_ms, lap_dist)",
    "        flash = bool(banner_kind) and ((banner_el // 120) % 2 == 0)\n        draw_race_hud(img, lap, pos, lap_ms, best_ms, lap_dist, flash)",
    'overlay hud call')

rep("        if banner_kind:\n            draw_panel(img, 246, 86, 62, 10)\n            draw_text5(img, 250, 88, 'P%d%s' % (banner_pos, '^' if banner_kind == 1 else 'v'),\n                       C_LED_GREEN if banner_kind == 1 else C_LED_RED)",
    "        if banner_kind:\n            IN_MS, HOLD_MS, OUT_MS = 150, 900, 200\n            el = banner_el\n            if el < IN_MS:\n                dx = int((IN_MS - el) * 64 / IN_MS)\n            elif el >= IN_MS + HOLD_MS:\n                dx = int((el - IN_MS - HOLD_MS) * 64 / OUT_MS)\n            else:\n                dx = 0\n            if dx < 64:\n                bc = C_LED_GREEN if banner_kind == 1 else C_LED_RED\n                bx = 246 + dx\n                draw_panel(img, bx, 86, 62, 12)\n                draw_arrow(img, bx + 6, 88, banner_kind == 1, bc)\n                draw_text5(img, bx + 12, 88, 'P%d' % banner_pos, bc)",
    'banner anim')

# 4) frame/render 透传 banner_el
rep("          cloud_off=0, banner_kind=0, banner_pos=0, lap_times=(),\n          sparks=None, smoke=None, car_x=0.0, hill_off=0,",
    "          cloud_off=0, banner_kind=0, banner_pos=0, lap_times=(), banner_el=999999,\n          sparks=None, smoke=None, car_x=0.0, hill_off=0,",
    'frame sig')

rep("    draw_state_overlay(img, state, off, blink, lap, pos, lap_ms, best_ms,\n                       total_ms, lap_dist, cd_step, go,\n                       banner_kind, banner_pos, lap_times)",
    "    draw_state_overlay(img, state, off, blink, lap, pos, lap_ms, best_ms,\n                       total_ms, lap_dist, cd_step, go,\n                       banner_kind, banner_pos, lap_times, banner_el)",
    'frame call')

rep("           cd_step=0, go=False, cloud_off=0, banner_kind=0, banner_pos=0,\n           lap_times=(), sparks=None, smoke=None, car_x=0.0, hill_off=0,\n           curve=None, track_w=1.0):",
    "           cd_step=0, go=False, cloud_off=0, banner_kind=0, banner_pos=0,\n           lap_times=(), banner_el=999999, sparks=None, smoke=None, car_x=0.0, hill_off=0,\n           curve=None, track_w=1.0):",
    'render sig')

rep("                   cd_step, go, cloud_off, banner_kind, banner_pos, lap_times,\n                   sparks, smoke, car_x, hill_off, curve, track_w), out_png, scale)",
    "                   cd_step, go, cloud_off, banner_kind, banner_pos, lap_times, banner_el,\n                   sparks, smoke, car_x, hill_off, curve, track_w), out_png, scale)",
    'render call')

io.open(P, 'w', encoding='utf-8', newline='').write(s)
print('v2e4 preview patch applied')
