# -*- coding: utf-8 -*-
"""v2e2 preview patch: mirror race_demo.c v2e2 (curve_tab integration,
world-distance stripes, AI 100m visibility + fog, lane speed bands)."""
import io

P = r'E:\6_harness\car-edc\f4-preview\_sim_race_preview.py'
s = io.open(P, encoding='utf-8').read()


def rep(old, new, cnt=1):
    global s
    got = s.count(old)
    assert got == cnt, '[anchor] count=%d expected %d for %r' % (got, cnt, old[:70])
    s = s.replace(old, new)


# ---- 1) curve table + integration helpers (insert after OBJS block) ----
anchor = "        ('seam',0,20.0,2.0),('seam',0,20.0,9.0),('seam',0,20.0,16.0)]\n"
helpers = anchor + r'''
# ==== v2e2：赛道曲率脚本（与 C race_curve_tab_build 同算法） ====
RC_TAB_LEN, RC_OFF_N, RC_MAX_M, RC_PX = 2048, 131, 130.0, 0.023
RC_TAB = [0]*RC_TAB_LEN
RC_OFF = [0.0]*RC_OFF_N
PLAYER_DIST = 0.0

def curve_tab_build():
    seed = 0x2F17
    pos = 0
    while pos < RC_TAB_LEN:
        ln = 80 + seed % 81
        for _ in range(ln):
            if pos < RC_TAB_LEN: RC_TAB[pos] = 0; pos += 1
        seed = (seed * 25173 + 13849) & 0xFFFF
        amp = (0.30, 0.55, 0.85)[seed % 3]
        sign = 1 if (seed & 0x0100) else -1
        hold = 80 + ((seed >> 5) % 41)
        for m in range(40):
            if pos < RC_TAB_LEN: RC_TAB[pos] = int(amp*m/40.0*sign*100.0); pos += 1
        for m in range(hold):
            if pos < RC_TAB_LEN: RC_TAB[pos] = int(amp*sign*100.0); pos += 1
        for m in range(40):
            if pos < RC_TAB_LEN: RC_TAB[pos] = int(amp*(1.0-m/40.0)*sign*100.0); pos += 1
        seed = (seed * 25173 + 13849) & 0xFFFF

def prep_curve(player_dist):
    global PLAYER_DIST
    PLAYER_DIST = player_dist
    slope = 0.0
    xo = 0.0
    base = int(player_dist)
    for i in range(RC_OFF_N):
        k = RC_TAB[(base + i) % RC_TAB_LEN] * 0.01
        slope += k
        xo += slope
        RC_OFF[i] = xo * RC_PX

def race_curve_off(d):
    if d <= 0.0: return 0.0
    if d >= RC_OFF_N - 1: return RC_OFF[RC_OFF_N - 1]
    i = int(d); f = d - i
    return RC_OFF[i]*(1.0-f) + RC_OFF[i+1]*f

def pick_curve_dist(sign, minamp=0.5, run=70):
    for base in range(0, RC_TAB_LEN-run, 3):
        ok = True
        for k in range(0, run, 5):
            v = RC_TAB[(base+k) % RC_TAB_LEN] * 0.01
            if abs(v) < minamp or (v > 0) != (sign > 0):
                ok = False; break
        if ok:
            return float(base)
    return 300.0

curve_tab_build()
'''
rep(anchor, helpers)

# ---- 2) row_params: curve integration + world-distance stripes ----
old_row = '''def row_params(i, curve, view_dx=0, car_x=0.0, track_w=1.0):
    t = i / PERS
    hw = (6.0 + 119.0*t*math.sqrt(t)) * track_w
    # v2e：抖动按距离衰减（地平线不横移）
    center = 160 + int(curve*90.0*(1.0-t)*(1.0-t)) + int(view_dx*(1.0-t)*(1.0-t)) - int(car_x*hw)
    z = 1.0/(t+0.02)
    dash = ((int(z*0.85) & 1) == 0)
    tw = int(t*255)
    grass = mix(P_GRASS_FAR, P_GRASS_NEAR, tw)
    road = mix(P_ROAD_FAR, P_ROAD_NEAR, tw)
    sh = P_SHOULDER_W if (int(z*0.55) & 1) else P_SHOULDER_R'''
new_row = '''def row_params(i, curve=None, view_dx=0, car_x=0.0, track_w=1.0):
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
rep(old_row, new_row)

# ---- 3) objects center: curve integration ----
old_oc = '''        center = 160 + int(curve*90.0*(1.0-t)*(1.0-t)) + int(view_dx*(1.0-t)*(1.0-t)) - int(car_x*hw)'''
new_oc = '''        center = 160 + int(race_curve_off(rel)) + int(view_dx*(1.0-t)*(1.0-t)) - int(car_x*hw)'''
rep(old_oc, new_oc)

# ---- 4) cars: visibility 100m + fog blend + curve integration ----
old_cc = '''        d = max(0.6, d)
        if d > 45.0: continue          # v2e：远车裁剪（避免地平线像素点）'''
new_cc = '''        d = max(0.6, d)
        if d > 100.0: continue         # v2e2：可见距离 100m（配合雾色混入，避免凭空出现）'''
rep(old_cc, new_cc)

old_cx = '''        off = curve*90.0*(1.0-t)*(1.0-t)'''
new_cx = '''        off = race_curve_off(d)'''
rep(old_cx, new_cx)

old_col = '''        wh = h//3 if h >= 6 else 2
        for y in range(max(HORIZON,ytop), min(ROAD_BOTTOM, ybot+1)):
            for x in range(max(0,x0), min(RW,x1+1)):
                c = C_CAR_SHAD if y == ybot else (C_CAR_WIN if y <= ytop+wh else C_CAR_BODY)
                img.p[y][x] = c'''
