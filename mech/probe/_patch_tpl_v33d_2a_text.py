# -*- coding: utf-8 -*-
"""_patch_tpl_v33d_2a_text.py - replace remaining C319013 wording with 2a."""
import io
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(HERE, "make_template_v3_3d.py")
s = io.open(p, encoding="utf-8").read()

pairs = [
    ("            \"SW1 C319013 本体 12.7×6.7×6.4、内伸 x≤9.2、本体 y11.15-23.85（z 待 hw 定）、盘缘净 1.8；两柄转 90°、心 y9.0、朝 +y；刹车 x30、油门 x50。\",",
     "            \"SW1 定 2a：K3-1203S-E1（H0.7 贴片）+ P-MOS AO3401A 走 1A；开口待定 6.0×3.5；盘缘净 1.8；两柄转 90°、心 y9.0、朝 +y；刹车 x30、油门 x50。\","),
    ("        (\"9\", \"左壁 USB-C + 电源开关 C319013：开口 13.0(y)x6.5(z) @ y11-24 / z15-21.5（待定）\"),",
     "        (\"9\", \"左壁 USB-C + 电源开关 2a（K3-1203S-E1 + P-MOS）：开口待定 6.0(y)x3.5(z) @ y≈14 / z≈18.35\"),"),
    ("        \"开关开口 13.0(y)x6.5(z) @ y11-24 / z15-21.5：本版只记录，STL 未切（z 待定）\",",
     "        \"开关开口 待定 6.0(y)x3.5(z) @ y≈14.0 / z≈18.35：本版只记录，STL 未切（等 hw 柄 z/方向/行程）\","),
    ("        \"1. 本页为 v3.3d：SW1 换 C319013（本体 12.7×6.7×6.4，内伸 x≤9.2）；盘缘距其净 1.8。\",",
     "        \"1. 本页为 v3.3d：SW1 定 2a（K3-1203S-E1 H0.7 + AO3401A）；盘缘距其净 1.8。\","),
    ("        \"SW1 新包络 x2.5-9.2 / y11.15-23.85, z18-22 暂定；J1 净 0.5、盘缘净 1.8\",",
     "        \"SW1' 2a 本体 7.89×5.04×0.7 贴 PCB 面 z18-18.7（x 内伸待 hw）；盘缘净 1.8\","),
    ("        \"3. SW1 本体 z 起止待 hw 确认（6.4 高本体正装 z18→z24.4 超总厚 22，可能背装/换矮型）。\",",
     "        \"3. SW1' 柄 z/方向/行程与滑块帽几何待 hw；开口与 STL 均等该输入。\","),
]
for old, new in pairs:
    if old not in s:
        print("WARN missing:", old[:70])
    s = s.replace(old, new, 1)

io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("patched", p)
