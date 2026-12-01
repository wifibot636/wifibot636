# -*- coding: utf-8 -*-
"""v2d 预览补丁：山丘层 + 相机横移 + 草地纹理/土路 + 出界红色边缘警示 + 大 OFF TRACK。

在 v2c 版 _sim_race_preview.py 上按锚点替换；断言失败则不动文件。
"""
import io

P = r'E:\6_harness\car-edc\f4-preview\_sim_race_preview.py'
s = io.open(P, encoding='utf-8').read()
steps = 0


def rep(old, new):
    global s, steps
    assert s.count(old) == 1, 'anchor count=%d for %r' % (s.count(old), old[:60])
    s = s.replace(old, new)
    steps += 1


# 1) 配色：山丘/土路
rep("C_CLOUD = rgb(0xE8A98A)",
    "C_CLOUD = rgb(0xE8A98A)\nC_HILL_FAR = rgb(0x3A2E4A)   # v2d 远山丘（雾化暗紫）\n"
    "C_HILL_NEAR = rgb(0x4A3A52)  # v2d 近山丘（暗紫褐）\nC_DIRT = rgb(0x6A5438)      # v2d 土路/草地裸土")

# 2) 山丘高度表（在 CLOUD_H 之后）
rep("""def draw_sparks(img, cx, cy, seed=0x1D2B, n=8):""",
    """HILL_TOP = 30
HILL_H_F = []
HILL_H_N = []
for _x in range(512):
    _xx = float(_x)
    _hf = 17.0 + 9.0*math.sin(_xx*0.019) + 6.0*math.sin(_xx*0.0073+1.1) + 3.0*math.sin(_xx*0.041+2.4)
    _hn = 10.0 + 6.0*math.sin(_xx*0.027+0.8) + 4.0*math.sin(_xx*0.011+2.9) + 2.0*math.sin(_xx*0.063+0.3)
    HILL_H_F.append(max(6, min(34, int(_hf))))
    HILL_H_N.append(max(4, min(20, int(_hn))))


def draw_sparks(img, cx, cy, seed=0x1D2B, n=8):""")

# 3) build_sky：加 hill_off，画两层山丘（在太阳光晕之后、远山之前）
rep("def build_sky(img, cloud_off=0):", "def build_sky(img, cloud_off=0, hill_off=0):")
rep("""            if d2 <= 100: c = P_SUN
            elif d2 <= 484:
                w = (484-d2)*255//(484-100); c = mix(c, P_SUN, w)
            if y >= HORIZON-int(max(3,min(24,hf))): c = C_MTN_FAR""",
    """            if d2 <= 100: c = P_SUN
            elif d2 <= 484:
                w = (484-d2)*255//(484-100); c = mix(c, P_SUN, w)
            # v2d：两层山丘（远层偏移 1/2，近层全偏移），视差随车/弯移动
            if y >= HILL_TOP:
                if HORIZON - HILL_H_F[(x + hill_off//2) & 511] <= y: c = C_HILL_FAR
                if HORIZON - HILL_H_N[(x + hill_off) & 511] <= y: c = C_HILL_NEAR
            if y >= HORIZON-int(max(3,min(24,hf))): c = C_MTN_FAR""")

# 4) row_params：相机横移（center 减 car_x*hw）
rep("""def row_params(i, curve, view_dx=0):
    t = i / PERS
    hw = 6.0 + 119.0*t*math.sqrt(t)
    center = 160 + int(curve*90.0*(1.0-t)*(1.0-t)) + view_dx""",
    """def row_params(i, curve, view_dx=0, car_x=0.0):
    t = i / PERS
    hw = 6.0 + 119.0*t*math.sqrt(t)
    center = 160 + int(curve*90.0*(1.0-t)*(1.0-t)) + view_dx - int(car_x*hw)""")

