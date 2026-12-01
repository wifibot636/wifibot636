# -*- coding: utf-8 -*-
"""_fix_v4_0_top2.py - declutter the top view labels (exact line-based edits)."""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(HERE, "make_template_v4_0.py")
lines = io.open(p, encoding="utf-8").read().split("\n")

DROP_KEYS = [
    "FPC 座候选 A (40,20)",
    "候选 B (30,20)",
    "窗口 35.6x18.6 R1",
    "面板 36.28x19.39（虚线）",
    "AA 32.35x17.39",
]
kept = []
dropped = 0
for ln in lines:
    if "pg.text(" in ln and any(k in ln for k in DROP_KEYS):
        dropped += 1
        continue
    kept.append(ln)
print("dropped", dropped)
io.open(p, "w", encoding="utf-8", newline="\n").write("\n".join(kept))
