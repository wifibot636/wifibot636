# -*- coding: utf-8 -*-
"""derive_tpl_v42.py - derive the v4.2 draft template from the v4.1 script (line based)."""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = os.path.join(HERE, "make_template_v4_1.py")
dst = os.path.join(HERE, "make_template_v4_2.py")
s = io.open(src, encoding="utf-8").read()

subs = [
    ('os.path.join(HERE, "exports", "_draft_v4_1")',
     'os.path.join(HERE, "exports", "_draft_v4_2")'),
    ('"draft_v4_1_screen_bay_1to1.pdf"', '"draft_v4_2_screen_bay_1to1.pdf"'),
    ('"draft_v4_1_screen_bay_1to1.dxf"', '"draft_v4_2_screen_bay_1to1.dxf"'),
    ('"draft_v4_1_screen_bay_1to1.png"', '"draft_v4_2_screen_bay_1to1.png"'),
    ("PAN_W, PAN_H, PAN_T = 36.86, 19.75, 1.56",
     "PAN_W, PAN_H, PAN_T = 36.86, 19.75, 1.60"),
    ("PAN_Z0, PAN_Z1 = 18.84, 20.40", "PAN_Z0, PAN_Z1 = 18.84, 20.44"),
    ("PLATE_Z0, PLATE_Z1 = 20.5, 22.0", "PLATE_Z0, PLATE_Z1 = 20.44, 22.0"),
    ("CONN = (53.0, 28.0)", "CONN = (53.15, 27.15)"),
    ("CONN_X0, CONN_X1 = 50.0, 56.0", "CONN_X0, CONN_X1 = 49.9, 56.4"),
    ("CONN_Y0, CONN_Y1 = 24.0, 32.0", "CONN_Y0, CONN_Y1 = 22.4, 31.9"),
    ("CONN_H = 1.4", "CONN_H = 2.0"),
    ("RELIEF = (49.6, 23.4, 56.2, 32.6)", "RELIEF = (49.9, 22.4, 56.4, 31.9)"),
    ("CH_X0, CH_X1 = 48.43, 50.0", "CH_X0, CH_X1 = 48.43, 49.9"),
    ("CH_Y0, CH_Y1 = 26.0, 28.6", "CH_Y0, CH_Y1 = 25.6, 28.9"),
    ('"c a r - e d c    V 4 . 1  屏仓草案（裸 FPC 屏 · 仅评审）"',
     '"c a r - e d c    V 4 . 2  屏仓草案（裸 FPC 屏 · 仅评审）"'),
]
for old, new in subs:
    if old not in s:
        print("WARN not found:", old[:70])
    s = s.replace(old, new)

lines = s.split("\n")
out = []
for ln in lines:
    st = ln.strip()
    if st.startswith('"LCM 36.86x19.75x1.56'):
        out.append('            "LCM 36.86x19.75（玻璃 max 1.60）；AA 32.83x17.65；窗口 34.6x18.6 R1（遮光边 0.89/0.48）；窗框 20.44-22.0（1.56）+ 背面 0.5 泡棉槽。",')
    elif st.startswith('"FPC 21.0 / 8P-0.5 从右侧短边出'):
        out.append('            "FPC 21.0 / 8P-0.5 右短边出 → 竖槽 x48.43-49.9（宽 1.47、高 2.44）→ 座 case x49.9-56.4 / y22.4-31.9（H2.0、口朝 -x）。",')
    elif st.startswith('"FPC 弯折 2.4  z18.0-20.4'):
        out.append('        "FPC 空间 2.44  z18.0-20.44（竖槽/连接器让位）",')
    elif st.startswith('"裸屏面板 1.56  z18.84-20.40'):
        out.append('        "裸屏面板 1.60  z18.84-20.44（前面 20.44 贴 0.1 胶）",')
    elif st.startswith('"前壳窗框 1.6  z20.40-22.0'):
        out.append('        "前壳窗框 1.56  z20.44-22.0，背面泡棉槽 0.5 深",')
        out.append('        "泡棉槽 0.5  z20.44-20.94（窗+0.2..+3.0 环）",')
    elif st.startswith('"FPC 长度 21.0 vs 需求约 4'):
        out.append('        "FPC 21.0：余量在面板背面 0.84 间隙内平铺 S 折（见放大图）",')
    elif st.startswith('"2. 前壳改动仅两处'):
        out.append('        "2. 前壳改动三处：① 窗口 34.5x18.5 → 34.6x18.6 R1 ② 连接器让位槽 x49.9-56.4 / y22.4-31.9 / z18.0-20.2（H2.0 座）③ 窗框背面 0.5 深泡棉槽（窗+0.2..+3.0 环）。",')
    elif st.startswith('"3. 面板用 0.1 双面胶'):
        out.append('        "3. 面板 0.1 双面胶 + 泡棉槽内 0.5 泡棉压到窗框背面 z20.44；窗框 20.44-22.0（1.56）。",')
    elif st.startswith('"4. FPC 出右短边'):
        out.append('        "4. FPC 出右短边（x48.43）→ 竖槽 x48.43-49.9（宽 1.47、高 2.44）→ 座（口朝 -x）；21mm 余量在面板背面平铺 S 折。",')
    elif st.startswith('"5. 实物若出线在另一短边'):
        out.append('        "5. 出线边固定右短边；若实物反了只转 180° 装配 + 固件转图，不改布局。",')
    elif st.startswith('"7. 待 hw 确认：FPC 座'):
        out.append('        "7. 座按 HC-FPC-0.5-8P-FH20 9.15x6.14xH2.0 建模；待 hw 最终包络 ±0.2 再微调。",')
    else:
        out.append(ln)
s = "\n".join(out)

# foam groove ring in the top view
anchor = "    # PCB (55x35) + FPC connector keepout"
groove = ("    # foam groove ring (window +0.2 .. +3.0), 0.5 deep in the frame back\n"
          "    rrect(pg, fx(SCR_CX), fy(SCR_CY), WIN_W + 3.0, WIN_H + 3.0, WIN_R + 1.5,\n"
          "          C_DIM, 0.3, dashed=True)\n"
          "    rrect(pg, fx(SCR_CX), fy(SCR_CY), WIN_W + 0.2, WIN_H + 0.2, WIN_R,\n"
          "          C_DIM, 0.3, dashed=True)\n\n")
if anchor in s:
    s = s.replace(anchor, groove + anchor, 1)
else:
    print("WARN: groove anchor missing")

# notes: replace item 6 wording about foam/adhesive
s = s.replace('"6. 窗框 20.40-22.0 = 1.6 mm"', '"6. 窗框 20.44-22.0 = 1.56 mm"')

io.open(dst, "w", encoding="utf-8", newline="\n").write(s)
print("written", dst, len(s), "chars")
