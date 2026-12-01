# -*- coding: utf-8 -*-
"""_fix_tpl_v33g_notes.py - restore note numbering after the row/notes mix-up."""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(HERE, "make_template_v3_3g.py")
lines = io.open(p, encoding="utf-8").read().split("\n")
i0 = next(i for i, ln in enumerate(lines) if ln.startswith("    notes = ["))
notes = [
    "1. 本页为 v3.3g 评审：J1 换非沉板 USB-C（C9900000202），壳体仅重切左壁 USB-C 开口；SW1 开口按批准值 y11.6-17.6。",
    "2. USB-C 开口 9.8(y)x3.8(z) @ y2.9-12.7 / z17.7-21.5；甲板区立面只到 z19.5，实际开口 17.7-19.5，其上方为开敞甲板（无残壁）。",
    "3. 左壁开关开口 6.0(y)x3.5(z) @ y11.6-17.6 / z17.8-21.3；与 USB-C 开口在 y11.6-12.7 重叠 → 合并为一处连续开口。",
    "4. SW1 本体 bbox x2.50-8.08 / y11.14-19.20，z18-19.4；盘缘距本体净 2.92。",
    "5. 拨柄中心 (5.3,15.2)、沿 y 行程 ~2.0（实物核）；滑块帽 5×3×2.5 单出 STL，扣柄、出壁 1.0、帽顶 z21.9（v3.3h 定稿）。",
    "6. 踏板本体心 y=9.0 使本体落在 PCB 上（y≥2.5），柄尖离屏框下沿 1.6。",
    "7. Q2 (6,28) / R20 (8.5,30) 正面 z18-19.1：均在屏模块投影（x≥10）之外，距屏框下沿 ≥1.4，不顶壳。",
    "8. 壳体（前/后壳）除左壁两个开口外与 v3.2-A 几何相同；两件 STL 水密复核通过。",
    "9. 滑块帽（v3.3h）等 MSK12C02 拨柄实测后出；本页仅评审，不打印壳体、不下单。",
]
end = next(i for i in range(i0 + 1, len(lines)) if lines[i].strip() == "]")
new = ["    notes = ["] + ['        "%s",' % n for n in notes]
lines[i0:end + 1] = new
io.open(p, "w", encoding="utf-8", newline="\n").write("\n".join(lines))
print("rewrote notes, %d lines" % len(notes))
