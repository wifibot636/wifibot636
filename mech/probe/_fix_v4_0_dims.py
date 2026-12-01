# -*- coding: utf-8 -*-
"""_fix_v4_0_dims.py - avoid the 60.0 dim colliding with the legend title."""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(HERE, "make_template_v4_0.py")
s = io.open(p, encoding="utf-8").read()
pairs = [
    ('pg.dim_h(fx(12.2), fx(47.8), fy(0.0) + 3.0, "35.6", 4.4)',
     'pg.dim_h(fx(12.2), fx(47.8), fy(0.0) + 2.4, "35.6", 4.2)'),
    ('pg.dim_h(fx(0.0), fx(W), fy(0.0) + 9.5, "60.0", 4.4)',
     'pg.dim_h(fx(0.0), fx(W), fy(0.0) + 6.6, "60.0", 4.2)'),
    ('    lx, ly = FX - 2.0, 78.0', '    lx, ly = FX - 2.0, 84.5'),
]
for old, new in pairs:
    if old not in s:
        print("WARN:", old[:60])
    s = s.replace(old, new, 1)
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("done")
