# -*- coding: utf-8 -*-
"""_fix_v4_0_layout.py - fix header width, section position and text block spacing."""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(HERE, "make_template_v4_0.py")
s = io.open(p, encoding="utf-8").read()


def sub(old, new):
    global s
    assert old in s, "NOT FOUND: " + old[:70]
    s = s.replace(old, new, 1)


# 1) shorter header lines (fit inside the A4 width)
sub('''    pg.text(FX - 2.0, 21.0,
            "面板 36.28x19.39x1.4（横放），AA 32.35x17.39；窗口 35.6x18.6 R1；"
            "面板 z20.0-21.4，FPC 弯折空间 z18-20（2.0mm，r0.8）。", size=4.4, col=C_DIM)''',
    '''    pg.text(FX - 2.0, 21.0,
            "面板 36.28x19.39x1.4 横放；AA 32.35x17.39；窗口 35.6x18.6 R1（z20.0-21.4）；"
            "FPC 弯折空间 z18-20 = 2.0（r0.8）。", size=3.9, col=C_DIM)''')
sub('''    pg.text(FX - 2.0, 24.6,
            "FPC 从面板短边（x48.14）出，沿右内侧向下再折向板顶；"
            "座建议 (40,20)（路径≈15.4 + 弯折）；若座在居中 (30,20) 需 25.4>20.09 不可行。", size=4.4, col=C_DIM)''',
    '''    pg.text(FX - 2.0, 24.6,
            "FPC 短边(x48.14)出 → 下折 → 板顶座；座建议 (40,20) 路径15.4；"
            "座居中 (30,20) 需 25.4 > 20.09 不可行。", size=3.9, col=C_DIM)''')
sub('''            "c a r - e d c    V 4 . 0  屏仓草案（FPC 裸屏 · 仅评审 · 不打印不下单）"
            "    1 : 1 顶视模板", size=9.6, col=C_TXT)''',
    '''            "c a r - e d c    V 4 . 0  屏仓草案（FPC 裸屏 · 仅评审）"
            "        1 : 1 顶视模板", size=9.2, col=C_TXT)''')

# 2) move the y-z section down into the free band (page y 46..92)
sub("    ox, oy = 152.0, 62.0          # z0 at ox, y0 at oy (page mm), 1:1",
    "    ox, oy = 152.0, 92.0          # z0 at ox, y0 at oy (page mm), 1:1")
sub('    pg.dim_h(X(0.0), X(PAN_Z0), Y(0.0) + 7.0, "20.0", 4.0)',
    '    pg.dim_h(X(0.0), X(PAN_Z0), Y(40.0) - 6.0, "20.0", 3.8)')
sub('    pg.dim_h(X(PAN_Z0), X(22.0), Y(0.0) + 13.0, "2.0", 4.0)',
    '    pg.dim_h(X(PAN_Z0), X(22.0), Y(40.0) - 11.0, "2.0", 3.8)')
sub('    pg.text(ox, oy + 8.0, "y-z 剖面 1:1（沿 +x 看；厚度方向 z 向右）", size=4.0,\n            col=C_TXT)',
    '    pg.text(ox, oy + 5.0, "y-z 剖面 1:1（沿 +x 看；z 向右）", size=3.8, col=C_TXT)')

# 3) z-stack rows + notes lower / tighter
sub("    kx, ky = 152.0, 100.0", "    kx, ky = 152.0, 106.0")
sub("        pg.text(kx, ky + 5.2 + i * 4.3, s, size=3.8, col=C_TXT)",
    "        pg.text(kx, ky + 5.2 + i * 3.9, s, size=3.6, col=C_TXT)")
sub("    nx, ny = 152.0, 156.0", "    nx, ny = 152.0, 152.0")
sub("        pg.text(nx, ny + 5.2 + i * 4.4, s, size=3.8, col=C_TXT)",
    "        pg.text(nx, ny + 5.2 + i * 4.0, s, size=3.6, col=C_TXT)")

io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("patched", p)
