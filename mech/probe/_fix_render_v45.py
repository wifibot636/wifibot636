# -*- coding: utf-8 -*-
"""_fix_render_v45.py - fix indentation and titles in render_v4_5.py."""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(HERE, "render_v4_5.py")
lines = io.open(p, encoding="utf-8").read().split("\n")
out = []
for ln in lines:
    if ln == 'r3.C.setdefault("foam", "#f0a04b")':
        ln = '    ' + ln
    out.append(ln)
s = "\n".join(out)
s = s.replace('"M2x3.5 自攻拧入 Ø4.6 吊柱（前壳）"', '"M2x4 自攻拧入 Ø4.6 吊柱（前壳）"')
s = s.replace('title="car-edc V4.4 屏仓草案（裸 FPC 屏 + 3D 打印压框）· 前壳移开 · NOT 1:1"',
              'title="car-edc V4.5 屏仓草案（0.9 压框 + 0.3 压缩泡棉）· 前壳移开 · NOT 1:1"')
s = s.replace('title="car-edc V4.4 屏仓 z 层叠（爆炸示意，z 放大）· NOT 1:1"',
              'title="car-edc V4.5 屏仓 z 层叠（爆炸示意，z 放大）· NOT 1:1"')
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("fixed")
