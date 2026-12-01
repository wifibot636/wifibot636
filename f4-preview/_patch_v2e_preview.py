# -*- coding: utf-8 -*-
# v2e 预览：路宽/抖动衰减/速度线档位条件/AI 车型+平滑横向（dict）；新增 AI 3 帧与弯道 2 帧
import io, sys

P = r'E:\6_harness\car-edc\f4-preview\_sim_race_preview.py'
s = io.open(P, encoding='utf-8').read()
n0 = len(s)
steps = []

def rep(tag, old, new, cnt=1):
    global s
    c = s.count(old)
    if c != cnt:
        print('FAIL [%s] count=%d expected=%d' % (tag, c, cnt)); print(old[:300]); sys.exit(2)
    s = s.replace(old, new, cnt); steps.append(tag)

rep('row_params',
'''def row_params(i, curve, view_dx=0, car_x=0.0):
    t = i / PERS
    hw = 6.0 + 119.0*t*math.sqrt(t)
    center = 160 + int(curve*90.0*(1.0-t)*(1.0-t)) + view_dx - int(car_x*hw)''',
'''def row_params(i, curve, view_dx=0, car_x=0.0, track_w=1.0):
    t = i / PERS
    hw = (6.0 + 119.0*t*math.sqrt(t)) * track_w
    # v2e：抖动按距离衰减（地平线不横移）
    center = 160 + int(curve*90.0*(1.0-t)*(1.0-t)) + int(view_dx*(1.0-t)*(1.0-t)) - int(car_x*hw)''')

rep('draw_ground',
'''def draw_ground(img, curve, view_dx=0, car_x=0.0):
    for i in range(ROAD_BOTTOM-HORIZON):
        y = HORIZON + i
        _, _, _, _, grass, _, _ = row_params(i, curve, view_dx, car_x)''',
'''def draw_ground(img, curve, view_dx=0, car_x=0.0, track_w=1.0):
    for i in range(ROAD_BOTTOM-HORIZON):
        y = HORIZON + i
        _, _, _, _, grass, _, _ = row_params(i, curve, view_dx, car_x, track_w)''')

rep('draw_grass_tex',
'''def draw_grass_tex(img, curve, car_x=0.0, view_dx=0, off=False):''',
'''def draw_grass_tex(img, curve, car_x=0.0, view_dx=0, off=False, track_w=1.0):''')
rep('draw_grass_tex_body',
'''        t, hw, center, dash, grass, road, sh = row_params(i, curve, view_dx, car_x)''',
'''        t, hw, center, dash, grass, road, sh = row_params(i, curve, view_dx, car_x, track_w)''')

rep('draw_road',
'''def draw_road(img, curve, view_dx=0, car_x=0.0):
    for i in range(ROAD_BOTTOM-HORIZON):
        y = HORIZON + i
        t, hw, center, dash, _, road, sh = row_params(i, curve, view_dx, car_x)''',
'''def draw_road(img, curve, view_dx=0, car_x=0.0, track_w=1.0):
    for i in range(ROAD_BOTTOM-HORIZON):
        y = HORIZON + i
        t, hw, center, dash, _, road, sh = row_params(i, curve, view_dx, car_x, track_w)''')

rep('draw_objects',
'''def draw_objects(img, curve, player_dist, want_seam, view_dx=0, car_x=0.0):''',
'''def draw_objects(img, curve, player_dist, want_seam, view_dx=0, car_x=0.0, track_w=1.0):''')
rep('draw_objects_body',
'''        hw = 6.0 + 119.0*t*math.sqrt(t)
        center = 160 + int(curve*90.0*(1.0-t)*(1.0-t)) + view_dx - int(car_x*hw)''',
'''        hw = (6.0 + 119.0*t*math.sqrt(t)) * track_w
        center = 160 + int(curve*90.0*(1.0-t)*(1.0-t)) + int(view_dx*(1.0-t)*(1.0-t)) - int(car_x*hw)''')
rep('draw_objects_seam',
'''            halfw = int(row_params(i, curve, view_dx, car_x)[1] + 0.5)''',
'''            halfw = int(row_params(i, curve, view_dx, car_x, track_w)[1] + 0.5)''')

rep('speed_lines',
'''def draw_speed_lines(img, player_dist, speed_kmh):
    if speed_kmh < 120.0: return
    n = 10 if speed_kmh > 180.0 else 6''',
'''def draw_speed_lines(img, player_dist, speed_kmh, gear=6):
    # v2e：只有高档位高速才出速度线
    if gear < 5 or speed_kmh < 140.0: return
    n = 8 if speed_kmh > 180.0 else 4''')

