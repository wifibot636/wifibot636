# -*- coding: utf-8 -*-
"""_fix_v33d_layout.py - tighten key-size rows and move the notes block down."""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(HERE, "make_template_v3_3d.py")
s = io.open(p, encoding="utf-8").read()
pairs = [
    ("        pg.text(kx, ky + 5.2 + i * 5.2, s, size=4.1, col=C_TXT)",
     "        pg.text(kx, ky + 5.2 + i * 4.8, s, size=4.0, col=C_TXT)"),
    ("    nx, ny = 150.0, 146.0", "    nx, ny = 150.0, 159.0"),
    ("        pg.text(nx, ny + 5.4 + i * 5.0, s, size=4.1, col=C_TXT)",
     "        pg.text(nx, ny + 5.4 + i * 4.8, s, size=4.0, col=C_TXT)"),
]
for old, new in pairs:
    if old in s:
        s = s.replace(old, new)
    else:
        print("WARN not found:", old[:60])
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("patched", p)
