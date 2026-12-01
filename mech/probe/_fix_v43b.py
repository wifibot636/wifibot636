# -*- coding: utf-8 -*-
"""_fix_v43b.py - move the bezel check point outside the foam groove."""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(HERE, "build_v4_3.py")
s = io.open(p, encoding="utf-8").read()
old = '("front bezel solid above groove", front_A, (cx, cy + 10.4, 21.2), True),'
new = '("front bezel solid above groove", front_A, (cx, 39.2, 21.2), True),'
assert old in s, "nf"
s = s.replace(old, new, 1)
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("ok")
