# -*- coding: utf-8 -*-
"""v2d 诊断仿真：复刻 race_update 横向/出界逻辑，验证"打不回来"的根因。
场景：用户日志 enc=-6..-14（steer -48..-112）、spd 60-140、off 1->6、每 2s 一次 offpen。
"""
import math

FS = 30.0
DT = 1.0 / FS
STEP_DEG = 8.0
SLEW = 240.0
HALF = 1.55
RECOIL_X = 1.20
RECOIL_V = 0.60
WALL_ASSIST_MS = 300.0
WALL_COOL = 0.5
WALL_LOW_KMH = 25.0
OFF_LIMIT = 2.0
OFF_MAX_MS = 30.0
OFF_DRAG = 4.5
OFF_GRIP = 0.55
OFF_PEN_MUL = 0.85
OFF_PULL_MS = 0.8
PULL_MIN, PULL_MAX = 0.60, 0.90
RECOVER_X = 0.95
RECOVER_MS = 0.5
HISPD_KMH, HISPD_GAIN = 120.0, 0.60


class Car:
    def __init__(self, gear_kmh=110.0, enc=0):
        self.kmh = gear_kmh
        self.x = 0.0
        self.steer_s = 0.0
        self.steer_target = enc * STEP_DEG
        self.dist = 0.0
        self.lat_v = 0.0
        self.off = 0
        self.off_t0 = 0.0
        self.off_ms = 0.0
        self.off_n = 0
        self.off_pen_done = 0
        self.off_pen_n = 0
        self.recover_ms = 0.0
        self.pen_pull_ms = 0.0
        self.wall_assist_ms = 0.0
        self.wall_last = -10.0
        self.wall_n = 0
        self.t = 0.0
        self.log = []

    def curve(self):
        return 0.6*math.sin(self.dist*0.012) + 0.3*math.sin(self.dist*0.0047+1.9)

    def step(self):
        self.t += DT
        # 转向平滑
        d = self.steer_target - self.steer_s
        md = SLEW * DT
        if d > md: d = md
        elif d < -md: d = -md
        self.steer_s += d
        v = self.kmh / 3.6
        # 横向
        gain = HISPD_GAIN if self.kmh > HISPD_KMH else 1.0
        lat = (self.steer_s/180.0)*(v/18.0)*1.10*gain*((OFF_GRIP if self.off else 1.0))
        lat -= self.curve()*(v/45.0)*0.55
        self.lat_v = lat
        self.x += lat*DT
        if abs(self.x) > HALF:
            self.x = HALF if self.x > 0 else -HALF
        # 护栏
        if abs(self.x) >= HALF-0.001:
            side = 1 if self.x > 0 else -1
            moving_out = (side > 0 and self.lat_v > 0.02) or (side < 0 and self.lat_v < -0.02)
            if self.kmh < WALL_LOW_KMH:
                self.x = side*(HALF-0.04); self.kmh *= 0.995
                self.wall_assist_ms = WALL_ASSIST_MS
            elif moving_out and (self.t - self.wall_last) >= WALL_COOL:
                self.wall_last = self.t
                self.wall_n += 1
                self.kmh *= 0.72
                self.x = side*RECOIL_X
                self.lat_v = -side*RECOIL_V
                self.wall_assist_ms = WALL_ASSIST_MS
                self.log.append((round(self.t, 2), 'wall', round(self.x, 2), round(self.kmh)))
        if self.wall_assist_ms > 0:
            wd = min(DT*1000.0, self.wall_assist_ms); self.wall_assist_ms -= wd
            self.x -= (1 if self.x > 0 else -1)*0.8*DT
        # 出界
        if abs(self.x) > 1.0:
            if self.off == 0:
                self.off = 1; self.off_t0 = self.t
                self.off_pen_done = 0; self.recover_ms = 0.0
                self.off_n += 1
            self.off_ms = self.t - self.off_t0
            # 草地阻力/限速（简化：阻力减速并限 30m/s，与代码一致）
            v -= OFF_DRAG*DT
            if v > OFF_MAX_MS: v = OFF_MAX_MS
            self.kmh = v*3.6
            if self.off_ms > OFF_LIMIT and self.off_pen_done == 0:
                self.off_pen_done = 1
                self.off_pen_n += 1
                self.kmh *= OFF_PEN_MUL
                self.pen_pull_ms = OFF_PULL_MS
                self.log.append((round(self.t, 2), 'offpen', round(self.x, 2),
                                 round(self.kmh), self.off_n, self.off_pen_n))
            pull = PULL_MIN + (PULL_MAX-PULL_MIN)*(1.0 if v > 50 else v/50.0)
            self.x -= (1 if self.x > 0 else -1)*pull*DT
        else:
            if abs(self.x) < RECOVER_X:
                self.recover_ms += DT
            else:
                self.recover_ms = 0.0
            if self.recover_ms >= RECOVER_MS:
                self.off = 0; self.off_ms = 0; self.off_pen_done = 0
                self.recover_ms = 0.0
        if self.pen_pull_ms > 0:
            pd = min(DT*1000.0, self.pen_pull_ms); self.pen_pull_ms -= pd
            self.x += (1 if self.x < 0 else -1)*0.9*DT
        self.dist += v*DT


def run(name, script, seconds=40.0):
    c = Car(script[0][0], script[0][1])
    idx = 0
    n_offpen = 0
    while c.t < seconds:
        if idx < len(script)-1 and c.t >= script[idx+1][2]:
            idx += 1
            c.kmh = script[idx][0]
            c.steer_target = script[idx][1]*STEP_DEG
        c.step()
    print('== %s ==' % name)
    print('  final t=%.1f kmh=%.0f x=%.2f off=%d offn=%d offpen=%d walln=%d'
          % (c.t, c.kmh, c.x, c.off, c.off_n, c.off_pen_n, c.wall_n))
    for e in c.log[:14]:
        print('   ', e)
    print('   total events:', len(c.log))
    return c


# 场景1：用户日志模式——保持左打满（enc -6..-14），速度 110 左右
run('S1 左打满 -8格, 110km/h, 40s', [(110, -8, 0.0)])
# 场景2：左打满后回正（-8 -> 0），看能否回来
run('S2 左打满 5s 后回正, 110km/h', [(110, -8, 0.0), (110, 0, 5.0)])
# 场景3：左打满后反向修正（-8 -> +4），看恢复时间
run('S3 左打满 5s 后右修正 +4, 110km/h', [(110, -8, 0.0), (110, 4, 5.0)])
# 场景4：高速 140 左打满 -14 格
run('S4 -14格(steer -112), 140km/h, 40s', [(140, -14, 0.0)])
# 场景5：高速 140 左打满后回正
run('S5 -14格 5s 后回正, 140km/h', [(140, -14, 0.0), (140, 0, 5.0)])
