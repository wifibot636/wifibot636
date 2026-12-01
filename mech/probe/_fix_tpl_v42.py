# -*- coding: utf-8 -*-
"""_fix_tpl_v42.py - fix header/legend/section labels of the v4.2 template."""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(HERE, "make_template_v4_2.py")
s = io.open(p, encoding="utf-8").read()
lines = s.split("\n")
out = []
for ln in lines:
    st = ln.strip()
    if st.startswith('"LCM 36.86x19.75（玻璃 max 1.60）'):
        out.append('            "LCM 36.86x19.75（玻璃 max 1.60）；AA 32.83x17.65；窗口 34.6x18.6 R1；窗框 20.44-22.0（1.56）+ 0.5 泡棉槽。",')
    elif st.startswith('"FPC 21.0 / 8P-0.5 右短边出'):
        out.append('            "FPC 21.0 / 8P-0.5 右短边出 → 竖槽 x48.43-49.9 → 座 x49.9-56.4 / y22.4-31.9（H2.0，口朝 -x）。",')
    elif st.startswith('("面板 1.56  z18.84-20.40"'):
        out.append('        ("面板 1.60  z18.84-20.44", C_TXT),')
    elif st.startswith('("窗框 1.6  z20.40-22.0"'):
        out.append('        ("窗框 1.56  z20.44-22.0", C_TXT),')
    elif st.startswith('("FPC 座 1.4  z18.0-19.4"'):
        out.append('        ("FPC 座 H2.0  z18.0-20.0", C_PCB),')
    elif st.startswith('("后壳 1.5  z0-1.5"'):
        out.append('        ("泡棉槽 0.5  z20.44-20.94", C_DIM),')
        out.append('        ("后壳 1.5  z0-1.5", C_TXT),')
    elif st.startswith('"2. 前壳改动三处'):
        out.append('        "2. 前壳改动三处：① 窗口→34.6x18.6 R1 ② 连接器让位槽 x49.9-56.4 / y22.4-31.9 / z18.0-20.2（",')
        out.append('        "   H2.0 座）③ 窗框背面 0.5 深泡棉槽（窗+0.2..+3.0 环）。",')
    else:
        out.append(ln)
s = "\n".join(out)

# legend caption: avoid the stray section caption colliding -> move section caption
s = s.replace('pg.text(SX, Y(H) - 17.4, "y-z 剖面 1:1（沿 +x 看；z 向右）", size=3.6, col=C_TXT)',
              'pg.text(SX, Y(H) - 1.8, "y-z 剖面 1:1（沿 +x 看；z 向右）", size=3.4, col=C_TXT)')
# legend block a little lower to clear the caption
s = s.replace("    lx, ly = 20.0, 88.0", "    lx, ly = 20.0, 92.0")

io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("patched")