# 5) draw_ground / draw_road 传 car_x
rep("""def draw_ground(img, curve, view_dx=0):
    for i in range(ROAD_BOTTOM-HORIZON):
        y = HORIZON + i
        _, _, _, _, grass, _, _ = row_params(i, curve, view_dx)""",
    """def draw_ground(img, curve, view_dx=0, car_x=0.0):
    for i in range(ROAD_BOTTOM-HORIZON):
        y = HORIZON + i
        _, _, _, _, grass, _, _ = row_params(i, curve, view_dx, car_x)""")
rep("""def draw_road(img, curve, view_dx=0):
    for i in range(ROAD_BOTTOM-HORIZON):
        y = HORIZON + i
        t, hw, center, dash, _, road, sh = row_params(i, curve, view_dx)""",
    """def draw_road(img, curve, view_dx=0, car_x=0.0):
    for i in range(ROAD_BOTTOM-HORIZON):
        y = HORIZON + i
        t, hw, center, dash, _, road, sh = row_params(i, curve, view_dx, car_x)""")

# 6) draw_objects：center 减 car_x*hw
rep("def draw_objects(img, curve, player_dist, want_seam, view_dx=0):",
    "def draw_objects(img, curve, player_dist, want_seam, view_dx=0, car_x=0.0):")
rep("""        hw = 6.0 + 119.0*t*math.sqrt(t)
        center = 160 + int(curve*90.0*(1.0-t)*(1.0-t)) + view_dx
        sgn = 1 if side else -1""",
    """        hw = 6.0 + 119.0*t*math.sqrt(t)
        center = 160 + int(curve*90.0*(1.0-t)*(1.0-t)) + view_dx - int(car_x*hw)
        sgn = 1 if side else -1""")
rep("""            halfw = int(row_params(i, curve, view_dx)[1] + 0.5)""",
    """            halfw = int(row_params(i, curve, view_dx, car_x)[1] + 0.5)""")

# 7) draw_cars：xc 减 car_x*hw
rep("def draw_cars(img, curve, cars, view_dx=0):", "def draw_cars(img, curve, cars, view_dx=0, car_x=0.0):")
rep("""        xc = 160.0 + off + LANES[idx]*hw + view_dx""",
    """        xc = 160.0 + off + LANES[idx]*hw + view_dx - car_x*hw""")

# 8) 新增：草地纹理/土路（在 draw_ground 之后插函数）
rep("""def draw_road(img, curve, view_dx=0, car_x=0.0):""",
    """def draw_grass_tex(img, curve, car_x=0.0, view_dx=0, off=False):
    \"\"\"v2d 出界体感：草地暗纹 + 近场裸土/土路色（只画路面外侧）\"\"\"
    dark = mix(P_GRASS_NEAR, rgb(0x1A2414), 110)
    for i in range(ROAD_BOTTOM-HORIZON):
        y = HORIZON + i
        t, hw, center, dash, grass, road, sh = row_params(i, curve, view_dx, car_x)
        halfw = int(hw + 0.5)
        step = 5 if i > 30 else 9
        xo = (i * 7 + (int(car_x*30) & 15)) % step
        x = xo
        while x < center - halfw - 6:
            img.px(x, y, dark); x += step
        x = center + halfw + 6 + xo
        while x < RW:
            img.px(x, y, dark); x += step
        if off and i >= 26:
            # 近场两侧裸土（抖动感靠相位偏移）
            span = 6 + (i - 26)
            for sd in (-1, 1):
                x0 = center + sd*int(hw + 4 + (i % 3) * 2) - (span if sd < 0 else 0)
                if x0 < 0 or x0 >= RW: continue
                img.span(x0, y, min(span, RW - x0), C_DIRT)


def draw_road(img, curve, view_dx=0, car_x=0.0):""")

