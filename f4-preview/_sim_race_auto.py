# -*- coding: utf-8 -*-
"""task-20 / v1c 离线镜像：auto drive + takeover 状态机验证（m/s、度、秒）。
镜像 race_demo.c 的 race_update() 纵向/横向物理与 race_auto_update()，用于调 P 增益与确认轨迹不冲出路面。"""
import math

DT = 0.03
ACC = 9.0
BRK = 14.0
SLEW = 144.0
VMAX = 55.0
HALF_LIMIT = 1.55
AUTO_VMIN = 25.0
AUTO_VMAX = 55.0
TAKEOVER_IDLE_S = 5.0
ENC_IDLE_S = 3.0


def clamp(v, lo, hi):
    return lo if v < lo else (hi if v > hi else v)


class Race:
    def __init__(self, gain):
        self.gain = gain
        self.v = 0.0
        self.x = 0.0
        self.dist = 0.0
        self.curve = 0.0
        self.steer_s = 0.0
        self.auto = True
        self.auto_thr = False
        self.input_t = -1000.0
        self.enc_t = -1000.0
        self.last_steps = 0
        self.steps = 0
        self.enc_moved = False

    def auto_update(self, now, thr_held, brk_held):
        inp = thr_held or brk_held
        if self.steps != self.last_steps:
            self.last_steps = self.steps
            self.enc_t = now
        if now - self.enc_t < ENC_IDLE_S:
            inp = True
        if inp:
            self.input_t = now
        if inp and self.auto:
            self.auto = False
            log = "[RACE] takeover manual"
        elif (not self.auto) and (now - self.input_t >= TAKEOVER_IDLE_S):
            self.auto = True
            log = "[RACE] takeover auto"
        else:
            log = None
        return log

    def step(self, dt, thr_held, brk_held):
        now = self.t
        log = self.auto_update(now, thr_held, brk_held)
        if self.auto:
            v_tgt = clamp((150.0 - 70.0 * abs(self.curve)) / 3.6, AUTO_VMIN, AUTO_VMAX)
            if self.v < v_tgt:
                self.auto_thr = True
            elif self.v > v_tgt + 3.0 / 3.6:
                self.auto_thr = False
            thr = self.auto_thr
            brk = self.v > v_tgt + 10.0 / 3.6
            x_tgt = -self.curve * 0.9
            st = clamp((x_tgt - self.x) * self.gain, -180.0, 180.0)
            tgt = st
        else:
            thr, brk = thr_held, brk_held
            tgt = self.steps * 12.0
        d = clamp(tgt - self.steer_s, -SLEW * dt, SLEW * dt)
        self.steer_s += d
        acc = 0.0
        if thr:
            acc += ACC
        if brk:
            acc -= BRK
        acc -= 0.5 + 0.0035 * self.v * self.v * (0.55 if thr else 1.0)
        self.v = clamp(self.v + acc * dt, 0.0, VMAX)
        self.x += (self.steer_s / 180.0) * (self.v / 18.0) * 1.10 * dt
        self.x -= self.curve * (self.v / 45.0) * 0.55 * dt
        self.x = clamp(self.x, -HALF_LIMIT, HALF_LIMIT)
        if abs(self.x) > 1.0:
            self.v = max(0.0, self.v - 3.5 * dt)
        self.dist += self.v * dt
        self.curve = 0.60 * math.sin(self.dist * 0.012) + 0.30 * math.sin(self.dist * 0.0047 + 1.9)
        return thr, brk, log

    def run(self, secs, inputs=None, step_report=10):
        self.t = 0.0
        xs, vs, cs = [], [], []
        logs = []
        events = inputs or {}
        i = 0
        while self.t < secs:
            thr_hold, brk_hold = events.get(round(self.t / DT), (False, False))
            if thr_hold and not self.enc_moved:
                self.steps = min(15, self.steps + 1)   # 只动 1 格
                self.enc_moved = True
            thr, brk, log = self.step(DT, thr_hold, brk_hold)
            if log:
                logs.append((self.t, log))
            xs.append(self.x)
            vs.append(self.v)
            cs.append(abs(self.curve))
            if step_report and i % int(step_report / DT) == 0:
                print("t=%5.1fs v=%5.1f km/h x=%+.2f curve=%+.2f auto=%d" %
                      (self.t, self.v * 3.6, self.x, self.curve, 1 if self.auto else 0))
            self.t += DT
            i += 1
        print("--- summary ---")
        print("  speed  min/max = %.1f / %.1f km/h" % (min(vs) * 3.6, max(vs) * 3.6))
        print("  x      min/max = %+.2f / %+.2f (limit %.2f)" % (min(xs), max(xs), HALF_LIMIT))
        print("  |x|>1.0 frames = %d / %d" % (sum(1 for v in xs if abs(v) > 1.0), len(xs)))
        print("  max |curve| = %.2f" % max(cs))
        for t, log in logs:
            print("  takeover: t=%.1fs %s" % (t, log))


def run_case(name, gain, secs=90.0, takeover=None):
    print("=" * 60)
    print("%s (gain=%.0f)" % (name, gain))
    r = Race(gain)
    r.run(secs, takeover)


if __name__ == "__main__":
    import sys
    gain = float(sys.argv[1]) if len(sys.argv) > 1 else 150.0
    # 1) 纯 auto 90s：是否稳在目标车速、不冲出路面
    run_case("auto 90s", gain)
    # 2) 手动接管测试：t=20..23s 按住油门 + 编码器动一格，然后松开；看 manual→auto 5s 回切
    ev = {}
    for k in range(int(20.0 / DT), int(23.0 / DT)):
        ev[k] = (True, False)
    run_case("auto->manual(t=20..23s thr)->auto", gain, secs=40.0, takeover=ev)
