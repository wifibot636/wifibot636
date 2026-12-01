# -*- coding: utf-8 -*-
"""_fix_tpl_v43_names.py - rename output files to v4_3 inside make_template_v4_3.py."""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(HERE, "make_template_v4_3.py")
s = io.open(p, encoding="utf-8").read()
n = s.count("draft_v4_2_screen_bay_1to1")
s = s.replace("draft_v4_2_screen_bay_1to1", "draft_v4_3_screen_bay_1to1")
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("renamed", n, "occurrences")
