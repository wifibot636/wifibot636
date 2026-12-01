# -*- coding: utf-8 -*-
"""_fix_v45_screw.py - deepen the M2 pilot to 21.9 and switch to M2x3.0.

Lead m04154: M2x4 (thread 4.0 under the head) from z18.7 would reach z22.7 and
pierce the 22.0 top surface; with the pilot at 21.4 it over-runs by ~1.3.
Fix: pilot 21.4 -> 21.9 (0.1 skin under the top face) and screw M2x3.0
(thread 18.7..21.7, 0.2 spare inside the pilot).
"""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def patch(path, pairs):
    s = io.open(path, encoding="utf-8").read()
    for old, new in pairs:
        if old not in s:
            print("WARN not found in", os.path.basename(path), ":", old[:60])
            continue
        s = s.replace(old, new, 1)
    io.open(path, "w", encoding="utf-8", newline="\n").write(s)


patch(os.path.join(HERE, "build_v4_5.py"), [
    ("PILOT_Z1 = 21.4                         # blind pilot into the 1.04 bezel",
     "PILOT_Z1 = 21.9                         # blind pilot into the 1.04 bezel (0.1 skin left)"),
    ('"screw": "M2x4 self-tapping from below, head in carrier counterbore (0.9 carrier + 1.56 post = 2.46, 1.5 into pilot)"',
     '"screw": "M2x3.0 self-tapping from below, head in carrier counterbore; thread 18.7-21.7 inside pilot 19.4-21.9 (0.2 spare); 0.1 skin left under the 22.0 top face"'),
])

patch(os.path.join(HERE, "build_carrier_v4_5.py"), [
    ('"screw": "M2x4 self-tapping from below; CB dia3.6x0.5, hole dia2.2, post pilot dia1.6"',
     '"screw": "M2x3.0 self-tapping from below; CB dia3.6x0.5, hole dia2.2, post pilot dia1.6 x 2.5 deep"'),
])

patch(os.path.join(HERE, "make_template_v4_5.py"), [
    ('"2×M2×4 自攻。"', '"2×M2×3.0 自攻（柱内导孔至 z21.9，留 0.1 顶皮）。"'),
    ('"2×M2×4 自攻：tab 上 Ø2.2 通孔 + Ø3.6×0.5 沉孔，拧入前壳 Ø4.6 吊柱"',
     '"2×M2×3.0 自攻：tab 上 Ø2.2 通孔 + Ø3.6×0.5 沉孔，拧入前壳 Ø4.6 吊柱（导孔至 21.9）"'),
    ('("5", "2×M2×4 自攻：tab 上 Ø2.2 通孔 + Ø3.6×0.5 沉孔，拧入前壳 Ø4.6 吊柱"),',
     '("5", "2×M2×3.0 自攻：tab 上 Ø2.2 通孔 + Ø3.6×0.5 沉孔，拧入前壳 Ø4.6 吊柱（导孔 21.9）"),'),
    ('"吊柱 z19.4-20.96；导孔 Ø1.6 至 z21.4"', '"吊柱 z19.4-20.96；导孔 Ø1.6 至 z21.9（0.1 顶皮）"'),
    ('"1. 装配：前壳 → 放屏（前表面贴窗框背 20.96）→ 压框（正面 0.3 压缩泡棉压屏背）→ 2×M2×4。"',
     '"1. 装配：前壳 → 放屏（前表面贴窗框背 20.96）→ 压框（正面 0.3 压缩泡棉压屏背）→ 2×M2×3.0。"'),
])

print("patched screw spec")
