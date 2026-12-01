# -*- coding: utf-8 -*-
"""_fix_v33e_checks2.py - adjust the two opening probe points."""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(HERE, "build_v3_3e.py")
s = io.open(p, encoding="utf-8").read()
pairs = [
    ('("front power opening open", front, (0.7, 15.2, 19.5), False),',
     '("front power opening open", front, (0.7, 15.2, 19.0), False),'),
    ('("front frame above opening solid", front, (1.0, 15.2, 21.7), True),',
     '("front frame above opening solid", front, (1.0, 17.5, 21.7), True),'),
]
for old, new in pairs:
    if old not in s:
        print("WARN:", old[:50])
    s = s.replace(old, new, 1)
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("patched")
