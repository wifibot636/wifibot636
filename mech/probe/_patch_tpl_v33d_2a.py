# -*- coding: utf-8 -*-
"""_patch_tpl_v33d_2a.py - replace the A/B notes with the 2a switch notes."""
import io
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(HERE, "make_template_v3_3d.py")
s = io.open(p, encoding="utf-8").read()

old = '''        "7. 开口变体 A（正装矮型 ≤4mm）：13.0(y)×6.5(z) @ y11-24 / z15.0-21.5；未切。",
        "8. 开口变体 B（背装 SS-12D10L3）：13.0(y)×3.0(z) @ y11-24 / z10.5-13.5；未切；",
        "    注意 B 本体 x8.0-9.2 与电池 x≥8.0 叠 1.2 → 需电池右移≥1.4 或 hw 另定（待 hw）。",'''
new = '''        "7. SW1 定 2a 方案：K3-1203S-E1（H0.7 贴片）+ P-MOS AO3401A 走 1A；",
        "    开口缩为约 6.0(y)×3.5(z) @ y≈14 / z≈18.35（待定，等 hw 柄 z/方向/行程）。",
        "8. 新增打印滑块帽 4×3×2.5（圆角；扣 2.5×1 拨柄、行程 ~2mm 沿 y、出壁 1mm），单出 STL。",
        "9. Q2/R20 在板正面 SYS/VSYS 附近 → 待 hw 坐标后核对不顶前壳/屏模块。",'''
if old not in s:
    print("WARN old notes block not found")
    sys.exit(1)
s = s.replace(old, new, 1)
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("patched", p)
