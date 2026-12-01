# -*- coding: utf-8 -*-
"""_fix_v4_1_layout2.py - nudge the connector dim and the legend block."""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(HERE, "make_template_v4_1.py")
s = io.open(p, encoding="utf-8").read()
pairs = [
    ('pg.dim_h(fx(CONN_X0), fx(CONN_X1), fy(0.0) + 12.6, "6.0 座宽", 4.0)',
     'pg.dim_h(fx(CONN_X0), fx(CONN_X1), fy(0.0) + 10.0, "6.0 座宽", 4.0)'),
    ("    lx, ly = 20.0, 84.0", "    lx, ly = 20.0, 88.0"),
]
for old, new in pairs:
    if old not in s:
        print("WARN:", old[:60])
    s = s.replace(old, new, 1)
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("done")
