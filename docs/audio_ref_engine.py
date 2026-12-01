#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""F411 声浪引擎 - Python 参考实现（Q24 系数 / Q23 状态定点 + float 对照）

把 PC 端 gen_engine_demo.py（44.1kHz、排气 IR 卷积）压缩成 STM32F411 可实时跑
的 32kHz/16bit 单声道合成器，给出可上板比对的 wav 与频谱自检。

[关键实测结论]
1) 7 个并联谐振器替代 0.18s 排气 IR 时，定点精度必须够：
   - 系数 Q15 + 状态 Q15（教科书 int16 biquad）：55Hz 模态 IR 等价 SNR 仅 ~3dB，不可用。
     （a1 量化 1 LSB 在 55Hz 约等于 6.5% 频率误差；15bit 状态量化等效阻尼
       使 30ms 衰减的模态在 100 样本后幅度掉 6%）
   - 系数 Q24 + 状态 Q23（int32 系数 + int32 状态 + 64bit 累加）：SNR ~53dB
   - 系数 Q30 + 状态 Q27：SNR ~77dB（M4 上同用 SMLAL，成本几乎不变）
2) chuff（排气气流噪声）不能直接灌进谐振器 bank：55Hz 高 Q 模态会把宽带噪声
   放大 ~20dB，输出顶满、削波。正确做法是 chuff 走独立 250~2200Hz 带通后直混。
3) 输出峰值按 PC demo 标定为 -1.3dBFS (0.86)，idle RMS ~0.09、pull RMS ~0.38。

[定点约定（与 C 一一对应）]
  系数 Q24，状态 Q23（1.0 = 2^23）。每样本：
      acc = b1*x1 - a1*y1 - a2*y2          # int64；M4: 3 x SMLAL
      y   = acc >> 24                       # Q23，int32
      out = sat16(y >> 8)                   # Q15 给混音
  混音/非线性/事件层走 FPU float32。
  亮度 LP 用两路交叉淡化（demo 同款）；C 侧可换单 LP 插值（见 audio-port-plan.md 3.3）。

