# -*- coding: utf-8 -*-
"""v2e3 离线模型：AI 相对速度/让道/推挤碰撞，统计 90s 内碰撞与超车次数。
镜像 race_demo.c v2e3 的 race_cars_update()/race_cars_place() 关键逻辑
（玩家恒速 40m/s=144km/h 直行，横向锁定 0 车道，用于验收 A/B/C/D/E）。"""
import random

DT = 1.0 / 30.0
RUN_S = 90.0
PV = 40.0                     # 玩家速度 m/s
CAR_LANES = (-0.62, 0.06, 0.55)
VMAX, ACC = 0.42, 1.10
HIT_DIST, HIT_LANE = 2.40, 0.30
HIT_SPEED_MUL = 0.86
REHIT_MS = 2500.0
COOL_MS = 900.0
BOOST_MS = 1200.0
BOOST_A = 4.0
F = {0: 0.72, 1: 0.87, 2: 0.80}          # careful / aggressive / rubber
SPD_MIN, SPD_MAX = 18.0, 36.0

random.seed(11)
s_dist = 0.0
s_car_x = 0.0
cars = []


def place(i):
    base = s_dist + 250.0 + i * 70.0 + (random.random() * 60.0)
    lane = CAR_LANES[(2 + i) % 3]
    for tries in range(3):
        ok = True
        if abs(lane - s_car_x) < 0.35:
            for j, c in enumerate(cars):
                if j != i and 0.0 < c['dist'] < 60.0 and abs(c['lane'] - s_car_x) < 0.35:
                    ok = False
        for j, c in enumerate(cars):
            if j == i:
                continue
            if abs(c['world'] - base) < 30.0 and abs(c['lane'] - lane) < 0.30:
                ok = False
                break
        if ok:
            break
        lane = CAR_LANES[(i + tries + 1) % 3]
    if abs(lane - s_car_x) < 0.30:
        lane = -0.62 if s_car_x >= 0 else 0.62
    if i <= len(cars):
        pass
    car = {
        'world': base, 'dist': base - s_dist, 'lane': lane, 'lane_tgt': lane,
        'lane_v': 0.0, 'speed': 18.0 + random.random() * 18.0,
        'persona': i % 3, 'kind': 1 if i == 1 else 0,
        'lane_t': random.random() * 2.5 + 2.5,
        'hit_t': -1e9, 'boost': 0.0,
    }
    if len(cars) > i:
        cars[i] = car
    else:
        cars.append(car)


# 与 Race_Init 一致：玩家前方 60/130/200m，persona 0/1/2，i==1 为卡车
for i in range(3):
    lane = CAR_LANES[i]
    lo, hi = ((28.0, 38.0) if lane < -0.30 else ((22.0, 30.0) if lane <= 0.30 else (18.0, 24.0)))
    cars.append({
        'world': 60.0 + i * 70.0, 'dist': 60.0 + i * 70.0, 'lane': lane,
        'lane_tgt': lane, 'lane_v': 0.0, 'speed': (lo + hi) * 0.5,
        'persona': i, 'kind': 1 if i == 1 else 0,
        'lane_t': 1.5 + i * 0.9, 'hit_t': -1e9, 'boost': 0.0,
    })

