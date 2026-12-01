# -*- coding: utf-8 -*-
"""v2e4 离线回归：绝对里程名次 / 3 圈圈速一致性 / 90s 碰撞&超车

镜像 race_demo.c v2e4 的关键逻辑：
  - AI world 单调递增；dist = world - player_abs
  - 速度 = clamp(f×玩家速度, 18, 42)，卡车 -0.03；落后 >120m 提速到 玩家+3（≤42）
  - 落后 >1500m 才被套圈（放回前方 300m，lapped=1，不参与名次/超车）
  - 名次 = 1 + #(未套圈 AI 的 world > 玩家绝对里程)；双向超车计数
  - 圈速：每 1500m 记一次；total == L1+L2+L3（±20ms）
"""
import math

DT = 1.0 / 30.0
PV_MAX = 40.0
LAP_M = 1500.0
LAPS = 3
RACE_M = LAP_M * LAPS
F = {0: 0.92, 1: 0.94, 2: 0.96}
LANES = (-0.62, 0.06, 0.55)


class AI:
    def __init__(self, i, world):
        self.i = i
        self.world = world
        self.dist = world
        self.lane = LANES[i]
        self.lane_tgt = self.lane
        self.speed = 30.0
        self.lapped = False
        self.laps = 0
        self.hit_t = -1e9


def run_three_laps(verbose=True):
    pv = 0.0
    s_dist = 0.0
    ai = [AI(i, 45.0 + 40.0 * i) for i in range(3)]
    prev_ahead = [ai[i].world > s_dist for i in range(3)]
    laps_ms = []
    total_ms = None
    collisions = 0
    pass_n = 0
    pass_by = 0
    pos_hist = []
    t_ms = 0.0
    last_hit = -1e9

    while s_dist < RACE_M + 1e-6:
        pv += min(9.0 * DT, max(-14.0 * DT, PV_MAX - pv)) if pv < PV_MAX else 0.0
        if pv > PV_MAX:
            pv = PV_MAX
        t_ms += DT * 1000.0
        s_dist += pv * DT

        for c in ai:
            c.dist = c.world - s_dist
            if c.lapped:
                v_tgt = pv * 0.97
            else:
                f = F[c.i] - (0.03 if c.i == 1 else 0.0)
                v_tgt = max(18.0, min(42.0, pv * f))
                if c.dist < -120.0:
                    v_tgt = min(42.0, pv + 3.0)
            c.speed += max(-4.0 * DT, min(3.0 * DT, v_tgt - c.speed))
            c.world += c.speed * DT

            # 让道（玩家 25m 内接近）——简化：向外侧变道
            if (not c.lapped) and 0.0 < c.dist < 25.0 and (pv - c.speed) > 3.0:
                c.lane_tgt = -0.62 if c.lane < 0 else 0.62
            d = max(-0.42 * DT, min(0.42 * DT, (c.lane_tgt - c.lane) * 1.6 - 0.0))
            c.lane = max(-0.70, min(0.70, c.lane + d))

            # 碰撞（真实车身：dist∈(-1,2.4)、|lane_d|<0.30、同车 2.5s 免疫）
            if (not c.lapped) and -1.0 < c.dist < 2.4 and abs(c.lane - 0.0) < 0.30:
                if (t_ms - c.hit_t) >= 2500.0 and (t_ms - last_hit) >= 900.0:
                    collisions += 1
                    last_hit = t_ms
                    c.hit_t = t_ms
                    pv *= 0.86

            # 被套圈（正常不应发生）
            if (not c.lapped) and c.dist < -1500.0:
                c.lapped = True
                c.laps += 1
                c.world = s_dist + 300.0
                c.dist = c.world - s_dist

        # 名次 / 双向超车
        pos = 1
        for c in ai:
            ahead = (not c.lapped) and (c.world > s_dist)
            if prev_ahead[c.i] and not ahead:
                pass_n += 1
            elif (not prev_ahead[c.i]) and ahead:
                pass_by += 1
            prev_ahead[c.i] = ahead
            if ahead:
                pos += 1

        # 圈速（跨线记录）
        while len(laps_ms) < LAPS and s_dist >= (len(laps_ms) + 1) * LAP_M:
            laps_ms.append(t_ms)
        if len(laps_ms) >= LAPS:
            total_ms = t_ms
            break
        pos_hist.append(pos)

    lap_times = []
    prev = 0.0
    for x in laps_ms:
        lap_times.append(int(round(x - prev)))
        prev = x
    total = int(round(total_ms))
    lap_sum = sum(lap_times)

    if verbose:
        print('three-lap: L1=%dms L2=%dms L3=%dms sum=%d total=%d diff=%d' % (
            lap_times[0], lap_times[1], lap_times[2], lap_sum, total, total - lap_sum))
        print('collisions=%d overtakes=%d passed_by=%d pos_changes=%d laps_ai=%s' % (
            collisions, pass_n, pass_by,
            sum(1 for a, b in zip(pos_hist, pos_hist[1:]) if a != b),
            [c.laps for c in ai]))
        print('lapped_ai=%d' % sum(1 for c in ai if c.lapped))
    assert abs(total - lap_sum) <= 20, 'TOTAL != SUM(laps)'
    assert collisions <= 2, 'collisions %d > 2' % collisions
    assert pass_n >= 3, 'overtakes %d < 3' % pass_n
    return lap_times, total, collisions, pass_n


