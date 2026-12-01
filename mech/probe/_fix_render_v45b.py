# -*- coding: utf-8 -*-
"""_fix_render_v45b.py - v4.5 label text in the explode render."""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(HERE, "render_v4_5.py")
s = io.open(p, encoding="utf-8").read()


def sub(old, new, count=1):
    global s
    assert old in s, "NOT FOUND: " + old[:70]
    s = s.replace(old, new, count)


sub('"前壳窗框 1.04（窗口 34.6x18.6 R1 + 泡棉槽 0.5）"',
    '"前壳窗框 1.04（窗口 34.6x18.6 R1 + 0.2 遮光让位）"')
sub('"压框 36.4x19.5x1.2（开口 33x16 / 泡棉槽 0.5）"',
    '"0.9 压框 36.6x19.7（开口 33x16 / 0.3 泡棉槽 + 0.3 压缩泡棉）"')
sub('"裸屏面板 1.56（前面贴窗框背 20.96）"',
    '"裸屏面板 1.56（前表面贴窗框背 20.96）"')

io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("patched labels")
