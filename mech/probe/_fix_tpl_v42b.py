# -*- coding: utf-8 -*-
"""_fix_tpl_v42b.py - drop stray caption, update note 1 to v4.2/FH20."""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(HERE, "make_template_v4_2.py")
lines = io.open(p, encoding="utf-8").read().split("\n")
out = []
for ln in lines:
    st = ln.strip()
    if st.startswith('pg.text(fx(SCR_CX), fy(0.0) + 17.0, "y-z 剖面见右"'):
        continue
    if st.startswith('"1. 本页为 v4.1 屏仓草案'):
        out.append('        "1. 本页为 v4.2 屏仓草案（FH20 定稿 → A 深槽 z18-21，槽沿 0.8 加强带；只评审、不打印壳体、不下单）。",')
        continue
    if st.startswith('"3. 窗框 0.5 双面胶'):
        out.append('        "3. 窗框背面 0.5 深泡棉槽（窗+0.2..+3.0 环）；面板 1.60 预留；窗框 20.44-22.0（1.56）。",')
        continue
    out.append(ln)
io.open(p, "w", encoding="utf-8", newline="\n").write("\n".join(out))
print("patched")
