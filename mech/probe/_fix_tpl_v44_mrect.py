# -*- coding: utf-8 -*-
"""_fix_tpl_v44_mrect.py - add a page-space rect helper and use it."""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(HERE, "make_template_v4_4.py")
s = io.open(p, encoding="utf-8").read()

if "def brect(" not in s:
    helper = (
        'def brect(pg, x0, y0, x1, y1, col=C_REF, w=0.35):\n'
        '    """Axis-aligned rectangle in page mm (x0<x1, y0<y1)."""\n'
        '    pg.rect(x0, y0, x1, y1, col, w)\n\n\n'
        'def draw_top(pg):'
    )
    s = s.replace("def draw_top(pg):", helper, 1)

s = s.replace("pg.mrect(", "brect(pg, ")
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("patched")
