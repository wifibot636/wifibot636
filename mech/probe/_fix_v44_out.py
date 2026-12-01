# -*- coding: utf-8 -*-
"""_fix_v44_out.py - point build_v4_4.py outputs at exports/_draft_v4_4."""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(HERE, "build_v4_4.py")
s = io.open(p, encoding="utf-8").read()
s = s.replace("exports/_draft_v4_2/draft_case_v4_4", "exports/_draft_v4_4/draft_case_v4_4")
s = s.replace('os.path.join(HERE, "exports", "_draft_v4_3")',
              'os.path.join(HERE, "exports", "_draft_v4_4")')
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("patched OUT")
