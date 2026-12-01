# -*- coding: utf-8 -*-
"""_fix_v33d_layout2.py - final spacing for the 12 key-size rows + 9 notes."""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(HERE, "make_template_v3_3d.py")
s = io.open(p, encoding="utf-8").read()
pairs = [
    ("        pg.text(kx, ky + 5.2 + i * 4.8, s, size=4.0, col=C_TXT)",
     "        pg.text(kx, ky + 5.2 + i * 4.5, s, size=3.9, col=C_TXT)"),
    ("    nx, ny = 150.0, 148.0", "    nx, ny = 150.0, 152.0"),
    ("        pg.text(nx, ny + 5.4 + i * 4.6, s, size=3.9, col=C_TXT)",
     "        pg.text(nx, ny + 5.4 + i * 4.4, s, size=3.8, col=C_TXT)"),
]
for old, new in pairs:
    if old not in s:
        print("WARN:", old[:60])
    s = s.replace(old, new, 1)
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("patched", p)
