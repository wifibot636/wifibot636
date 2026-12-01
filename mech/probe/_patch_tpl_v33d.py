# -*- coding: utf-8 -*-
"""_patch_tpl_v33d.py - derive make_template_v3_3d.py from the v3.3b template."""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(HERE, "make_template_v3_3b.py")
DST = os.path.join(HERE, "make_template_v3_3d.py")

s = io.open(SRC, encoding="utf-8").read()
subs = []


def sub(old, new):
    subs.append((old, new))


sub("ENC_PAD_R = 7.72                      # hw-eda v0.3g: pad ring radius",
    "ENC_PAD_R = 7.80                      # Lead m02511: pad ring r7.8")

sub('"c a r - e d c    V 3 . 3 b 左盘竖踏（已避左壁连接器 · 仅评审）"',
    '"c a r - e d c    V 3 . 3 d 左盘竖踏（SW1 待定 z · 仅评审）"')

sub('"壳体沿用 v3.2-A（几何未改），本页只核对左盘 + 竖踏布局。", size=5.0, col=C_TXT)',
    '"壳体沿用 v3.2-A（几何未改）；本页核对左盘 + 竖踏 + 新 SW1 包络 / 开口。", size=5.0, col=C_TXT)')

sub('"盘心 (18.25,8.7)，盘缘 x11.0-25.5；避左壁 J1 本体（x≤8.5）净 2.5、"',
    '"盘心 (18.25,8.7)，盘缘 x11.0-25.5；J1 本体（x≤8.5）净 2.5；"')
sub('"SW1 本体（x≤6.3，1A 型待定）净 4.7；两柄转 90°、心 y9.0、朝 +y；刹车 x30、油门 x50。",',
    '"SW1 C319013 本体 12.7×6.7×6.4、内伸 x≤9.2、本体 y11.15-23.85（z 待 hw 定）、盘缘净 1.8；'
    '两柄转 90°、心 y9.0、朝 +y；刹车 x30、油门 x50。",')

sub('("9", "左壁 USB-C + 电源开关（壳体不变）"),',
    '("9", "左壁 USB-C + 电源开关 C319013：开口 13.0(y)x6.5(z) @ y11-24 / z15-21.5（待定）"),')

sub('"盘：盘缘 x11.0-25.5 / y1.45-15.95；距屏框下沿 0.55；距 J1 净 2.5、距 SW1 净 4.7",',
    '"盘：盘缘 x11.0-25.5 / y1.45-15.95；距屏框下沿 0.55；距 J1 净 2.5、距 SW1 净 1.8",')
sub('"编码器本体 rot90 x13.25-23.25 / y3.15-14.25；焊盘环 r7.72（keepout 外 0.17）",',
    '"编码器本体 rot90 x13.25-23.25 / y3.15-14.25；焊盘环 r7.8（keepout 外 0.17）",')
sub('"SWD 窗 / RGB / 电池 / 喇叭 / 螺丝孔：壳体不变，按 v3.2-A 保留",',
    '"SW1 新包络 x2.5-9.2 / y11.15-23.85，z18-22 暂定：J1 净 0.5、盘缘净 1.8",\n'
    '        "开关开口 13.0(y)x6.5(z) @ y11-24 / z15-21.5：本版只记录，STL 未切（z 待定）",\n'
    '        "SWD 窗 / RGB / 电池 / 喇叭 / 螺丝孔：壳体不变，按 v3.2-A 保留",')

sub('"1. 本页为 v3.3b/c：拨轮左移后避 J1 本体（x≤8.5）净 2.5、SW1 本体（x≤6.3）净 4.7。",',
    '"1. 本页为 v3.3d：SW1 换 C319013（本体 12.7×6.7×6.4，内伸 x≤9.2）；盘缘距其净 1.8。",')
sub('"3. 盘心 x 由 v3.3 的 9.0 移到 18.25：盘缘须离 SW1 本体至少 0.5（hw 实件 x≤6.3，余量 4.7）。",',
    '"3. SW1 本体 z 起止待 hw 确认（6.4 高本体正装 z18→z24.4 超总厚 22，可能背装/换矮型）。",')
sub('"5. 长柄为打印件：柄长/支点/行程（2-3mm）需实物确认后再定最终板位。",',
    '"5. 长柄为打印件：柄长/支点/行程（2-3mm）需实物确认后再定最终板位。",\n'
    '        "6. STL 暂不重切开关开口：等 hw 定 SW1 安装 z 后再出 v3.3d 最终壳体。",')

sub('top_template_1to1_v3_3b.pdf', 'top_template_1to1_v3_3d.pdf')
sub('top_template_1to1_v3_3b.png', 'top_template_1to1_v3_3d.png')
sub('top_template_1to1_v3_3b.dxf', 'top_template_1to1_v3_3d.dxf')

# draw the new switch opening extents on the left wall (top view: y11..24 at x=1.5)
sub('''    pg.line(fx(1.5), fy(11.0), fx(1.5), fy(24.0), C_HOLE, 0.4, "[0.9 0.9] 0")''',
    '')  # idempotence guard (not present)
sub('''    # screws + left wall ports''',
    '''    # v3.3d: switch opening extents on the left wall (13.0 along y, z pending)
    pg.line(fx(1.5), fy(11.0), fx(1.5), fy(24.0), C_HOLE, 0.5, "[0.9 0.9] 0")
    pg.line(fx(0.0), fy(11.0), fx(1.5), fy(11.0), C_HOLE, 0.4, "[0.9 0.9] 0")
    pg.line(fx(0.0), fy(24.0), fx(1.5), fy(24.0), C_HOLE, 0.4, "[0.9 0.9] 0")

    # screws + left wall ports''')

for old, new in subs:
    if old and old not in s and old != "":
        print("WARN pattern not found:", old[:60])
        continue
    if old:
        s = s.replace(old, new)

io.open(DST, "w", encoding="utf-8", newline="\n").write(s)
print("written", DST, len(s), "chars")
