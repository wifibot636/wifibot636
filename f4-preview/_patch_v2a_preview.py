# -*- coding: utf-8 -*-
# v2a 预览脚本扩展：世界抖动 / 出界尘土 / OFF TRACK HUD / 碰撞帧 + 日志样例
import io

P = r'E:\6_harness\car-edc\f4-preview\_sim_race_preview.py'
s = io.open(P, encoding='utf-8').read()


def rep(old, new):
    global s
    n = s.count(old)
    assert n == 1, 'count=%d for %r' % (n, old[:70])
    s = s.replace(old, new)


# 1) 尘土配色 + 5x7 字母表（插在 STARS 定义后）
rep(
"""def build_sky(img):""",
"""C_DUST = rgb(0x8A7048)
C_DUST2 = rgb(0xC0A26A)

# v2a：HUD 英文 5x7（OFF TRACK）
FONT5X7_UP = {
    'O': (0x0E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    'F': (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x10),
    'T': (0x1F, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04),
    'R': (0x1E, 0x11, 0x11, 0x1E, 0x14, 0x12, 0x11),
    'A': (0x0E, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    'C': (0x0E, 0x11, 0x10, 0x10, 0x10, 0x11, 0x0E),
    'K': (0x11, 0x12, 0x14, 0x18, 0x14, 0x12, 0x11),
    ' ': (0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00),
}

def draw_text5(img, x, ytop, txt, col, scale=1):
    for ch in txt:
        rows = FONT5X7_UP.get(ch, FONT5X7_UP[' '])
        for fr, bits in enumerate(rows):
            for bc in range(5):
                if bits & (1 << (4 - bc)):
                    img.rect(x + bc*scale, ytop + fr*scale, scale, scale, col)
        x += 6*scale

def draw_dust(img, seed=0xACE1, n=18):
    for i in range(n):
        seed = ((seed << 7) ^ seed) & 0xFFFF
        seed = (seed ^ (seed >> 9)) & 0xFFFF
        seed = ((seed << 8) ^ seed) & 0xFFFF
        if seed == 0: seed = 0xACE1
        x = 20 + seed % 280
        seed = ((seed << 7) ^ seed) & 0xFFFF
        seed = (seed ^ (seed >> 9)) & 0xFFFF
        seed = ((seed << 8) ^ seed) & 0xFFFF
        y = HORIZON + 34 + seed % (ROAD_BOTTOM - HORIZON - 34)
        col = C_DUST2 if (i & 1) else C_DUST
        img.span(x, y, 2 if (i % 3 == 0) else 1, col)

def build_sky(img):""")

# 2) row_params / ground / road 支持 view_dx
rep("def row_params(i, curve):", "def row_params(i, curve, view_dx=0):")
s = s.replace("    center = 160 + int(curve*90.0*(1.0-t)*(1.0-t))",
              "    center = 160 + int(curve*90.0*(1.0-t)*(1.0-t)) + view_dx")

rep("def draw_ground(img, curve):", "def draw_ground(img, curve, view_dx=0):")
rep("        _, _, _, _, grass, _, _ = row_params(i, curve)",
    "        _, _, _, _, grass, _, _ = row_params(i, curve, view_dx)")

rep("def draw_road(img, curve):", "def draw_road(img, curve, view_dx=0):")
rep("        t, hw, center, dash, _, road, sh = row_params(i, curve)",
    "        t, hw, center, dash, _, road, sh = row_params(i, curve, view_dx)")

# 3) objects / cars 支持 view_dx
rep("def draw_objects(img, curve, player_dist, want_seam):",
    "def draw_objects(img, curve, player_dist, want_seam, view_dx=0):")
# draw_objects 的 center 已由上面的全局 replace 加上 view_dx
rep("            halfw = int(row_params(i, curve)[1] + 0.5)",
    "            halfw = int(row_params(i, curve, view_dx)[1] + 0.5)")

rep("def draw_cars(img, curve, cars):", "def draw_cars(img, curve, cars, view_dx=0):")
rep("        xc = 160.0 + off + LANES[idx]*hw",
    "        xc = 160.0 + off + LANES[idx]*hw + view_dx")

# 4) frame 支持 view_dx / off / dust / blink
rep(
"""def frame(player_dist, speed_ms, cars, hud=True):
    curve = 0.60*math.sin(player_dist*0.012) + 0.30*math.sin(player_dist*0.0047+1.9)""",
"""def frame(player_dist, speed_ms, cars, hud=True, view_dx=0, off=False,
          dust_seed=0xACE1, blink=True):
    curve = 0.60*math.sin(player_dist*0.012) + 0.30*math.sin(player_dist*0.0047+1.9)""")