rep('draw_cars',
'''def draw_cars(img, curve, cars, view_dx=0, car_x=0.0):
    for idx, d in enumerate(cars):
        d = max(0.6, d)
        yc = HORIZON + PERS/(d*0.60+0.90)
        t = max(0.0, min(1.0, (yc-HORIZON)/PERS))
        hw = 6.0 + 119.0*t*math.sqrt(t)
        off = curve*90.0*(1.0-t)*(1.0-t)
        w = 8.0 + 60.0/(d+1.2)
        xc = 160.0 + off + LANES[idx]*hw + view_dx - car_x*hw
        x0, x1 = int(xc-w*0.5), int(xc+w*0.5)
        ybot = min(ROAD_BOTTOM-1, int(yc)); h = max(3, int(w*0.62)); ytop = ybot-h
        if x1 < x0 or (x1-x0+1) < 4: continue
        wh = h//3 if h >= 6 else 2
        for y in range(max(HORIZON,ytop), min(ROAD_BOTTOM, ybot+1)):
            for x in range(max(0,x0), min(RW,x1+1)):
                c = C_CAR_SHAD if y == ybot else (C_CAR_WIN if y <= ytop+wh else C_CAR_BODY)
                img.p[y][x] = c
        ty0 = max(ytop+wh+1, ybot-3); ty1 = max(ty0, ybot-2)
        tlw = 3 if (x1-x0+1) >= 12 else 2
        xl, xr = x0+1, x1-tlw
        if xr <= xl+1: xl, xr, tlw = x0, x1-1, 2
        for y in range(ty0, ty1+1):
            if y < HORIZON or y >= ROAD_BOTTOM: continue
            for x in range(xl, xl+tlw):
                if 0 <= x < RW: img.p[y][x] = C_TAIL
            for x in range(xr, xr+tlw):
                if 0 <= x < RW: img.p[y][x] = C_TAIL''',
'''def draw_cars(img, curve, cars, view_dx=0, car_x=0.0, track_w=1.0):
    """cars 元素可为相对距离 float，或 dict {dist,lane,kind}（v2e 自然车流）"""
    for idx, car in enumerate(cars):
        if isinstance(car, dict):
            d = car.get('dist', 10.0)
            lane = car.get('lane', LANES[idx % 3])
            kind = car.get('kind', 0)
        else:
            d, lane, kind = car, LANES[idx % 3], 0
        d = max(0.6, d)
        if d > 45.0: continue          # v2e：远车裁剪（避免地平线像素点）
        yc = HORIZON + PERS/(d*0.60+0.90)
        t = max(0.0, min(1.0, (yc-HORIZON)/PERS))
        hw = (6.0 + 119.0*t*math.sqrt(t)) * track_w
        off = curve*90.0*(1.0-t)*(1.0-t)
        w = 8.0 + 60.0/(d+1.2)
        if kind == 1: w *= 1.25
        xc = 160.0 + off + lane*hw + int(view_dx*(1.0-t)*(1.0-t)) - car_x*hw
        x0, x1 = int(xc-w*0.5), int(xc+w*0.5)
        ybot = min(ROAD_BOTTOM-1, int(yc)); h = max(3, int(w*0.62))
        if kind == 1: h = max(3, int(h*1.35))
        ytop = ybot-h
        if x1 < x0 or (x1-x0+1) < 4: continue
        wh = h//3 if h >= 6 else 2
        for y in range(max(HORIZON,ytop), min(ROAD_BOTTOM, ybot+1)):
            for x in range(max(0,x0), min(RW,x1+1)):
                c = C_CAR_SHAD if y == ybot else (C_CAR_WIN if y <= ytop+wh else C_CAR_BODY)
                img.p[y][x] = c
        ty0 = max(ytop+wh+1, ybot-3); ty1 = max(ty0, ybot-2)
        tlw = 3 if (x1-x0+1) >= 12 else 2
        xl, xr = x0+1, x1-tlw
        if xr <= xl+1: xl, xr, tlw = x0, x1-1, 2
        for y in range(ty0, ty1+1):
            if y < HORIZON or y >= ROAD_BOTTOM: continue
            for x in range(xl, xl+tlw):
                if 0 <= x < RW: img.p[y][x] = C_TAIL
            for x in range(xr, xr+tlw):
                if 0 <= x < RW: img.p[y][x] = C_TAIL
        if kind == 1:   # 卡车双联尾灯（C 侧 v2e 同款）
            ty0 = max(ytop+1, ybot-7); ty1 = max(ty0, ybot-6)
            tlw = 3 if (x1-x0+1) >= 14 else 2
            xl2, xr2 = x0+2, x1-tlw-1
            for y in range(ty0, ty1+1):
                if y < HORIZON or y >= ROAD_BOTTOM: continue
                for x in range(xl2, xl2+tlw):
                    if 0 <= x < RW: img.p[y][x] = C_TAIL
                for x in range(xr2, xr2+tlw):
                    if 0 <= x < RW: img.p[y][x] = C_TAIL''')

