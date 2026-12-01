# -*- coding: utf-8 -*-
"""_fix_v4_1_colors.py - replace leftover hex colours with fitz-compatible tuples."""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(HERE, "make_template_v4_1.py")
s = io.open(p, encoding="utf-8").read()
pairs = [
    ('"#12354f", 0.5)', '(0.07, 0.21, 0.31), 0.5)'),
    ('"#f2f2f2"', '(0.94, 0.94, 0.94)'),
]
for old, new in pairs:
    if old in s:
        s = s.replace(old, new)
        print("replaced", old[:20])
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("done")
