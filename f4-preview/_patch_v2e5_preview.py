# -*- coding: utf-8 -*-
"""v2e5 预览镜像：近场车尺寸 clamp / <3.2m 剔除 / <5.5m 淡出 / <8m 细节"""
import io

P = r'E:\6_harness\car-edc\f4-preview\_sim_race_preview.py'
s = io.open(P, encoding='utf-8', newline='').read()
orig = len(s)

# 1) 常量
s = s.replace(
    'PROJ_F, EYE_H, ROAD_HALF_M = 200.0, 1.30, 5.40',
    'PROJ_F, EYE_H, ROAD_HALF_M = 200.0, 1.30, 5.40\n'
    'V2E5_MAX_W, V2E5_MAX_H = 112.0, 52.0\n'
    'V2E5_NEAR_CULL, V2E5_FADE_M, V2E5_LOD_NEAR = 3.2, 5.5, 8.0',
    1)

# 2) draw_cars 尺寸 clamp + 近剔除 + 淡出 + LOD 细节
old_block = """        d = max(0.6, d)
        if d > 100.0: continue         # v2e2：可见距离 100m（配合雾色混入，避免凭空出现）
        # v2e3：真实针孔——车高 1.5m/卡车 2.6m，车宽 1.8m/卡车 2.5m
        yc = HORIZON + PROJ_F * EYE_H / d
        t = max(0.0, min(1.0, (yc-HORIZON)/PERS))
        hw = PROJ_F * ROAD_HALF_M / d * track_w
        off_px = PROJ_F * race_curve_off(d) / d
        w = PROJ_F * (2.5 if kind == 1 else 1.8) / d
        xc = 160.0 + off_px + lane*hw + int(view_dx*(1.0-t)*(1.0-t)) - car_x*hw
        x0, x1 = int(xc-w*0.5), int(xc+w*0.5)
        h = max(3, int(PROJ_F * (2.60 if kind == 1 else 1.50) / d))
        ybot = int(yc)
        if ybot > ROAD_BOTTOM - 1:
            ybot = ROAD_BOTTOM - 1
        ytop = ybot-h
        if x1 < x0 or (x1-x0+1) < 4: continue
        wh = h//3 if h >= 6 else 2
        # v2e2：距离雾（40m 起渐混 P_FOG，100m 处接近雾色）
        fade = int(max(0.0, min(235.0, (d-40.0)*3.6)))
        c_shad = mix(C_CAR_SHAD, P_FOG, fade)
        c_win = mix(C_CAR_WIN, P_FOG, fade)
        c_body = mix(C_CAR_BODY, P_FOG, fade)
        c_tail = mix(C_TAIL, P_FOG, fade)
        for y in range(max(HORIZON,ytop), min(ROAD_BOTTOM, ybot+1)):
            for x in range(max(0,x0), min(RW,x1+1)):
                c = c_shad if y == ybot else (c_win if y <= ytop+wh else c_body)
                img.p[y][x] = c
"""
new_block = """        d = max(0.6, d)
        if d > 100.0: continue         # v2e2：可见距离 100m（配合雾色混入，避免凭空出现）
        if d < V2E5_NEAR_CULL: continue  # v2e5：贴脸不画
        # v2e3：真实针孔——车高 1.5m/卡车 2.6m，车宽 1.8m/卡车 2.5m
        yc = HORIZON + PROJ_F * EYE_H / d
        t = max(0.0, min(1.0, (yc-HORIZON)/PERS))
        hw = PROJ_F * ROAD_HALF_M / d * track_w
        off_px = PROJ_F * race_curve_off(d) / d
        w = min(V2E5_MAX_W, PROJ_F * (2.5 if kind == 1 else 1.8) / d)   # v2e5 上限
        xc = 160.0 + off_px + lane*hw + int(view_dx*(1.0-t)*(1.0-t)) - car_x*hw
        x0, x1 = int(xc-w*0.5), int(xc+w*0.5)
        h = max(3, min(int(V2E5_MAX_H), int(PROJ_F * (2.60 if kind == 1 else 1.50) / d)))
        ybot = int(yc)
        if ybot > ROAD_BOTTOM - 1:
            ybot = ROAD_BOTTOM - 1
        ytop = max(HORIZON, ybot-h)
        if x1 < x0 or (x1-x0+1) < 4: continue
        wh = h//3 if h >= 6 else 2
        # v2e2：距离雾；v2e5：<5.5m 与路面色淡出
        fade = int(max(0.0, min(235.0, (d-40.0)*3.6)))
        nf = int(max(0.0, min(200.0, (V2E5_FADE_M-d)*120.0)))
        road_c = RGB565(0x33333B)
        c_shad = mix(mix(C_CAR_SHAD, P_FOG, fade), road_c, nf)
        c_win = mix(mix(C_CAR_WIN, P_FOG, fade), road_c, nf)
        c_body = mix(mix(C_CAR_BODY, P_FOG, fade), road_c, nf)
        c_tail = mix(mix(C_TAIL, P_FOG, fade), road_c, nf//2)
        if d < V2E5_LOD_NEAR: c_tail = C_TAIL
        for y in range(max(HORIZON,ytop), min(ROAD_BOTTOM, ybot+1)):
            for x in range(max(0,x0), min(RW,x1+1)):
                c = c_shad if y == ybot else (c_win if y <= ytop+wh else c_body)
                img.p[y][x] = c
        # v2e5：<8m 车顶高光 + 保险杠
        if d < V2E5_LOD_NEAR and h >= 14 and (x1-x0) >= 15:
            hi = mix(C_CAR_WIN, RGB565(0xFFFFFF), 70)
            bmp = mix(RGB565(0x0C0D10), RGB565(0x555B66), 60)
            for x in range(max(0,x0+1), min(RW,x1)):
                img.p[ytop][x] = hi
            yy = ybot-1
            if yy > ytop:
                for x in range(max(0,x0), min(RW,x1+1)):
                    img.p[yy][x] = bmp
"""
assert s.count(old_block) == 1, s.count(old_block)
s = s.replace(old_block, new_block)

io.open(P, 'w', encoding='utf-8', newline='').write(s)
print('v2e5 preview patch ok: %d -> %d' % (orig, len(s)))
