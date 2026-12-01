# -*- coding: utf-8 -*-
"""_fix_tpl_v33g_notes2.py - restore the notes list closing bracket."""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(HERE, "make_template_v3_3g.py")
lines = io.open(p, encoding="utf-8").read().split("\n")
i0 = next(i for i, ln in enumerate(lines) if ln.startswith("    notes = ["))
# find the last item of the list (the line before the pg.text loop)
i_end = i0
while i_end + 1 < len(lines) and lines[i_end + 1].strip().startswith('"'):
    i_end += 1
assert lines[i_end].rstrip().endswith('",'), lines[i_end]
lines.insert(i_end + 1, "    ]")
io.open(p, "w", encoding="utf-8", newline="\n").write("\n".join(lines))
print("inserted closing bracket after line", i_end + 1)
