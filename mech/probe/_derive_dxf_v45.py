# -*- coding: utf-8 -*-
"""_derive_dxf_v45.py - make_dxf_v4_4.py -> make_dxf_v4_5.py."""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = os.path.join(HERE, "make_dxf_v4_4.py")
dst = os.path.join(HERE, "make_dxf_v4_5.py")
s = io.open(src, encoding="utf-8").read()


def sub(old, new, count=1):
    global s
    assert old in s, "NOT FOUND: " + old[:70]
    s = s.replace(old, new, count)


sub('OUT = os.path.join(HERE, "exports", "_draft_v4_4")',
    'OUT = os.path.join(HERE, "exports", "_draft_v4_5")')
sub("CAR_W, CAR_H = 36.4, 19.5", "CAR_W, CAR_H = 36.6, 19.7\nCAR_Z0, CAR_Z1 = 18.2, 19.10\nFOAM_Z0, FOAM_Z1 = 19.10, 19.40")
sub('d.text(3.0, -5.2, "window 34.6x18.6 R1 / panel 36.28x19.36 / carrier 36.4x19.5 / slot 1.7x10", 1.2, "TEXT")',
    'd.text(3.0, -5.2, "window 34.6x18.6 R1 / panel 36.28x19.36 / carrier 36.6x19.7 x0.9 / 0.3 foam ring 19.10-19.40 / slot 1.7x10", 1.2, "TEXT")')
sub('out = os.path.join(OUT, "draft_v4_4_screen_bay_1to1.dxf")',
    'out = os.path.join(OUT, "draft_v4_5_screen_bay_1to1.dxf")')

io.open(dst, "w", encoding="utf-8", newline="\n").write(s)
print("wrote", dst)
