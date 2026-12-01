# -*- coding: utf-8 -*-
"""_patch_tpl_v33d_2a_row.py - replace the SW1 envelope key-size row by pattern."""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(HERE, "make_template_v3_3d.py")
lines = io.open(p, encoding="utf-8").read().splitlines()

new_line = ('        "SW1\' 2a 本体 7.89×5.04×0.7 贴 PCB 面 z18-18.7（x 内伸待 hw）；'
            '盘缘净 1.8",')
done = False
for i, ln in enumerate(lines):
    st = ln.strip()
    if st.startswith('"SW1') and "x2.5-9.2" in ln:
        lines[i] = new_line
        done = True
        break
if not done:
    print("WARN row not found")
io.open(p, "w", encoding="utf-8", newline="\n").write("\n".join(lines) + "\n")
print("patched", p, "done", done)
