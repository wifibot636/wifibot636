# -*- coding: utf-8 -*-
"""_fix_v33d_lines.py - replace pg.line(..., dash-string) with _dash(...) calls."""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(HERE, "make_template_v3_3d.py")
s = io.open(p, encoding="utf-8").read()

pairs = [
    ('pg.line(fx(1.5), fy(11.0), fx(1.5), fy(24.0), C_HOLE, 0.5, "[0.9 0.9] 0")',
     '_dash(pg, fx(1.5), fy(11.0), fx(1.5), fy(24.0), C_HOLE, 0.45)'),
    ('pg.line(fx(0.0), fy(11.0), fx(1.5), fy(11.0), C_HOLE, 0.4, "[0.9 0.9] 0")',
     '_dash(pg, fx(0.0), fy(11.0), fx(1.5), fy(11.0), C_HOLE, 0.4)'),
    ('pg.line(fx(0.0), fy(24.0), fx(1.5), fy(24.0), C_HOLE, 0.4, "[0.9 0.9] 0")',
     '_dash(pg, fx(0.0), fy(24.0), fx(1.5), fy(24.0), C_HOLE, 0.4)'),
]
for old, new in pairs:
    if old in s:
        s = s.replace(old, new)
    else:
        print("WARN not found:", old[:50])
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("patched", p)
