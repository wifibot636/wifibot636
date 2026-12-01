# -*- coding: utf-8 -*-
"""_derive_tpl_v45.py - make_template_v4_4.py -> make_template_v4_5.py.

v4.5: carrier 36.6x19.7 x 0.9 (z18.20-19.10), 0.3 compressed foam ring on top
(19.10-19.40), bezel relief groove 0.2, cavity 36.6x19.7, M2x4.
"""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = os.path.join(HERE, "make_template_v4_4.py")
dst = os.path.join(HERE, "make_template_v4_5.py")
s = io.open(src, encoding="utf-8").read()


def sub(old, new, count=1):
    global s
    assert old in s, "NOT FOUND: " + old[:70]
    s = s.replace(old, new, count)


sub('"""make_template_v4_4.py - 1:1 A4 top-view template for the v4.4 screen bay.',
    '"""make_template_v4_5.py - 1:1 A4 top-view template for the v4.5 screen bay.')
sub('OUT = os.path.join(HERE, "exports", "_draft_v4_4")',
    'OUT = os.path.join(HERE, "exports", "_draft_v4_5")')
sub("CAV_W, CAV_H = 36.40, 19.50", "CAV_W, CAV_H = 36.60, 19.70")
sub("CAR_Z0, CAR_Z1 = 18.2, 19.40", "CAR_Z0, CAR_Z1 = 18.2, 19.10")
sub('"窗口 34.6×18.6 R1；压框 36.4×19.5×1.2（z18.2–19.4，开口 33×16，0.5 泡棉槽），2×M2×3.5 自攻。"',
    '"窗口 34.6×18.6 R1；屏腔 36.6×19.7；压框 36.6×19.7×0.9（z18.2–19.1，开口 33×16，0.3 泡棉槽）+0.3 压缩泡棉；2×M2×4 自攻。"')
sub('("5", "2×M2×3.5 自攻：tab 上 Ø2.2 通孔 + Ø3.6×0.5 沉孔，拧入前壳 Ø4.6 吊柱"),',
    '("5", "2×M2×4 自攻：tab 上 Ø2.2 通孔 + Ø3.6×0.5 沉孔，拧入前壳 Ø4.6 吊柱"),')
sub('"螺钉 2×M2×3.5 自攻，咬合 1.56",', '"螺钉 2×M2×4 自攻，咬合 1.56（0.9 压框 + 1.56 柱 = 2.46）",')
sub('"1. 装配：前壳 → 放屏 → 贴 0.5 泡棉 → 压框 → 2×M2×3.5。"',
    '"1. 装配：前壳 → 放屏（前表面贴窗框背 20.96）→ 压框（正面 0.3 压缩泡棉压屏背）→ 2×M2×4。"')
sub('pdf = os.path.join(OUT, "draft_v4_4_screen_bay_1to1.pdf")',
    'pdf = os.path.join(OUT, "draft_v4_5_screen_bay_1to1.pdf")')
sub('png = os.path.join(PROBE, "draft_v4_4_screen_bay_1to1.png")',
    'png = os.path.join(PROBE, "draft_v4_5_screen_bay_1to1.png")')

io.open(dst, "w", encoding="utf-8", newline="\n").write(s)
print("wrote", dst, len(s), "chars")
