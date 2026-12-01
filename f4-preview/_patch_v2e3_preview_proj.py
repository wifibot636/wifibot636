# -*- coding: utf-8 -*-
"""v2e3 preview: true pinhole projection (F px*m, eye 1.3m, road half 5.4m),
curve offset in meters projected as F*off/d; objects/cars sized from real dims."""
import io

P = r'E:\6_harness\car-edc\f4-preview\_sim_race_preview.py'
s = io.open(P, encoding='utf-8').read()


def rep(old, new, cnt=1):
    global s
    got = s.count(old)
    assert got == cnt, '[anchor] count=%d expected %d for %r' % (got, cnt, old[:80])
    s = s.replace(old, new)


# ---- 0) projection constants after RC_* ----
rep('RC_TAB_LEN, RC_OFF_N, RC_MAX_M, RC_PX = 2048, 131, 130.0, 0.023\n',
    'RC_TAB_LEN, RC_OFF_N, RC_MAX_M, RC_PX = 2048, 401, 400.0, 0.023\n'
    '# v2e3：真实针孔投影常数（F: px·m 焦距，眼高 1.30m，路半宽 5.40m，车高 1.50m）\n'
    'PROJ_F, EYE_H, ROAD_HALF_M = 200.0, 1.30, 5.40\n')

# ---- 1) prep_curve: integrate in METERS (remove 0.023 px factor) ----
rep('''    slope = 0.0
    xo = 0.0
    base = int(player_dist)
    for i in range(RC_OFF_N):
        k = RC_TAB[(base + i) % RC_TAB_LEN] * 0.01
        slope += k
        xo += slope
        RC_OFF[i] = xo * RC_PX
''',
    '''    slope = 0.0
    xo = 0.0
    base = int(player_dist)
    for i in range(RC_OFF_N):
        k = RC_TAB[(base + i) % RC_TAB_LEN] * 0.01
        slope += k
        xo += slope
        RC_OFF[i] = xo          # v2e3：偏移以米计，投影时再乘 F/d
''')

# ---- 2) row_params: pinhole distance/width/offset ----
old_row = '''def row_params(i, curve=None, view_dx=0, car_x=0.0, track_w=1.0):
    t = i / PERS
    tt = max(t, 0.0015)
    drow = (1.0/tt - 0.90) / 0.60
    if drow > RC_MAX_M: drow = RC_MAX_M
    hw = (6.0 + 119.0*t*math.sqrt(t)) * track_w
    # v2e2：逐行曲率积分（取代全局曲线项）；抖动仍按距离衰减
    center = 160 + int(race_curve_off(drow)) + int(view_dx*(1.0-t)*(1.0-t)) - int(car_x*hw)
    pos = PLAYER_DIST + drow
    # v2e2：条纹按世界距离（路肩 5m 周期、中线 4m 周期 2m 划）
    dash = (int(pos) % 4) < 2
    tw = int(t*255)
    grass = mix(P_GRASS_FAR, P_GRASS_NEAR, tw)
    road = mix(P_ROAD_FAR, P_ROAD_NEAR, tw)
    sh = P_SHOULDER_W if (int(pos/5.0) & 1) else P_SHOULDER_R'''
new_row = '''def row_params(i, curve=None, view_dx=0, car_x=0.0, track_w=1.0):
    t = i / PERS
    dy = max(1.0, i)
    # v2e3：真实针孔——行距离 d = F*eye/dy；路面半宽 = F*half/d
    drow = PROJ_F * EYE_H / dy
    if drow > RC_MAX_M: drow = RC_MAX_M
    hw = PROJ_F * ROAD_HALF_M / drow * track_w
    off_px = PROJ_F * race_curve_off(drow) / drow
    cam_px = PROJ_F * (car_x * ROAD_HALF_M) / drow
    center = 160 + int(off_px) + int(view_dx*(1.0-t)*(1.0-t)) - int(cam_px)
    pos = PLAYER_DIST + drow
    # v2e2：条纹按世界距离（路肩 5m 周期、中线 4m 周期 2m 划）
    dash = (int(pos) % 4) < 2
    tw = int(t*255)
    grass = mix(P_GRASS_FAR, P_GRASS_NEAR, tw)
    road = mix(P_ROAD_FAR, P_ROAD_NEAR, tw)
    sh = P_SHOULDER_W if (int(pos/5.0) & 1) else P_SHOULDER_R'''
rep(old_row, new_row)

# ---- 3) objects: pinhole y/width, real heights ----
old_obj = '''        if rel < 0.35 or rel > 46.0: continue
        t = min(0.95, 1.0/(0.60*rel + 0.90))
        yb = HORIZON + int(PERS*t + 0.5)
        yb = max(HORIZON, min(ROAD_BOTTOM-1, yb))
        hw = (6.0 + 119.0*t*math.sqrt(t)) * track_w
        center = 160 + int(race_curve_off(rel)) + int(view_dx*(1.0-t)*(1.0-t)) - int(car_x*hw)
        sgn = 1 if side else -1
        typ = o[0]'''
new_obj = '''        if rel < 4.4 or rel > 120.0: continue
        # v2e3：针孔投影，尺寸按真实米数
        yb = HORIZON + int(PROJ_F * EYE_H / rel + 0.5)
        yb = max(HORIZON, min(ROAD_BOTTOM-1, yb))
        t = (yb - HORIZON) / PERS
        hw = PROJ_F * ROAD_HALF_M / rel * track_w
        off_px = PROJ_F * race_curve_off(rel) / rel
        center = 160 + int(off_px) + int(view_dx*(1.0-t)*(1.0-t)) - int(car_x*hw)
        sgn = 1 if side else -1
        typ = o[0]'''