# 9) frame：加 car_x/hill_off 参数、调用更新、红色边缘与大字 OFF TRACK、尘土增强
rep("""def frame(player_dist, speed_ms, cars, hud=True, view_dx=0, off=False,
          dust_seed=0xACE1, blink=True, state='RACE', lap=1, pos=1,
          lap_ms=0, best_ms=0, total_ms=0.0, lap_dist=0.0, cd_step=0, go=False,
          cloud_off=0, banner_kind=0, banner_pos=0, lap_times=(),
          sparks=None, smoke=None):""",
    """def frame(player_dist, speed_ms, cars, hud=True, view_dx=0, off=False,
          dust_seed=0xACE1, blink=True, state='RACE', lap=1, pos=1,
          lap_ms=0, best_ms=0, total_ms=0.0, lap_dist=0.0, cd_step=0, go=False,
          cloud_off=0, banner_kind=0, banner_pos=0, lap_times=(),
          sparks=None, smoke=None, car_x=0.0, hill_off=0):""")
rep("""    img = Img()
    build_sky(img, cloud_off)
    draw_ground(img, curve, view_dx)
    draw_objects(img, curve, player_dist, False, view_dx)   # 杆/柱/灌木/护栏（路面之前）
    draw_road(img, curve, view_dx)                          # 路面在物体之上
    draw_objects(img, curve, player_dist, True, view_dx)    # 路面横纹（路面之上）
    draw_speed_lines(img, player_dist, kmh)
    draw_cars(img, curve, cars, view_dx)""",
    """    img = Img()
    build_sky(img, cloud_off, hill_off)
    draw_ground(img, curve, view_dx, car_x)
    draw_objects(img, curve, player_dist, False, view_dx, car_x)  # 杆/柱/灌木/护栏（路面之前）
    draw_road(img, curve, view_dx, car_x)                         # 路面在物体之上
    draw_objects(img, curve, player_dist, True, view_dx, car_x)   # 路面横纹（路面之上）
    draw_grass_tex(img, curve, car_x, view_dx, off)
    draw_speed_lines(img, player_dist, kmh)
    draw_cars(img, curve, cars, view_dx, car_x)""")
rep("""    if off:
        draw_dust(img, dust_seed)""",
    """    if off:
        draw_dust(img, dust_seed, 30)
        if blink:
            # v2d：屏幕左右红色边缘警示（出界体感）
            for yy in range(HORIZON, ROAD_BOTTOM):
                img.span(0, yy, 3, C_LED_RED)
                img.span(RW-3, yy, 3, C_LED_RED)""")
# 去掉旧的小字 OFF TRACK（RACE 分支内），改到大字画在 body 后
rep("""        draw_race_hud(img, lap, pos, lap_ms, best_ms, lap_dist)
        if off and blink:
            draw_small_text(img, 141, 70, 'OFF TRACK', C_LED_RED)""",
    """        draw_race_hud(img, lap, pos, lap_ms, best_ms, lap_dist)
        if off and blink:
            draw_text_shadow(img, 100, 74, 'OFF TRACK', C_LED_RED, 2)""")

# 10) render 透传 car_x/hill_off
rep("""def render(player_dist, speed_ms, cars, out_png, scale=2, hud=True,
           view_dx=0, off=False, dust_seed=0xACE1, blink=True, state='RACE',
           lap=1, pos=1, lap_ms=0, best_ms=0, total_ms=0.0, lap_dist=0.0,
           cd_step=0, go=False, cloud_off=0, banner_kind=0, banner_pos=0,
           lap_times=(), sparks=None, smoke=None):""",
    """def render(player_dist, speed_ms, cars, out_png, scale=2, hud=True,
           view_dx=0, off=False, dust_seed=0xACE1, blink=True, state='RACE',
           lap=1, pos=1, lap_ms=0, best_ms=0, total_ms=0.0, lap_dist=0.0,
           cd_step=0, go=False, cloud_off=0, banner_kind=0, banner_pos=0,
           lap_times=(), sparks=None, smoke=None, car_x=0.0, hill_off=0):""")
