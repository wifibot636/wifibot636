# -*- coding: utf-8 -*-
"""_fix_tpl_v44_final.py - constants + label positions for the v4.4 template."""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(HERE, "make_template_v4_4.py")
s = io.open(p, encoding="utf-8").read()

pairs = [
    ("FX, FY = 20.0, 28.0", "FX, FY = 22.0, 34.0"),
    ("SX, SY = 140.0, 44.0", "SX, SY = 118.0, 46.0"),
    ('pg.text(FX - 2.0, t + 10.0,', 'pg.text(FX - 2.0, t + 10.2,'),
    # window 18.6 dim to the left of the window
    ('pg.dim_v(fy(CY - WIN_H / 2), fy(CY + WIN_H / 2), fx(CX + WIN_W / 2) + 1.6, "18.6", size=4.6)',
     'pg.dim_v(fy(CY - WIN_H / 2), fy(CY + WIN_H / 2), fx(CX - WIN_W / 2) - 2.6, "18.6", size=4.6)'),
    # slot / connector labels
    ('pg.text(fx(SLOT[0]) + 0.2, fy(32.4) + 2.4, "FPC 通过槽 1.7×10（通到外缘）", size=3.6, col=C_GRN)',
     'pg.text(fx(SLOT[0]) - 2.0, fy(33.4) + 2.2, "FPC 槽 1.7×10", size=3.2, col=C_GRN)'),
    ('pg.text(fx(50.0), fy(22.4) + 1.6, "FH20 座 9.15×6.14×H2.0", size=3.6, col=C_PCB)',
     'pg.text(fx(CONN_X0), fy(21.2), "FH20 座 9.15×6.14×H2.0", size=3.2, col=C_PCB)'),
    ('pg.text(fx(CX) - 6.0, fy(CY + 4.0), "压框开口 33×16", size=3.8, col=C_GRN)',
     'pg.text(fx(14.5), fy(CY + 4.2), "压框开口 33×16", size=3.6, col=C_GRN)'),
]
for old, new in pairs:
    if old in s:
        s = s.replace(old, new, 1)
    else:
        print("skip:", old[:50])

io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("final patched")