hits = 0
overtakes = 0
prev_dist = [c['dist'] for c in cars]
prev_hit_n = 0
last_hit_ms = -1e9
hit_log = []
t = 0.0
while t < RUN_S:
    s_dist += PV * DT
    now_ms = t * 1000.0
    for i, c in enumerate(cars):
        # 目标速度：相对玩家
        f = F[c['persona']]
        if c['kind'] == 1:
            f -= 0.08
        v_tgt = PV * f
        v_tgt = max(SPD_MIN, min(SPD_MAX, v_tgt))
        if c['dist'] < 0.0:
            v_tgt = PV * 0.95
        if c['boost'] > 0.0:
            v_tgt += BOOST_A
        v_tgt = min(40.0, v_tgt)
        # 同车道前车 25m / 10m
        gap = 1e9
        for j, c2 in enumerate(cars):
            if j != i and c2['dist'] > c['dist'] and abs(c2['lane'] - c['lane']) < 0.30:
                gap = min(gap, c2['dist'] - c['dist'])
        if gap < 25.0:
            c['lane_tgt'] = -0.62 if c['lane'] >= 0 else 0.62
            if gap < 10.0:
                v_tgt = max(8.0, c['speed'] - 4.0 * DT)
        # C：玩家在后 25m 内且接近 >3m/s -> 让道
        yielding = False
        if 0.0 < c['dist'] < 25.0 and (PV - c['speed']) > 3.0:
            col_l = 1.0 if s_car_x < 0.20 else 0.0
            col_r = 1.0 if s_car_x > -0.20 else 0.0
            for j, c2 in enumerate(cars):
                if j == i:
                    continue
                if abs(c2['dist'] - c['dist']) < 30.0:
                    if abs(c2['lane'] + 0.62) < 0.30:
                        col_l = 0.0
                    if abs(c2['lane'] - 0.62) < 0.30:
                        col_r = 0.0
            if col_l == 0.0 and col_r == 0.0:
                v_tgt = max(8.0, v_tgt - 2.0)
            else:
                c['lane_tgt'] = -0.62 if s_car_x >= 0 else 0.62
                yielding = True
        # 跟车 9m
        for j, c2 in enumerate(cars):
            if j != i and c2['dist'] > c['dist'] and (c2['dist'] - c['dist']) < 9.0 \
                    and abs(c2['lane'] - c['lane']) < 0.25:
                v_tgt = min(v_tgt, c2['speed'])
        adv = max(-4.0 * DT, min(3.0 * DT, v_tgt - c['speed']))
        c['speed'] = max(8.0, c['speed'] + adv)
        # 变道
        if not yielding and now_ms >= c['lane_t']:
            r = int(random.random() * 3)
            if c['persona'] == 1:
                c['lane_tgt'] = CAR_LANES[r]
            elif c['persona'] == 2:
                c['lane_tgt'] = 0.45 if s_car_x > 0.25 else (-0.45 if s_car_x < -0.25 else 0.06)
            else:
                c['lane_tgt'] = 0.62 if c['lane'] >= 0 else -0.62
            c['lane_t'] = now_ms + 2500.0 + random.random() * 2600.0
        dx = c['lane_tgt'] - c['lane']
        v_want = max(-VMAX, min(VMAX, dx * 1.6))
        dv = max(-ACC * DT, min(ACC * DT, v_want - c['lane_v']))
        c['lane_v'] += dv
        c['lane'] = max(-0.70, min(0.70, c['lane'] + c['lane_v'] * DT))
        # 世界里程
        c['world'] += c['speed'] * DT
        c['dist'] = c['world'] - s_dist
        if c['boost'] > 0.0:
            c['boost'] = max(0.0, c['boost'] - DT * 1000.0)
        if c['dist'] < -40.0:
            place(i)
        # 碰撞 A/B
        lane_d = abs(c['lane'] - s_car_x)
        if -1.0 < c['dist'] < HIT_DIST and lane_d < HIT_LANE and \
                (now_ms - c['hit_t']) >= REHIT_MS:
            c['hit_t'] = now_ms
            hits += 1
            remaining = PV * HIT_SPEED_MUL
            PV = max(18.0, remaining)   # 玩家被推挤减速（本模型直接用 PV 减速）
            away = 1.0 if c['lane'] >= s_car_x else -1.0
            c['lane'] = max(-0.70, min(0.70, c['lane'] + away * 0.15))
            c['lane_v'] = away * 0.20
            c['lane_tgt'] = 0.70 if away > 0 else -0.70
            c['boost'] = BOOST_MS
            if c['speed'] < 34.0:
                c['speed'] += 2.0
            if now_ms - last_hit_ms >= COOL_MS:
                last_hit_ms = now_ms
                hit_log.append((round(t, 1), i))
        # 超车统计：AI 从玩家前方 >1m 到身后 <-1m
        if prev_dist[i] > 0.0 and c['dist'] <= 0.0:
            overtakes += 1
        prev_dist[i] = c['dist']
    # 玩家逐渐恢复速度（引擎）
    PV = min(40.0, PV + 9.0 * DT)
    t += DT

print('v2e3 sim %.0fs: hits=%d overtakes=%d final_speed=%.1f m/s' % (RUN_S, hits, overtakes, PV))
print('hit events:', hit_log[:12], '... total', len(hit_log))
assert hits <= 2, 'FAIL collisions %d > 2' % hits
assert overtakes >= 3, 'FAIL overtakes %d < 3' % overtakes
print('PASS: collisions<=2 and overtakes>=3')
