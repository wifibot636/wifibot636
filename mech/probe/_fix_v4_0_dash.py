# -*- coding: utf-8 -*-
"""_fix_v4_0_dash.py - pass a dash pattern (not True) to the dashed circle."""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(HERE, "make_template_v4_0.py")
s = io.open(p, encoding="utf-8").read()
old = "pg.circle(fx(ex) - FPC_R, fy(20.0) + FPC_R, FPC_R, C_GRN, 0.3, dash=True)"
new = ("pg.circle(fx(ex) - FPC_R, fy(20.0) + FPC_R, FPC_R, C_GRN, 0.3, "
       'dash="[0.9 0.9] 0")')
assert old in s
s = s.replace(old, new)
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("patched", p)
