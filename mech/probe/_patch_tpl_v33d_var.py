# -*- coding: utf-8 -*-
"""_patch_tpl_v33d_var.py - add opening variant A/B notes to the v3.3d template."""
import io
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(HERE, "make_template_v3_3d.py")
s = io.open(p, encoding="utf-8").read()

old_tail = '''        "6. STL 暂不重切开关开口：等 hw 定 SW1 安装 z 后再出 v3.3d 最终壳体。",
    ]'''
new_tail = '''        "6. STL 暂不重切开关开口：等 hw 定 SW1 安装 z 后再出 v3.3d 最终壳体。",
        "7. 开口变体 A（正装矮型 ≤4mm）：13.0(y)×6.5(z) @ y11-24 / z15.0-21.5；未切。",
        "8. 开口变体 B（背装 SS-12D10L3）：13.0(y)×3.0(z) @ y11-24 / z10.5-13.5；未切；",
        "    注意 B 本体 x8.0-9.2 与电池 x≥8.0 叠 1.2 → 需电池右移≥1.4 或 hw 另定（待 hw）。",
    ]'''
if old_tail not in s:
    print("WARN notes tail not found")
    sys.exit(1)
s = s.replace(old_tail, new_tail, 1)

# 9 note lines: move the block up a bit and tighten spacing so it clears the ruler
s = s.replace("    nx, ny = 150.0, 159.0", "    nx, ny = 150.0, 148.0")
s = s.replace("        pg.text(nx, ny + 5.4 + i * 4.8, s, size=4.0, col=C_TXT)",
              "        pg.text(nx, ny + 5.4 + i * 4.6, s, size=3.9, col=C_TXT)")

io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("patched", p)
