# -*- coding: utf-8 -*-
"""_fix_tpl_v33g_rows.py - merge the two left-wall opening rows into one line."""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(HERE, "make_template_v3_3g.py")
s = io.open(p, encoding="utf-8").read()
lines = s.split("\n")
new = ('        "左壁开口：USB-C 9.8x3.8 @ y2.9-12.7 / z17.7-21.5；'
       'SW1 6.0x3.5 @ y11.6-17.6；两孔 y11.6-12.7 合并（立面 17.7-19.5，上方开敞）",')
hits = [i for i, ln in enumerate(lines)
        if ln.strip().startswith('"左壁 USB-C 开口：9.8(y)x3.8(z)')]
assert len(hits) == 1, hits
lines[hits[0]] = new
io.open(p, "w", encoding="utf-8", newline="\n").write("\n".join(lines))
print("patched line", hits[0] + 1)
