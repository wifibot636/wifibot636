# -*- coding: utf-8 -*-
"""_fix_tpl_v42c.py - connector dim label + badge positions."""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(HERE, "make_template_v4_2.py")
s = io.open(p, encoding="utf-8").read()
pairs = [
    ('pg.dim_h(fx(CONN_X0), fx(CONN_X1), fy(0.0) + 10.0, "6.0 座宽", 4.0)',
     'pg.dim_h(fx(CONN_X0), fx(CONN_X1), fy(0.0) + 10.0, "6.5 座宽", 4.0)'),
    ('badge(pg, 3, fx(CONN_X1) + 2.2, fy(CONN[1]) + 0.0, 1.5)',
     'badge(pg, 3, fx(54.2), fy(33.8), 1.5)'),
    ('badge(pg, 4, fx(RELIEF[2]) + 2.0, fy(RELIEF[3]) + 1.2, 1.5)',
     'badge(pg, 4, fx(50.4), fy(20.4), 1.5)'),
]
for old, new in pairs:
    assert old in s, old[:50]
    s = s.replace(old, new, 1)
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("patched")
