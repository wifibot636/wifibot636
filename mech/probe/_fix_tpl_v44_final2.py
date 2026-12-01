# -*- coding: utf-8 -*-
"""_fix_tpl_v44_final2.py - move the section caption and the FPC-slot label."""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(HERE, "make_template_v4_4.py")
s = io.open(p, encoding="utf-8").read()

pairs = [
    ('pg.text(X(0), Y(0) + 8.4, "y-z 剖面 1:1（沿 +x 看；z 向右、y 向上）", size=3.9, col=C_TXT)',
     'pg.text(X(0), SY - 3.4, "y-z 剖面 1:1（沿 +x 看；z 向右、y 向上）", size=3.6, col=C_TXT)'),
    ('pg.text(fx(SLOT[0]) - 2.0, fy(33.4) + 2.2, "FPC 槽 1.7×10", size=3.2, col=C_GRN)',
     'pg.text(fx(46.2), fy(20.4), "FPC 槽 1.7×10", size=3.0, col=C_GRN)'),
]
for old, new in pairs:
    if old in s:
        s = s.replace(old, new, 1)
    else:
        print("skip:", old[:50])
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("patched")