rep(
"""    draw_ground(img, curve)
    draw_objects(img, curve, player_dist, False)   # 杆/柱/灌木/护栏（路面之前）
    draw_road(img, curve)                          # 路面在物体之上
    draw_objects(img, curve, player_dist, True)    # 路面横纹（路面之上）
    draw_speed_lines(img, player_dist, kmh)
    draw_cars(img, curve, cars)""",
"""    draw_ground(img, curve, view_dx)
    draw_objects(img, curve, player_dist, False, view_dx)   # 杆/柱/灌木/护栏（路面之前）
    draw_road(img, curve, view_dx)                          # 路面在物体之上
    draw_objects(img, curve, player_dist, True, view_dx)    # 路面横纹（路面之上）
    draw_speed_lines(img, player_dist, kmh)
    draw_cars(img, curve, cars, view_dx)
    if off:
        draw_dust(img, dust_seed)
        if blink:
            draw_text5(img, 133, 68, 'OFF TRACK', C_LED_RED)""")

# 5) render 支持新参数
rep(
"""def render(player_dist, speed_ms, cars, out_png, scale=2, hud=True):
    save_png(frame(player_dist, speed_ms, cars, hud), out_png, scale)""",
"""def render(player_dist, speed_ms, cars, out_png, scale=2, hud=True,
           view_dx=0, off=False, dust_seed=0xACE1, blink=True):
    save_png(frame(player_dist, speed_ms, cars, hud, view_dx, off, dust_seed, blink),
             out_png, scale)""")

# 6) __main__：追加 v2a 两帧 + 日志样例
rep(
"""    if diff <= 2000:
        print('WARN: diff <= 2000')""",
"""    if diff <= 2000:
        print('WARN: diff <= 2000')

    # ---- v2a：出界帧（草地 + 尘土 + OFF TRACK HUD；世界抖动 2px）----
    render(120.0, 28.0, [2.4, 4.2, 6.8], out + '_offtrack.png', scale=2,
           view_dx=2, off=True, dust_seed=0x1BAD)
    render(120.0, 28.0, [2.4, 4.2, 6.8], out + '_offtrack_1x.png', scale=1,
           view_dx=2, off=True, dust_seed=0x1BAD)

    # ---- v2a：碰撞帧（AI 车贴近 + 屏幕抖动；HUD 减速后）----
    render(120.0, 30.0, [0.85, 3.2, 6.0], out + '_hit.png', scale=2, view_dx=4)

    # ---- v2a：1Hz 日志样例（离线推演，与 C 侧字段/阈值一致）----
    # 事件脚本：t=0.5s 撞 AI 车；t=1.0~3.4s 出界（2s 后触发 offpen）；t=4.5s 撞护栏
    lines = []
    t, dt = 0.0, 1.0/33.0
    spd = 44.4
    hit_n = wall_n = off_n = 0
    hit_last = -10.0
    off_start = None
    off_pen = False
    next_sec = 1
    while t < 5.2:
        t += dt
        if (t >= 0.5) and (t - hit_last) > 0.6 and hit_n == 0:
            hit_last = t
            hit_n += 1
            spd *= 0.68
            lines.append('[RACE] hit car=1 gap=115 lane=6 spd=%u' % int(spd*3.6+0.5))
        if 1.0 <= t < 3.4:
            if off_start is None:
                off_start = t
                off_n += 1
            spd -= 4.5*dt
            if spd > 30.0: spd -= 8.0*dt
            if spd < 0: spd = 0.0
            if (t - off_start) > 2.0 and not off_pen:
                off_pen = True
                spd *= 0.85
                lines.append('[RACE] offpen t=2000ms spd=%u' % int(spd*3.6+0.5))
        elif off_start is not None and t >= 3.4:
            off_start, off_pen = None, False
        if (t >= 4.5) and wall_n == 0:
            wall_n += 1
            spd *= 0.72
            lines.append('[RACE] wall side=1 spd=%u' % int(spd*3.6+0.5))
        if t >= next_sec:
            lines.append('[RACE] fps=31 min=28 draw_us=7200 spi_us=15000 wait_us=9700 '
                         'bands=18 px=24100 spi_err=0 dma=1 presc=2 spd=%u gear=%u thr=0 brk=0 '
                         'enc=0 steer=0 auto=1 col=%d off=%d lap=0 cp=0 state=2'
                         % (int(spd*3.6+0.5), 5, hit_n, off_n))
            next_sec += 1
    with open(r'E:\6_harness\car-edc\f4-preview\serial_log_v2a_sample.txt',
              'w', encoding='utf-8', newline='') as f:
        f.write('\r\n'.join(lines) + '\r\n')
    print('wrote serial_log_v2a_sample.txt (%d lines)' % len(lines))""")

io.open(P, 'w', encoding='utf-8', newline='').write(s)
print('preview script patched OK')
