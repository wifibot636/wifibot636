# -*- coding: utf-8 -*-
"""_fix_tpl_v45_screw_text.py - finish M2x3.0 wording in the v4.5 template."""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(HERE, "make_template_v4_5.py")
s = io.open(p, encoding="utf-8").read()

pairs = [
    ("；2×M2×4 自攻。", "；2×M2×3.0 自攻（导孔至 21.9）。"),
    ('"螺钉 2×M2×4 自攻，咬合 1.56（0.9 压框 + 1.56 柱 = 2.46）"',
     '"螺钉 2×M2×3.0（螺纹 18.7-21.7，导孔 21.9，留 0.1 顶皮）"'),
]
for old, new in pairs:
    if old in s:
        s = s.replace(old, new, 1)
    else:
        print("WARN not found:", old[:50])

anchor = '"5. 若折弯困难：窗框 1.04 → 0.9（净空 1.54），复核强度与 0.2 让位。"'
if anchor in s and "6. M2×3.0" not in s:
    s = s.replace(anchor,
                  anchor + '\n        "6. M2×3.0 螺纹 18.7–21.7，导孔 21.9；若换 M2×2.5 可不加深导孔（仍 21.4）。"', 1)

io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("patched")