rep("""    save_png(frame(player_dist, speed_ms, cars, hud, view_dx, off, dust_seed,
                   blink, state, lap, pos, lap_ms, best_ms, total_ms, lap_dist,
                   cd_step, go, cloud_off, banner_kind, banner_pos, lap_times,
                   sparks, smoke), out_png, scale)""",
    """    save_png(frame(player_dist, speed_ms, cars, hud, view_dx, off, dust_seed,
                   blink, state, lap, pos, lap_ms, best_ms, total_ms, lap_dist,
                   cd_step, go, cloud_off, banner_kind, banner_pos, lap_times,
                   sparks, smoke, car_x, hill_off), out_png, scale)""")

# 11) __main__：行驶帧带山丘视差；出界帧带相机横移/土路/红边
rep("""    a2 = frame(120.0, 44.4, [2.4, 4.2, 6.8])
    b2 = frame(121.5, 44.4, [2.4, 4.2, 6.8])""",
    """    a2 = frame(120.0, 44.4, [2.4, 4.2, 6.8], car_x=0.0, hill_off=48)
    b2 = frame(121.5, 44.4, [2.4, 4.2, 6.8], car_x=0.0, hill_off=54)""")
rep("""    render(120.0, 28.0, [2.4, 4.2, 6.8], out + '_offtrack.png', scale=2,
           view_dx=2, off=True, dust_seed=0x1BAD)
    render(120.0, 28.0, [2.4, 4.2, 6.8], out + '_offtrack_1x.png', scale=1,
           view_dx=2, off=True, dust_seed=0x1BAD)""",
    """    render(120.0, 28.0, [2.4, 4.2, 6.8], out + '_offtrack.png', scale=2,
           view_dx=2, off=True, dust_seed=0x1BAD, car_x=1.12, hill_off=96)
    render(120.0, 28.0, [2.4, 4.2, 6.8], out + '_offtrack_1x.png', scale=1,
           view_dx=2, off=True, dust_seed=0x1BAD, car_x=1.12, hill_off=96)
    # v2d：山丘视差两帧（左/右打方向时山丘反向移动）
    render(120.0, 44.4, [2.4, 4.2, 6.8], out + '_hills_a.png', scale=2,
           car_x=-0.85, hill_off=18, cloud_off=120)
    render(120.0, 44.4, [2.4, 4.2, 6.8], out + '_hills_b.png', scale=2,
           car_x=0.85, hill_off=120, cloud_off=120)""")

# 12) 日志样例：v2d（keymap + 出界/惩罚/山丘不影响日志）
rep("""    with open(r'E:\\6_harness\\car-edc\\f4-preview\\serial_log_v2c_sample.txt',
              'w', encoding='utf-8', newline='') as f:
        f.write('\\r\\n'.join(v2c) + '\\r\\n')
    print('wrote serial_log_v2c_sample.txt (%d lines)' % len(v2c))""",
    """    with open(r'E:\\6_harness\\car-edc\\f4-preview\\serial_log_v2c_sample.txt',
              'w', encoding='utf-8', newline='') as f:
        f.write('\\r\\n'.join(v2c) + '\\r\\n')
    print('wrote serial_log_v2c_sample.txt (%d lines)' % len(v2c))

    # ==== v2d：日志样例（keymap=DEV、DEV 按键映射：thr=PC13 brk=PB0）====
    v2d = [x.replace('demo init spi=24M presc=2 frame_ms=30 auto=1',
                     'demo init spi=24M presc=2 frame_ms=30 auto=1 keymap=DEV')
              .replace('thr=1 brk=0', 'thr=1 brk=0') for x in v2c]
    v2d.append('[RACE] keymap=DEV thr=PC13 brk=PB0 steer=ENCA/B mode=PA8')
    with open(r'E:\\6_harness\\car-edc\\f4-preview\\serial_log_v2d_sample.txt',
              'w', encoding='utf-8', newline='') as f:
        f.write('\\r\\n'.join(v2d) + '\\r\\n')
    print('wrote serial_log_v2d_sample.txt (%d lines)' % len(v2d))""")

io.open(P, 'w', encoding='utf-8', newline='').write(s)
print('v2d preview patch applied, steps=%d' % steps)
