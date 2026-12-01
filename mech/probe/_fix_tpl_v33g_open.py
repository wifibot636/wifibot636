# -*- coding: utf-8 -*-
"""_fix_tpl_v33g_open.py - draw the two left-wall openings along the wall (y extent)."""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(HERE, "make_template_v3_3g.py")
lines = io.open(p, encoding="utf-8").read().split("\n")
i0 = next(i for i, ln in enumerate(lines) if "for (wdt, hgt, cy) in (USBC, PWR):" in ln)
# the loop body is 4 lines (3 statements + maybe blank); find the next blank/def line
i1 = i0 + 1
while i1 < len(lines) and lines[i1].strip():
    i1 += 1
new = [
    "    # v3.3g: left-wall openings drawn ALONG the wall (true y extent, 1:1)",
    "    for (oy0, oy1, tlabel, ty) in ((2.9, 12.7, \"USB-C 9.8\", 8.0),",
    "                                    (11.6, 17.6, \"SW1 6.0\", 15.2)):",
    "        pg.line(fx(0.0), fy(oy0), fx(0.0), fy(oy1), C_HOLE, 1.3)",
    "        _dash(pg, fx(-1.8), fy(oy0), fx(0.0), fy(oy0), C_HOLE, 0.4)",
    "        _dash(pg, fx(-1.8), fy(oy1), fx(0.0), fy(oy1), C_HOLE, 0.4)",
    "        pg.text(fx(1.2), fy(ty), tlabel, size=3.0, col=C_HOLE)",
]
lines[i0:i1] = new
io.open(p, "w", encoding="utf-8", newline="\n").write("\n".join(lines))
print("replaced lines", i0 + 1, "-", i1)
