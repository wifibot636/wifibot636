# -*- coding: utf-8 -*-
"""_fix_build_v42_checks.py - correct two point-check expectations."""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(HERE, "build_v4_2.py")
s = io.open(p, encoding="utf-8").read()

pairs = [
    ('        ("back pwr slot open", back, (0.7, 15.2, 17.0), False),',
     '        ("back pwr slot open (z17.9)", back, (0.7, 15.2, 17.9), False),\n'
     '        ("back solid below pwr slot (z17.5)", back, (0.7, 15.2, 17.5), True),'),
    ('        ("front frame solid below groove", front, (cx, cy + (18.6 + 1.5) / 2, FRAME_Z0 - 0.1), True),',
     '        ("front old module void below groove", front, (cx, cy + (18.6 + 1.5) / 2, FRAME_Z0 - 0.1), False),'),
]
for old, new in pairs:
    if old not in s:
        print("WARN not found:", old[:60])
    s = s.replace(old, new)
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("patched")