new_col = '''        wh = h//3 if h >= 6 else 2
        # v2e2：距离雾（40m 起渐混 P_FOG，100m 处接近雾色）
        fade = int(max(0.0, min(235.0, (d-40.0)*3.6)))
        c_shad = mix(C_CAR_SHAD, P_FOG, fade)
        c_win = mix(C_CAR_WIN, P_FOG, fade)
        c_body = mix(C_CAR_BODY, P_FOG, fade)
        c_tail = mix(C_TAIL, P_FOG, fade)
        for y in range(max(HORIZON,ytop), min(ROAD_BOTTOM, ybot+1)):
            for x in range(max(0,x0), min(RW,x1+1)):
                c = c_shad if y == ybot else (c_win if y <= ytop+wh else c_body)
                img.p[y][x] = c'''
rep(old_col, new_col)
rep('if 0 <= x < RW: img.p[y][x] = C_TAIL', 'if 0 <= x < RW: img.p[y][x] = c_tail', 4)

# ---- 5) frame(): build curve integration for this player distance ----
old_fr = '''    kmh = min(999.0, speed_ms*3.6)'''
new_fr = '''    prep_curve(player_dist)
    kmh = min(999.0, speed_ms*3.6)'''
rep(old_fr, new_fr)

# ---- 6) __main__: AI frames incl. 100m far car; curve frames from tab ----
old_ai = '''    ai_a = [{'dist': 13.0, 'lane': -0.58, 'kind': 0}, {'dist': 22.0, 'lane': 0.58, 'kind': 1}, {'dist': 36.0, 'lane': 0.06, 'kind': 0}]
    ai_b = [{'dist': 7.0, 'lane': 0.58, 'kind': 0}, {'dist': 15.0, 'lane': -0.60, 'kind': 0}, {'dist': 28.0, 'lane': 0.06, 'kind': 1}]
    ai_c = [{'dist': 3.4, 'lane': 0.52, 'kind': 1}, {'dist': 8.0, 'lane': -0.58, 'kind': 0}, {'dist': 16.0, 'lane': 0.08, 'kind': 0}]
    render(200.0, 40.0, ai_a, out + '_ai_1.png', scale=2, curve=0.18, track_w=1.02, hill_off=54, cloud_off=96)
    render(200.0, 40.0, ai_b, out + '_ai_2.png', scale=2, curve=0.26, track_w=1.02, hill_off=60, cloud_off=96)
    render(200.0, 40.0, ai_c, out + '_ai_3.png', scale=2, curve=0.30, track_w=1.02, hill_off=66, cloud_off=96)'''
new_ai = '''    ai_a = [{'dist': 92.0, 'lane': 0.06, 'kind': 0}, {'dist': 13.0, 'lane': -0.58, 'kind': 0}, {'dist': 22.0, 'lane': 0.58, 'kind': 1}]
    ai_b = [{'dist': 7.0, 'lane': 0.58, 'kind': 0}, {'dist': 15.0, 'lane': -0.60, 'kind': 0}, {'dist': 28.0, 'lane': 0.06, 'kind': 1}]
    ai_c = [{'dist': 3.4, 'lane': 0.52, 'kind': 1}, {'dist': 8.0, 'lane': -0.58, 'kind': 0}, {'dist': 16.0, 'lane': 0.08, 'kind': 0}]
    render(200.0, 40.0, ai_a, out + '_ai_1.png', scale=2, track_w=1.02, hill_off=54, cloud_off=96)
    render(200.0, 40.0, ai_b, out + '_ai_2.png', scale=2, track_w=1.02, hill_off=60, cloud_off=96)
    render(200.0, 40.0, ai_c, out + '_ai_3.png', scale=2, track_w=1.02, hill_off=66, cloud_off=96)'''
rep(old_ai, new_ai)

old_cv = '''    render(300.0, 42.0, [{'dist': 12.0, 'lane': 0.06, 'kind': 0}, {'dist': 30.0, 'lane': -0.55, 'kind': 1}, {'dist': 58.0, 'lane': 0.45, 'kind': 0}],
           out + '_curve_left.png', scale=2, curve=0.62, track_w=1.05, hill_off=84, cloud_off=140)
    render(300.0, 42.0, [{'dist': 16.0, 'lane': -0.20, 'kind': 0}, {'dist': 35.0, 'lane': 0.52, 'kind': 0}, {'dist': 60.0, 'lane': -0.45, 'kind': 1}],
           out + '_curve_right.png', scale=2, curve=-0.55, track_w=0.93, hill_off=90, cloud_off=140)'''
new_cv = '''    dl = pick_curve_dist(+1, 0.5, 70)
    dr = pick_curve_dist(-1, 0.5, 70)
    render(dl, 42.0, [{'dist': 12.0, 'lane': 0.06, 'kind': 0}, {'dist': 30.0, 'lane': -0.55, 'kind': 1}, {'dist': 58.0, 'lane': 0.45, 'kind': 0}],
           out + '_curve_left.png', scale=2, track_w=1.05, hill_off=84, cloud_off=140)
    render(dr, 42.0, [{'dist': 16.0, 'lane': -0.20, 'kind': 0}, {'dist': 35.0, 'lane': 0.52, 'kind': 0}, {'dist': 60.0, 'lane': -0.45, 'kind': 1}],
           out + '_curve_right.png', scale=2, track_w=0.93, hill_off=90, cloud_off=140)'''
rep(old_cv, new_cv)

io.open(P, 'w', encoding='utf-8', newline='').write(s)
print('v2e2 preview patch applied')