运行：python audio_ref_engine.py
产出：audio_ref_out.wav / audio_ref_out_20mm.wav / audio_ref_report.txt
"""
import math
import os
import time
import wave

import numpy as np
from scipy.signal import butter, sosfilt, iirpeak, lfilter

# ----------------------------------------------------------------------------
# 参数（与 C 侧 #define 一一对应）
# ----------------------------------------------------------------------------
FS = 32000
BLK = 256                 # DMA 半缓冲帧数 -> 控制更新率 125Hz
DUR = 10.0
CYL = 4                   # 4 缸：每转 2 次点火 -> f_fire = rpm/30
PULSES_PER_REV = CYL / 2.0
HERE = os.path.dirname(os.path.abspath(__file__))

QS_COEF = 24
QS_STATE = 23
Q16 = 32768
QCOEF = 1 << QS_COEF
QSTATE = 1 << QS_STATE

IR_MODES = [              # 与 gen_engine_demo.py 完全一致的 7 个衰减模态
    (55.0, 0.030, 1.00),
    (110.0, 0.026, 0.90),
    (220.0, 0.020, 0.75),
    (440.0, 0.014, 0.55),
    (880.0, 0.009, 0.38),
    (1500.0, 0.006, 0.22),
    (2500.0, 0.004, 0.12),
]
CHUFF_LO, CHUFF_HI = 250.0, 2200.0
CHUFF_TAU = 0.010
CHUFF_AMP = 0.45

IGN_IN = 0.12             # 点火脉冲输入增益（bank 的 b1 未归一，需此标定）
TARGET_PEAK = 0.86        # -1.3 dBFS，与 PC demo 一致
TANH_K = 1.35
TANH_NORM = 1.0 / 0.874

RPM_PTS = [(0.00, 0), (0.12, 160), (0.30, 780), (0.55, 860), (2.60, 860),
           (3.00, 1100), (3.60, 2500), (4.20, 3300), (4.70, 2600),
           (5.20, 3800), (5.70, 5600), (6.00, 6000), (6.60, 6200),
           (6.95, 6100), (7.05, 900), (8.00, 880), (9.20, 880), (9.60, 320),
           (9.85, 0), (10.0, 0)]
THR_PTS = [(0.00, 0), (0.12, 0.02), (0.30, 0.03), (0.55, 0.02), (2.60, 0.02),
           (3.00, 0.15), (3.60, 0.45), (4.20, 0.55), (4.70, 0.25),
           (5.20, 0.60), (5.70, 0.80), (6.00, 0.86), (6.60, 0.86),
           (6.95, 0.05), (7.05, 0.0), (8.00, 0.02), (9.20, 0.02),
           (9.60, 0.02), (9.85, 0), (10.0, 0)]
SEGS = {"idle": (2.00, 3.00), "mid": (4.30, 5.10),
        "pull": (5.90, 6.80), "high": (6.55, 6.85)}
# 说明：6.88~7.05 是断油掉转速 + 回火 pop 的非周期段，基频判据无意义，
#      只用 peak/RMS 看（见 audio-port-plan.md 2.3 限转/断油说明）。


# ----------------------------------------------------------------------------
# 定点工具
# ----------------------------------------------------------------------------
def qcoef(x):
    return int(round(x * QCOEF))


def qstate(x):
    return int(round(x * QSTATE))


def sat16(v):
    return 32767 if v > 32767 else (-32768 if v < -32768 else v)


# ----------------------------------------------------------------------------
# 定点滤波器（Q24 系数 / Q23 状态 / 64bit 累加）
# ----------------------------------------------------------------------------
class ModeFix:
    """并联谐振器 y[n]=b1*x[n-1]-a1*y[n-1]-a2*y[n-2]；3 乘加/样本"""

    __slots__ = ("b1", "a1", "a2", "x1", "y1", "y2")

    def __init__(self, b1, a1, a2):
        self.b1 = qcoef(b1)
        self.a1 = qcoef(a1)
        self.a2 = qcoef(a2)
        self.x1 = self.y1 = self.y2 = 0

    def step(self, x):
        y = (self.b1 * self.x1 - self.a1 * self.y1 - self.a2 * self.y2) >> QS_COEF
        self.x1, self.y2, self.y1 = x, self.y1, y
        return y


class BiqFix:
    """DF1 biquad：y=(b0*x+b1*x1+b2*x2-a1*y1-a2*y2)>>24；5 乘加/样本"""

    __slots__ = ("b0", "b1", "b2", "a1", "a2", "x1", "x2", "y1", "y2")

    def __init__(self, coef):
        self.set_coef(coef)
        self.x1 = self.x2 = self.y1 = self.y2 = 0

    def set_coef(self, coef):
        b0, b1, b2, a1, a2 = coef
        self.b0, self.b1, self.b2 = qcoef(b0), qcoef(b1), qcoef(b2)
        self.a1, self.a2 = qcoef(a1), qcoef(a2)

    def step(self, x):
        y = (self.b0 * x + self.b1 * self.x1 + self.b2 * self.x2
             - self.a1 * self.y1 - self.a2 * self.y2) >> QS_COEF
        self.x2, self.x1 = self.x1, x
        self.y2, self.y1 = self.y1, y
        return y


# ----------------------------------------------------------------------------
# 浮点对照（同一组系数，只换算术）
# ----------------------------------------------------------------------------
class ModeF:
    __slots__ = ("b1", "a1", "a2", "x1", "y1", "y2")

    def __init__(self, b1, a1, a2):
        self.b1, self.a1, self.a2 = b1, a1, a2
        self.x1 = self.y1 = self.y2 = 0.0

    def step(self, x):
        y = self.b1 * self.x1 - self.a1 * self.y1 - self.a2 * self.y2
        self.x1, self.y2, self.y1 = x, self.y1, y
        return y


class BiqF:
    __slots__ = ("b0", "b1", "b2", "a1", "a2", "x1", "x2", "y1", "y2")

    def __init__(self, coef):
        self.set_coef(coef)
        self.x1 = self.x2 = self.y1 = self.y2 = 0.0

    def set_coef(self, coef):
        self.b0, self.b1, self.b2, self.a1, self.a2 = coef

    def step(self, x):
        y = (self.b0 * x + self.b1 * self.x1 + self.b2 * self.x2
             - self.a1 * self.y1 - self.a2 * self.y2)
        self.x2, self.x1 = self.x1, x
        self.y2, self.y1 = self.y1, y
        return y


# ----------------------------------------------------------------------------
# 系数推导
# ----------------------------------------------------------------------------
def mode_coef(f, tau, g=1.0):
    """h[n] = g*r^n*sin(n*theta) -> a1=-2r cos(theta), a2=r^2, b1=g*r*sin(theta)"""
    r = math.exp(-1.0 / (tau * FS))
    th = 2.0 * math.pi * f / FS
    return (g * r * math.sin(th), -2.0 * r * math.cos(th), r * r), (r, th)


def rbj_lp(fc, q=0.7071067811865476):
    w = 2.0 * math.pi * fc / FS
    c, s = math.cos(w), math.sin(w)
    al = s / (2.0 * q)
    b0, b1, b2 = (1 - c) / 2.0, 1 - c, (1 - c) / 2.0
    a0, a1, a2 = 1 + al, -2 * c, 1 - al
    return (b0 / a0, b1 / a0, b2 / a0, a1 / a0, a2 / a0)


def rbj_hp(fc, q=0.7071067811865476):
    w = 2.0 * math.pi * fc / FS
    c, s = math.cos(w), math.sin(w)
    al = s / (2.0 * q)
    b0, b1, b2 = (1 + c) / 2.0, -(1 + c), (1 + c) / 2.0
    a0, a1, a2 = 1 + al, -2 * c, 1 - al
    return (b0 / a0, b1 / a0, b2 / a0, a1 / a0, a2 / a0)


def rbj_bp(fc, q):
    w = 2.0 * math.pi * fc / FS
    c, s = math.cos(w), math.sin(w)
    al = s / (2.0 * q)
    b0, b1, b2 = al, 0.0, -al
    a0, a1, a2 = 1 + al, -2 * c, 1 - al
    return (b0 / a0, b1 / a0, b2 / a0, a1 / a0, a2 / a0)


def bp_of(lo, hi):
    fc = math.sqrt(lo * hi)
    return rbj_bp(fc, fc / (hi - lo))


def f_fire_of(rpm):
    return rpm * PULSES_PER_REV / 60.0


def xs32(s):
    s ^= (s << 13) & 0xFFFFFFFF
    s ^= (s >> 17)
    s ^= (s << 5) & 0xFFFFFFFF
    return s & 0xFFFFFFFF


def tanh_approx(x):
    """有理逼近 tanh（C 侧同款 6 行）"""
    x = 3.0 if x > 3.0 else (-3.0 if x < -3.0 else x)
    x2 = x * x
    return x * (27.0 + x2) / (27.0 + 9.0 * x2)


def ctrl_arrays(dur=DUR):
    n = int(math.ceil(dur * FS / BLK)) + 1
    tc = np.arange(n) * BLK / FS
    rpm = np.interp(tc, [p[0] for p in RPM_PTS], [p[1] for p in RPM_PTS])
    thr = np.interp(tc, [p[0] for p in THR_PTS], [p[1] for p in THR_PTS])
    return tc, np.clip(rpm, 0.0, 7600.0), np.clip(thr, 0.0, 1.0)


# ----------------------------------------------------------------------------
# 引擎
# ----------------------------------------------------------------------------
def render_engine(fixed=True, dur=DUR, seed=20261125):
    n = int(dur * FS)
    nb = int(math.ceil(n / BLK))
    _, rpm_b, thr_b = ctrl_arrays(dur)

    if fixed:
        modes = [ModeFix(*mode_coef(f, tau, g)[0]) for (f, tau, g) in IR_MODES]
        chuff = BiqFix(bp_of(CHUFF_LO, CHUFF_HI))
        intake = BiqFix(bp_of(600, 3800))
        hiss = BiqFix(bp_of(2500, 9000))
    else:
        modes = [ModeF(*mode_coef(f, tau, g)[0]) for (f, tau, g) in IR_MODES]
        chuff = BiqF(bp_of(CHUFF_LO, CHUFF_HI))
        intake = BiqF(bp_of(600, 3800))
        hiss = BiqF(bp_of(2500, 9000))

    lp_dull = BiqF(rbj_lp(1300))
    lp_brt = BiqF(rbj_lp(6500))
    body = BiqF(rbj_bp(240, 0.9))
    hp45 = BiqF(rbj_hp(45))

    lfsr = seed & 0xFFFFFFFF
    phase = 0
    chuff_env = 0
    chuff_decay = math.exp(-1.0 / (CHUFF_TAU * FS))
    out = np.zeros(n, dtype=np.float32)
    idx = 0

    for b in range(nb):
        rpm = float(rpm_b[min(b, len(rpm_b) - 1)])
        thr = float(thr_b[min(b, len(thr_b) - 1)])
        load = min(thr * 1.1, 1.0)
        w = min(0.20 + 0.80 * load, 1.0)
        lp_brt.set_coef(rbj_lp(1300.0 + 5200.0 * load))
        f_fire = f_fire_of(rpm)
        step_q24 = int(round(f_fire / FS * float(1 << 24)))
        base_amp = 0.30 + 0.55 * load + 0.22 * min(rpm / 6000.0, 1.0)
        in_amp = (0.040 + 0.130 * load) * min(rpm / 6500.0, 1.0) ** 0.6
        hs_amp = 0.020 * load * load * min(rpm / 6500.0, 1.0)

        for _ in range(BLK):
            if idx >= n:
                break
            t = idx / FS
            lfsr = xs32(lfsr)
            nz_i = ((lfsr >> 16) & 0xFFFF) - 32768    # int16 白噪
            nz_q = nz_i << 8                          # -> Q23

            phase += step_q24
            if phase >= (1 << 24):
                phase -= (1 << 24)
                jit = 1.0 + 0.075 * ((lfsr & 0xFFFF) - 32768) / 32768.0
                lope = 1.0 + 0.09 * math.sin(2 * math.pi * 2.3 * t + 0.7) * (1.0 - load)
                amp = base_amp * jit * lope * IGN_IN
                chuff_env = qstate(CHUFF_AMP * IGN_IN) if fixed else CHUFF_AMP * IGN_IN
                exc = qstate(amp) if fixed else amp
            else:
                exc = 0 if fixed else 0.0

            if fixed:
                eng = 0.0
                for m in modes:
                    eng += m.step(exc) / QSTATE
                if chuff_env:
                    eng += chuff.step((nz_q * chuff_env) >> QS_STATE) / QSTATE
                    chuff_env = int(chuff_env * chuff_decay)
                ys = (1.0 - w) * lp_dull.step(eng) + w * lp_brt.step(eng)
                ys = ys + 0.55 * body.step(ys)
                ys = hp45.step(ys)
                ys = tanh_approx(TANH_K * ys) * TANH_NORM
                nz_in = intake.step(nz_q) / QSTATE
                nz_hs = hiss.step(nz_q) / QSTATE
                out[idx] = ys + nz_in * in_amp + nz_hs * hs_amp
            else:
                eng = 0.0
                for m in modes:
                    eng += m.step(exc)
                if chuff_env:
                    eng += chuff.step((nz_i / Q16) * chuff_env)
                    chuff_env *= chuff_decay
                ys = (1.0 - w) * lp_dull.step(eng) + w * lp_brt.step(eng)
                ys = ys + 0.55 * body.step(ys)
                ys = hp45.step(ys)
                ys = tanh_approx(TANH_K * ys) * TANH_NORM
                out[idx] = (ys + intake.step(nz_i / Q16) * in_amp
                            + hiss.step(nz_i / Q16) * hs_amp)
            idx += 1
        if idx >= n:
            break
    return out


# ----------------------------------------------------------------------------
# 事件层（参数照搬 PC demo）
# ----------------------------------------------------------------------------
def add_burst(mix, t0, data):
    i = int(t0 * FS)
    if i >= len(mix):
        return
    seg = data[: len(mix) - i]
    mix[i:i + len(seg)] += seg


def exp_sine(f, dur, tau, amp=1.0):
    t = np.arange(int(dur * FS)) / FS
    return amp * np.sin(2 * np.pi * f * t) * np.exp(-t / tau)


def build_events():
    ev = [(0.04, exp_sine(900, 0.012, 0.003, 0.10))]                 # 钥匙 click
    t = np.arange(int(0.55 * FS)) / FS
    ev.append((0.06, 0.012 * np.sin(2 * np.pi * 1600 * t) * np.exp(-t / 0.25)))  # 油泵
    t0, t1 = 0.15, 0.95                                              # 起动机
    tt = np.arange(int((t1 - t0) * FS)) / FS
    whine = (np.sin(2 * np.pi * (430 + 25 * np.sin(2 * np.pi * 6.5 * tt)) * tt)
             + 0.4 * np.sin(2 * np.pi * (860 + 50 * np.sin(2 * np.pi * 6.5 * tt)) * tt))
    ev.append((t0, 0.085 * whine * np.hanning(len(tt)) ** 0.35))
    for at in (0.22, 0.42, 0.62, 0.80):
        ev.append((at, exp_sine(55, 0.09, 0.02, 0.13)))
    rng = np.random.default_rng(7)
    for at, a in ((1.05, 0.30), (4.72, 0.40), (6.90, 0.55), (7.02, 0.50), (7.12, 0.42)):
        L = int(0.25 * FS)
        tt = np.arange(L) / FS
        nz = rng.standard_normal(L)
        boom = sosfilt(butter(2, [100, 900], "band", fs=FS, output="sos"), nz)
        crack = sosfilt(butter(2, [1800, 6000], "band", fs=FS, output="sos"), nz)
        burst = 0.9 * boom + 0.5 * crack
        burst /= np.max(np.abs(burst)) + 1e-9
        burst = (0.8 * burst * np.exp(-tt / 0.055)
                 + 0.5 * np.sin(2 * np.pi * 65 * tt) * np.exp(-tt / 0.12))
        ev.append((at, a * burst))
    for at in (8.20, 8.70, 9.20):                                    # 转向灯
        L = int(0.045 * FS)
        tt = np.arange(L) / FS
        x = (np.sin(2 * np.pi * 1050 * tt) + 0.6 * np.sin(2 * np.pi * 2600 * tt)) * np.exp(-tt / 0.010)
        ev.append((at, 0.13 * x))
    L = int(0.25 * FS)                                               # 熄火 thunk
    tt = np.arange(L) / FS
    nz = rng.standard_normal(L)
    boom = sosfilt(butter(2, [100, 900], "band", fs=FS, output="sos"), nz)
    burst = boom / (np.max(np.abs(boom)) + 1e-9)
    ev.append((9.72, 0.30 * (0.8 * burst * np.exp(-tt / 0.055)
                             + 0.5 * np.sin(2 * np.pi * 65 * tt) * np.exp(-tt / 0.12))))
    return ev


def finalize(mix):
    """PC demo 同款收尾 + 峰值归一（-1.3dBFS，16bit 不削顶）"""
    y = np.tanh(1.3 * mix) / math.tanh(1.3)
    y = np.sign(y) * np.abs(y) ** 0.90
    y *= TARGET_PEAK / (float(np.max(np.abs(y))) + 1e-9)
    return (np.clip(y, -1.0, 1.0) * 32767).astype(np.int16), y


# ----------------------------------------------------------------------------
# 自检
# ----------------------------------------------------------------------------
def autocorr_f(seg):
    x = seg - np.mean(seg)
    x = x * np.hanning(len(x))
    ac = np.fft.irfft(np.abs(np.fft.rfft(x, 2 * len(x))) ** 2)[: len(x)]
    lo, hi = int(0.004 * FS), int(0.2 * FS)
    lag = lo + int(np.argmax(ac[lo:hi]))
    return FS / lag


def centroid(seg):
    ps = np.zeros(4097)
    for i in range(4):
        s = seg[i * (len(seg) // 4): i * (len(seg) // 4) + 4096]
        if len(s) < 4096:
            break
        ps += np.abs(np.fft.rfft(s * np.hanning(4096), 8192)) ** 2
    f = np.fft.rfftfreq(8192, 1.0 / FS)
    return float(np.sum(f * ps) / (np.sum(ps) + 1e-20))


def comb_ratio(seg, f0):
    s = seg * np.hanning(len(seg))
    n = 1 << (len(s) - 1).bit_length()
    mag = np.abs(np.fft.rfft(s, n))
    f = np.fft.rfftfreq(n, 1.0 / FS)
    band = (f >= 40) & (f <= 4000)
    harm = np.zeros_like(f, dtype=bool)
    for k in range(1, 13):
        fk = k * f0
        if fk > 4000:
            break
        harm |= (f >= fk * 0.90) & (f <= fk * 1.10)
    e = mag ** 2
    return float(e[band & harm].sum() / (e[band].sum() + 1e-20))


def ir_impulse_response(fmt_coef, fmt_state):
    """指定定点精度下 7 并联谐振器的冲激响应（0.18s）"""
    L = int(0.18 * FS)
    h = np.zeros(L)
    sc = 1 << fmt_coef
    ss = 1 << fmt_state
    mlist = []
    for (f, tau, g) in IR_MODES:
        (b1, a1, a2), _ = mode_coef(f, tau, g)
        mlist.append((int(round(b1 * sc)), int(round(a1 * sc)), int(round(a2 * sc))))
    for (b1, a1, a2) in mlist:
        x1 = y1 = y2 = 0
        for n in range(L):
            x = ss if n == 0 else 0
            y = (b1 * x1 - a1 * y1 - a2 * y2) >> fmt_coef
            h[n] += y / ss
            x1, y2, y1 = x, y1, y
    return h


def ir_ref():
    L = int(0.18 * FS)
    t = np.arange(L) / FS
    ref = np.zeros(L)
    for (f, tau, g) in IR_MODES:
        ref += g * np.exp(-t / tau) * np.sin(2 * np.pi * f * t)
    return ref


def snr_db(ref, test):
    e = np.asarray(test) - np.asarray(ref)
    return 20 * math.log10(np.sqrt(np.mean(np.asarray(ref) ** 2))
                           / (np.sqrt(np.mean(e ** 2)) + 1e-15))


def write_wav(path, pcm):
    with wave.open(path, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(FS)
        wf.writeframes(pcm.tobytes())


# ----------------------------------------------------------------------------
# main
# ----------------------------------------------------------------------------
def main():
    print("== F411 声浪引擎参考实现（Q24 系数 / Q23 状态）==")
    print("FS=%d BLK=%d DUR=%.1fs modes=%d coef=Q%d state=Q%d" %
          (FS, BLK, DUR, len(IR_MODES), QS_COEF, QS_STATE))

    ref_ir = ir_ref()
    ref_ir /= np.max(np.abs(ref_ir)) + 1e-9
    print("\n[1] IR -> 7 并联 biquad 精度对比（0.18s 冲激响应，归一化）")
    prec_rows = []
    for (cf, sf, label) in ((15, 15, "Q15/Q15（教科书 int16 biquad）"),
                            (24, 23, "Q24/Q23（本方案）"),
                            (30, 27, "Q30/Q27（顶配）")):
        h = ir_impulse_response(cf, sf)
        h /= np.max(np.abs(h)) + 1e-9
        s = snr_db(ref_ir, h)
        prec_rows.append((label, s))
        print("   %-34s SNR=%6.1f dB" % (label, s))

    print("\n[2] 系数表（C 侧直接抄；Q24 系数 / Q23 状态）")
    rows_c = []
    for (f, tau, g) in IR_MODES:
        (b1, a1, a2), (r, th) = mode_coef(f, tau, g)
        b1q, a1q, a2q = qcoef(b1), qcoef(a1), qcoef(a2)
        rows_c.append((f, tau, g, r, th, b1, a1, a2, b1q, a1q, a2q))
        print("   f=%5.0fHz tau=%4.0fms g=%.2f r=%.7f theta=%.6f" % (f, tau * 1e3, g, r, th))
        print("      b1=%+.7f->%8d  a1=%+.7f->%11d  a2=%+.7f->%10d"
              % (b1, b1q, a1, a1q, a2, a2q))

    t0 = time.time()
    eng_fix = render_engine(fixed=True, dur=DUR)
    print("\n[3] fixed 渲染 %.1fs wall" % (time.time() - t0))
    eng_flt = render_engine(fixed=False, dur=3.0)
    a, b = eng_fix[: len(eng_flt)], eng_flt
    snr_q = snr_db(b, a)
    print("    Q24/Q23 vs float32（前 3s）SNR = %.1f dB（目标 >40dB）" % snr_q)

    mix = eng_fix.astype(np.float64)
    for (t_ev, data) in build_events():
        add_burst(mix, t_ev, data)
    pcm, y = finalize(mix)
    peak = float(np.max(np.abs(y)))
    print("\n[4] 输出 peak=%.3f (%.1f dBFS)  削顶样本=%d"
          % (peak, 20 * math.log10(peak + 1e-12), int(np.sum(np.abs(y) >= 0.999))))
    print("    分段 RMS（PC demo 对照：idle 0.142 / pull 0.333）")
    for name, (t1, t2) in SEGS.items():
        seg = y[int(t1 * FS):int(t2 * FS)]
        print("      %-8s RMS %.3f  peak %.3f" %
              (name, float(np.sqrt(np.mean(seg ** 2))), float(np.max(np.abs(seg)))))

    print("\n[5] 点火基频自检（期望 = 段内 f_fire 均值 = rpm/30）")
    rows = []
    for name, (t1, t2) in SEGS.items():
        i1, i2 = int(t1 * FS), int(t2 * FS)
        seg = y[i1:i2]
        if len(seg) < 1024:
            continue
        f_est = autocorr_f(seg)
        rpm_seg = np.interp(np.arange(i1, i2) / FS,
                            [p[0] for p in RPM_PTS], [p[1] for p in RPM_PTS])
        f_exp = float(np.mean(f_fire_of(rpm_seg)))
        dev = (f_est - f_exp) / f_exp * 100 if f_exp > 1 else 0.0
        cr = comb_ratio(seg, f_est)
        cen = centroid(seg)
        rows.append((name, f_exp, f_est, dev, cr, cen))
        print("   %-8s f_exp=%6.1fHz f_est=%6.1fHz dev=%+5.1f%% comb=%.2f centroid=%.0fHz"
              % (name, f_exp, f_est, dev, cr, cen))

    out1 = os.path.join(HERE, "audio_ref_out.wav")
    write_wav(out1, pcm)
    y2 = sosfilt(butter(2, 300 / (FS / 2), "high", output="sos"), y)
    bp2, ap2 = iirpeak(650 / (FS / 2), Q=1.6)
    y2 = y2 + 0.6 * lfilter(bp2, ap2, y2)
    y2 = sosfilt(butter(2, 6500 / (FS / 2), "low", output="sos"), y2)
    y2 = np.tanh(2.2 * y2) / np.tanh(2.2)
    y2 *= 0.82 / (np.max(np.abs(y2)) + 1e-9)
    out2 = os.path.join(HERE, "audio_ref_out_20mm.wav")
    write_wav(out2, (np.clip(y2, -1.0, 1.0) * 32767).astype(np.int16))

    rep = ["F411 audio ref engine: FS=%d BLK=%d modes=%d IGN_IN=%.2f coefQ%d stateQ%d"
           % (FS, BLK, len(IR_MODES), IGN_IN, QS_COEF, QS_STATE)]
    rep.append("[1] IR->biquad 精度: " + "; ".join("%s SNR %.1f dB" % r for r in prec_rows))
    rep.append("[3] Q24/Q23 vs float32 SNR %.1f dB" % snr_q)
    rep.append("[4] out peak %.3f (%.1f dBFS) clipping=%d"
               % (peak, 20 * math.log10(peak + 1e-12), int(np.sum(np.abs(y) >= 0.999))))
    for (name, f_exp, f_est, dev, cr, cen) in rows:
        rep.append("[5] %-8s f_exp %.1f f_est %.1f dev %+.1f%% comb %.2f centroid %.0f"
                   % (name, f_exp, f_est, dev, cr, cen))
    rep.append("[2] coef (Q24/state Q23):")
    for (f, tau, g, r, th, b1, a1, a2, b1q, a1q, a2q) in rows_c:
        rep.append("  %.0fHz tau%.0fms g%.2f r%.7f th%.6f b1 %.7f->%d a1 %.7f->%d a2 %.7f->%d"
                   % (f, tau * 1e3, g, r, th, b1, b1q, a1, a1q, a2, a2q))
    with open(os.path.join(HERE, "audio_ref_report.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(rep) + "\n")
    print("\nOK ->", out1, "|", out2)


if __name__ == "__main__":
    main()
