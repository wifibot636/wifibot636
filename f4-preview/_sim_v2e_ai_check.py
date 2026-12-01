# -*- coding: utf-8 -*-
# v2e AI 模型离线核对：世界里程/相对速度/回收/平滑变道/跟车
import math, random

DT = 1.0/30.0
VMAX = 0.42
ACC = 1.10
LANES = (-0.62, 0.06, 0.55)
PERSONA = (0, 1, 2)


def rnd():
    return random.getrandbits(16)


def place(i, s_dist, s_car_x, cars):
    base = s_dist + 250.0 + i*70.0 + (rnd() % 60)
    lane = LANES[rnd() % 3]
    for t in range(3):
        ok = True
        for j in range(3):
            if j == i:
                continue
            if abs(cars[j]['world'] - base) < 25 and abs(cars[j]['lane'] - lane) < 0.30:
                ok = False
                break
        if abs(base - s_dist) < 30 and abs(lane - s_car_x) < 0.45:
            ok = False
        if ok:
            break
        lane = LANES[(rnd() + t + 1) % 3]
    kind = 1 if i == 1 else 0
    f = (0.86, 0.98, 0.94)[PERSONA[i]]
    if kind:
        f *= 0.88
    f *= 0.95 + (rnd() % 11)*0.01
    v = max(10.0, min(36.0, 0.0*f))
    return dict(world=base, lane=lane, lane_tgt=lane, lane_v=0.0, speed=v,
                kind=kind, lane_t=1.5 + i*0.9)


def cars_update(speed_ms, s_dist, s_car_x, cars, t):
    pv = speed_ms
    max_dlane = 0.0
    recycles = 0
    for i in range(3):
        c = cars[i]
        f = (0.86, 0.98, 0.94)[PERSONA[i]]
        if c['kind']:
            f *= 0.88
        v_tgt = max(10.0, min(36.0, pv*f))
        adv = v_tgt - c['speed']
        adv = max(-4.0*DT, min(3.0*DT, adv))
        c['speed'] += adv
        if t >= c['lane_t']:
            r = rnd() % 3
            if PERSONA[i] == 1:
                c['lane_tgt'] = LANES[r]
            elif PERSONA[i] == 2:
                c['lane_tgt'] = 0.45 if s_car_x > 0.25 else (-0.45 if s_car_x < -0.25 else 0.06)
            else:
                c['lane_tgt'] = 0.62 if c['lane'] >= 0 else -0.62
            c['lane_t'] = t + 2.5 + (rnd() % 2600)/1000.0
        dx = c['lane_tgt'] - c['lane']
        v_want = max(-VMAX, min(VMAX, dx*1.6))
        dv = max(-ACC*DT, min(ACC*DT, v_want - c['lane_v']))
        c['lane_v'] += dv
        old = c['lane']
        c['lane'] += c['lane_v']*DT
        c['lane'] = max(-0.70, min(0.70, c['lane']))
        max_dlane = max(max_dlane, abs(c['lane']-old))
        c['world'] += c['speed']*DT
        c['dist'] = c['world'] - s_dist
        if c['dist'] < -40.0:
            cars[i] = place(i, s_dist, s_car_x, cars)
            cars[i]['dist'] = cars[i]['world'] - s_dist
            recycles += 1
    return max_dlane, recycles


random.seed(7)
s_dist = 0.0
speed = 40.0
s_car_x = 0.0
cars = [place(i, 0.0, 0.0, [dict(world=-999, lane=9), dict(world=-999, lane=9), dict(world=-999, lane=9)]) for i in range(3)]
for _c in cars:
    _c['dist'] = _c['world'] - s_dist
max_dlane = 0.0
min_dist = 1e9
max_dist = -1e9
recycles = 0
total_m = 0.0
worst_jump = 0.0
prev_dist = [c['dist'] for c in cars]
for k in range(int(90/DT)):
    s_dist += speed*DT
    total_m += speed*DT
    d, rc = cars_update(speed, s_dist, s_car_x, cars, k*DT)
    max_dlane = max(max_dlane, d)
    recycles += rc
    for i, c in enumerate(cars):
        if c.get('dist', -1) > 0.6:
            min_dist = min(min_dist, c['dist'])
            max_dist = max(max_dist, c['dist'])
        jump = abs(c['dist'] - prev_dist[i])
        if jump > 0.5:  # 回收时允许大跳（发生在玩家身后 40m，不可见）
            worst_jump = max(worst_jump, jump)
        prev_dist[i] = c['dist']
print('90s @144km/h: recycles=%d dist(visible) min=%.1f max=%.1f max_dlane/dtv=%.4f (VMAX*dt=%.4f) worst_jump=%.1f' % (
    recycles, min_dist, max_dist, max_dlane, VMAX*DT, worst_jump))