rep('frame_sig',
'''def frame(player_dist, speed_ms, cars, hud=True, view_dx=0, off=False,
          dust_seed=0xACE1, blink=True, state='RACE', lap=1, pos=1,
          lap_ms=0, best_ms=0, total_ms=0.0, lap_dist=0.0, cd_step=0, go=False,
          cloud_off=0, banner_kind=0, banner_pos=0, lap_times=(),
          sparks=None, smoke=None, car_x=0.0, hill_off=0):
    curve = 0.60*math.sin(player_dist*0.012) + 0.30*math.sin(player_dist*0.0047+1.9)''',
'''def frame(player_dist, speed_ms, cars, hud=True, view_dx=0, off=False,
          dust_seed=0xACE1, blink=True, state='RACE', lap=1, pos=1,
          lap_ms=0, best_ms=0, total_ms=0.0, lap_dist=0.0, cd_step=0, go=False,
          cloud_off=0, banner_kind=0, banner_pos=0, lap_times=(),
          sparks=None, smoke=None, car_x=0.0, hill_off=0,
          curve=None, track_w=1.0):
    # v2e：可显式指定弯道曲率/路宽（弯道预览帧）；默认沿用确定性缓变
    if curve is None:
        curve = 0.60*math.sin(player_dist*0.012) + 0.30*math.sin(player_dist*0.0047+1.9)''')

rep('frame_body',
'''    build_sky(img, cloud_off, hill_off)
    draw_ground(img, curve, view_dx, car_x)
    draw_objects(img, curve, player_dist, False, view_dx, car_x)  # 杆/柱/灌木/护栏（路面之前）
    draw_road(img, curve, view_dx, car_x)                         # 路面在物体之上
    draw_objects(img, curve, player_dist, True, view_dx, car_x)   # 路面横纹（路面之上）
    draw_grass_tex(img, curve, car_x, view_dx, off)
    draw_speed_lines(img, player_dist, kmh)
    draw_cars(img, curve, cars, view_dx, car_x)''',
'''    build_sky(img, cloud_off, hill_off)
    draw_ground(img, curve, view_dx, car_x, track_w)
    draw_objects(img, curve, player_dist, False, view_dx, car_x, track_w)  # 杆/柱/灌木/护栏（路面之前）
    draw_road(img, curve, view_dx, car_x, track_w)                         # 路面在物体之上
    draw_objects(img, curve, player_dist, True, view_dx, car_x, track_w)   # 路面横纹（路面之上）
    draw_grass_tex(img, curve, car_x, view_dx, off, track_w)
    draw_speed_lines(img, player_dist, kmh, gear)
    draw_cars(img, curve, cars, view_dx, car_x, track_w)''')

rep('render_sig',
'''           lap_times=(), sparks=None, smoke=None, car_x=0.0, hill_off=0):
    save_png(frame(player_dist, speed_ms, cars, hud, view_dx, off, dust_seed,
                   blink, state, lap, pos, lap_ms, best_ms, total_ms, lap_dist,
                   cd_step, go, cloud_off, banner_kind, banner_pos, lap_times,
                   sparks, smoke, car_x, hill_off), out_png, scale)''',
'''           lap_times=(), sparks=None, smoke=None, car_x=0.0, hill_off=0,
           curve=None, track_w=1.0):
    save_png(frame(player_dist, speed_ms, cars, hud, view_dx, off, dust_seed,
                   blink, state, lap, pos, lap_ms, best_ms, total_ms, lap_dist,
                   cd_step, go, cloud_off, banner_kind, banner_pos, lap_times,
                   sparks, smoke, car_x, hill_off, curve, track_w), out_png, scale)''')

io.open(P, 'w', encoding='utf-8', newline='').write(s)
print('v2e preview base patch applied, steps=%d, size %d -> %d' % (len(steps), n0, len(s)))
for t in steps: print('  ok', t)
