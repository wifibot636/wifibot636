# -*- coding: utf-8 -*-
"""_patch_v42_slot2.py - drop the bogus bbox block from build_v4_2.py."""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(HERE, "build_v4_2.py")
lines = io.open(p, encoding="utf-8").read().split("\n")
out = []
skip = False
for ln in lines:
    if ln.strip().startswith('"bbox": {k:'):
        skip = True
        continue
    if skip:
        if ln.strip().endswith("},"):
            skip = False
        continue
    out.append(ln)
io.open(p, "w", encoding="utf-8", newline="\n").write("\n".join(out))
print("removed bbox block")
