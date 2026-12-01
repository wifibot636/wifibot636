# -*- coding: utf-8 -*-
"""_fix_tpl_v44_layout2.py - finish the v4.4 template layout (tolerant)."""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(HERE, "make_template_v4_4.py")
s = io.open(p, encoding="utf-8").read()

pairs = [
    ("kx, ky = 146.0, 86.0", "kx, ky = 152.0, 86.0"),
    ("nx, ny = 146.0, 148.0", "nx, ny = 152.0, 150.0"),
    ("pg.text(FX + 6.6, ly + 3.1, s, size=3.9, col=C_TXT)",
     "pg.text(FX + 6.6, ly + 3.1, s, size=3.6, col=C_TXT)"),
    ("pg.text(kx, ky + 4.8 + i * 4.9, s, size=3.8, col=C_TXT)",
     "pg.text(kx, ky + 4.8 + i * 4.9, s, size=3.5, col=C_TXT)"),
    ("pg.text(kx, ky + 4.8 + i * 4.9, s, size=3.9, col=C_TXT)",
     "pg.text(kx, ky + 4.8 + i * 4.9, s, size=3.5, col=C_TXT)"),
    ("pg.text(nx, ny + 5.6 + i * 4.9, s, size=3.8, col=C_TXT)",
     "pg.text(nx, ny + 5.6 + i * 4.9, s, size=3.5, col=C_TXT)"),
    ("pg.text(nx, ny + 5.6 + i * 4.9, s, size=3.9, col=C_TXT)",
     "pg.text(nx, ny + 5.6 + i * 4.9, s, size=3.5, col=C_TXT)"),
]
for old, new in pairs:
    if old in s:
        s = s.replace(old, new, 1)

io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("done")