def run_90s():
    pv = PV_MAX
    s_dist = 0.0
    ai = [AI(i, 45.0 + 40.0 * i) for i in range(3)]
    prev_ahead = [True, True, True]
    collisions = pass_n = pass_by = 0
    t = 0.0
    last_hit = -1e9
    while t < 90.0:
        t += DT
        s_dist += pv * DT
        for c in ai:
            c.dist = c.world - s_dist
            if c.lapped:
                v_tgt = pv * 0.97
            else:
                f = F[c.i] - (0.03 if c.i == 1 else 0.0)
                v_tgt = max(18.0, min(42.0, pv * f))
                if c.dist < -120.0:
                    v_tgt = min(42.0, pv + 3.0)
            c.speed += max(-4.0 * DT, min(3.0 * DT, v_tgt - c.speed))
            c.world += c.speed * DT
            if (not c.lapped) and 0.0 < c.dist < 25.0 and (pv - c.speed) > 3.0:
                c.lane_tgt = -0.62 if c.lane < 0 else 0.62
            c.lane = max(-0.70, min(0.70, c.lane + max(-0.42 * DT, min(0.42 * DT, (c.lane_tgt - c.lane) * 1.6))))
            if (not c.lapped) and -1.0 < c.dist < 2.4 and abs(c.lane) < 0.30:
                if (t * 1000.0 - c.hit_t) >= 2500.0 and (t * 1000.0 - last_hit) >= 900.0:
                    collisions += 1
                    last_hit = t * 1000.0
                    c.hit_t = t * 1000.0
                    pv *= 0.86
            if (not c.lapped) and c.dist < -1500.0:
                c.lapped = True
                c.laps += 1
                c.world = s_dist + 300.0
                c.dist = c.world - s_dist
        for c in ai:
            ahead = (not c.lapped) and (c.world > s_dist)
            if prev_ahead[c.i] and not ahead:
                pass_n += 1
            elif (not prev_ahead[c.i]) and ahead:
                pass_by += 1
            prev_ahead[c.i] = ahead
    print('90s: collisions=%d overtakes=%d passed_by=%d lapped=%d spd=%.1f' % (
        collisions, pass_n, pass_by, sum(1 for c in ai if c.lapped), pv))
    return collisions, pass_n


if __name__ == '__main__':
    laps, total, col, ot = run_three_laps()
    c90, o90 = run_90s()
    assert c90 <= 2 and o90 >= 3, '90s regression failed'
    print('PASS: three-lap timing consistent; 90s collisions<=2 & overtakes>=3')
