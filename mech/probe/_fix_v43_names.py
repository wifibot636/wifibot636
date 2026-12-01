# -*- coding: utf-8 -*-
"""_fix_v43_names.py - rename v4.3 STL outputs."""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(HERE, "build_v4_3.py")
s = io.open(p, encoding="utf-8").read()
n = s.count("draft_case_v4_2_")
s = s.replace("draft_case_v4_2_", "draft_case_v4_3_")
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("renamed", n)
