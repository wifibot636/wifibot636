# -*- coding: utf-8 -*-
"""_derive_render_v43.py - render_v4_3.py from render_v4_2.py."""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = os.path.join(HERE, "render_v4_2.py")
dst = os.path.join(HERE, "render_v4_3.py")
s = io.open(src, encoding="utf-8").read()


def sub(old, new):
    global s
    assert old in s, "NOT FOUND: " + old[:70]
    s = s.replace(old, new, 1)


sub('"""render_v4_2.py - review renders for the v4.2 screen-bay draft.',
    '"""render_v4_3.py - review renders for the v4.3 screen-bay draft (raised panel).')
s = s.replace('draft_render_v4_2_iso.png', 'draft_render_v4_3_iso.png')
s = s.replace('draft_render_v4_2_explode.png', 'draft_render_v4_3_explode.png')
sub('OUT = os.path.join(EXPORTS, "_draft_v4_2")', 'OUT = os.path.join(EXPORTS, "_draft_v4_3")')
sub('PAN_Z0, PAN_Z1 = 18.84, 20.44', 'PAN_Z0, PAN_Z1 = 19.40, 20.96')
sub('FRAME_Z0, FRAME_Z1 = 20.44, 22.0', 'FRAME_Z0, FRAME_Z1 = 20.96, 22.0')
sub('draft_case_v4_2_A_back_shell.STL', 'draft_case_v4_3_A_back_shell.STL')
sub('draft_case_v4_2_A_front_shell.STL', 'draft_case_v4_3_A_front_shell.STL')
sub('"裸屏面板 36.86x19.75x1.60（z18.84-20.44）"', '"裸屏面板 36.86x19.75x1.56（z19.40-20.96）"')
sub('"面板背面贴前壳窗框 20.44（0.5 泡棉槽）"', '"面板背面贴前壳窗框 20.96（0.5 泡棉槽）"')
sub('title="car-edc V4.2 屏仓草案（裸 FPC 屏 / FH20 深槽 A）· 前壳移开 · NOT 1:1"',
    'title="car-edc V4.3 屏仓草案（裸 FPC 屏 / 面板抬高 19.40-20.96）· 前壳移开 · NOT 1:1"')
sub('"裸屏面板 1.60（前面贴窗框背 20.44）"', '"裸屏面板 1.56（前面贴窗框背 20.96）"')
sub('"前壳窗框 1.56（窗口 34.6x18.6 R1 + 泡棉槽 0.5）"', '"前壳窗框 1.04（窗口 34.6x18.6 R1 + 泡棉槽 0.5）"')
sub('title="car-edc V4.2 屏仓 z 层叠（爆炸示意，z 放大）· NOT 1:1"',
    'title="car-edc V4.3 屏仓 z 层叠（爆炸示意，z 放大）· NOT 1:1"')

io.open(dst, "w", encoding="utf-8", newline="\n").write(s)
print("wrote", dst)