rep(old_obj, new_obj)

old_pole = '''        if typ == 'pole':
            xb = center + sgn*int(hw + 8.0 + 10.0*t)
            h = max(4, int(150.0*t + 0.5))
            top = max(yb-h, DYN_TOP)
            w = 1 + int(5.0*t)
            img.rect(xb, top, w, yb-top+1, C_POLE)
            arm_w = min(5, 3 + int(2.4*t))
            img.span(xb-arm_w//2, top+8, arm_w, C_POLE_ARM)'''
new_pole = '''        if typ == 'pole':
            xb = center + sgn*int(hw + PROJ_F*0.6/rel)
            h = max(4, int(PROJ_F*7.5/rel + 0.5))
            top = max(yb-h, DYN_TOP)
            w = max(1, int(PROJ_F*0.22/rel + 0.5))
            img.rect(xb, top, w, yb-top+1, C_POLE)
            arm_w = max(2, int(PROJ_F*1.2/rel + 0.5))
            img.span(xb-arm_w//2, top+max(2, int(PROJ_F*0.9/rel)), arm_w, C_POLE_ARM)'''
rep(old_pole, new_pole)

old_post = '''        elif typ == 'post':
            off = 6 + int(4.0*t)
            xb = center + sgn*int(hw + 4.0 + off)
            h = max(2, min(16, 2 + int(18.0*t)))
            w = 3 if t > 0.28 else (2 if t > 0.15 else 1)
            img.rect(xb, yb-h, w, h+1, C_POST)
            rh = 3 if t > 0.35 else 2'''
new_post = '''        elif typ == 'post':
            xb = center + sgn*int(hw + PROJ_F*0.35/rel)
            h = max(2, int(PROJ_F*0.9/rel + 0.5))
            w = max(1, int(PROJ_F*0.12/rel + 0.5))
            img.rect(xb, yb-h, w, h+1, C_POST)
            rh = max(2, min(4, int(PROJ_F*0.10/rel + 2)))'''
rep(old_post, new_post)

old_bush = '''        elif typ == 'bush':
            xb = center + sgn*int(hw*1.10)
            h = int(16.0*t + 1.0)
            w = int(12.0*t + 2.0)'''
new_bush = '''        elif typ == 'bush':
            xb = center + sgn*int(hw*1.06)
            h = max(2, int(PROJ_F*1.2/rel + 0.5))
            w = max(2, int(PROJ_F*1.7/rel + 0.5))'''
rep(old_bush, new_bush)

old_guard = '''        elif typ == 'guard':
            h = int(8.0*t + 2.0)
            w = int(hw*1.18 + 4.0)
            if side: gx0 = center + int(hw*1.02); gx1 = gx0 + w
            else:    gx1 = center - int(hw*1.02); gx0 = gx1 - w
            rh = 2 if t > 0.30 else 1'''
new_guard = '''        elif typ == 'guard':
            h = max(2, int(PROJ_F*0.75/rel + 0.5))
            w = int(PROJ_F*7.0/rel + 4.0)
            if side: gx0 = center + int(hw*1.02); gx1 = gx0 + w
            else:    gx1 = center - int(hw*1.02); gx0 = gx1 - w
            rh = max(1, int(PROJ_F*0.15/rel + 0.5))'''
rep(old_guard, new_guard)

old_seam = '''            i = max(0, min(ROAD_BOTTOM-HORIZON-1, yb-HORIZON))
            halfw = int(row_params(i, curve, view_dx, car_x, track_w)[1] + 0.5)
            th = 3 if t > 0.35 else (2 if t > 0.18 else 1)'''
new_seam = '''            i = max(0, min(ROAD_BOTTOM-HORIZON-1, yb-HORIZON))
            halfw = int(row_params(i, curve, view_dx, car_x, track_w)[1] + 0.5)
            th = max(1, int(PROJ_F*0.10/rel + 0.5))'''
rep(old_seam, new_seam)

# ---- 4) cars: pinhole projection from real dims ----
old_car_proj = '''        d = max(0.6, d)
        if d > 100.0: continue         # v2e2：可见距离 100m（配合雾色混入，避免凭空出现）
        yc = HORIZON + PERS/(d*0.60+0.90)
        t = max(0.0, min(1.0, (yc-HORIZON)/PERS))
        hw = (6.0 + 119.0*t*math.sqrt(t)) * track_w
        off = race_curve_off(d)
        w = 8.0 + 60.0/(d+1.2)
        if kind == 1: w *= 1.25
        xc = 160.0 + off + lane*hw + int(view_dx*(1.0-t)*(1.0-t)) - car_x*hw
        x0, x1 = int(xc-w*0.5), int(xc+w*0.5)
        ybot = min(ROAD_BOTTOM-1, int(yc)); h = max(3, int(w*0.62))
        if kind == 1: h = max(3, int(h*1.35))'''
new_car_proj = '''        d = max(0.6, d)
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
            ybot = ROAD_BOTTOM - 1'''
rep(old_car_proj, new_car_proj)

io.open(P, 'w', encoding='utf-8', newline='').write(s)
print('v2e3 preview projection patch applied')
