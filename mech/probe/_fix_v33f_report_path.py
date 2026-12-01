# -*- coding: utf-8 -*-
"""_fix_v33f_report_path.py - write the report to build_v3_3f_report.json."""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(HERE, "build_v3_3f.py")
s = io.open(p, encoding="utf-8").read()
old = 'os.path.join(PROBE, "build_v3_3e_report.json")'
new = 'os.path.join(PROBE, "build_v3_3f_report.json")'
print("found:", old in s)
s = s.replace(old, new)
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("patched", p)
