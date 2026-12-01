# -*- coding: utf-8 -*-
"""_fix_v4_1_layout.py - tidy labels/dims of the v4.1 template."""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(HERE, "make_template_v4_1.py")
s = io.open(p, encoding="utf-8").read()


def sub(old, new):
    global s
    assert old in s, "NOT FOUND: " + old[:60]
    s = s.replace(old, new, 1)


# title: separate right-hand "1:1" label, smaller title
sub('''    pg.text(FX - 2.0, 12.0,
            "c a r - e d c    V 4 . 1  屏仓草案（裸 FPC 屏 · 仅评审）      1 : 1 顶视模板",
            size=9.2, col=C_TXT)''',
    '''    pg.text(FX - 2.0, 12.0,
            "c a r - e d c    V 4 . 1  屏仓草案（裸 FPC 屏 · 仅评审）",
            size=9.2, col=C_TXT)
    pg.text(250.0, 12.0, "1 : 1 顶视模板", size=9.0, col=C_TXT)''')

# connector label below the keepout
sub('''    pg.text(fx(CONN[0]), fy(CONN_Y0) + 2.0, "FPC 座 6x8（口朝 -x）", size=3.2,
            col=C_PCB, ha="center")''',
    '''    pg.text(fx(CONN[0]), fy(CONN_Y0) + 4.6, "FPC 座 6x8（口朝 -x）", size=3.0,
            col=C_PCB, ha="center")''')

# badges away from the crowded right edge
sub('''    badge(pg, 1, fx(SCR_CX), fy(SCR_CY))
    badge(pg, 2, fx(FPC_EXIT[0]) + 1.6, fy(FPC_EXIT[1]))
    badge(pg, 3, fx(CONN[0]), fy(CONN[1]))
    badge(pg, 4, fx((RELIEF[0] + RELIEF[2]) / 2), fy(RELIEF[3]) + 3.4)''',
    '''    badge(pg, 1, fx(SCR_CX), fy(SCR_CY))
    badge(pg, 2, fx(FPC_EXIT[0]) - 1.2, fy(FPC_EXIT[1]) + 3.2)
    badge(pg, 3, fx(CONN[0]) + 1.6, fy(CONN[1]) - 4.2)
    badge(pg, 4, fx(RELIEF[2]) - 2.4, fy(RELIEF[3]) + 2.6)''')

# FPC exit label above the panel edge, not over the path
sub('''    pg.text(fx(CONN_X0) - 1.2, fy(CONN[1]) - 3.4, "FPC 出线（右短边）",
            size=3.2, col=C_GRN, ha="right")''',
    '''    pg.text(fx(FPC_EXIT[0]) - 1.0, fy(FPC_EXIT[1]) + 5.6, "FPC 出线（右短边）",
            size=3.0, col=C_GRN, ha="right")''')

# section: move its caption above, dims stacked at different offsets
sub('''    pg.dim_h(X(0.0), X(PAN_Z0), Y(H) - 3.0, "18.84", 3.8)''',
    '''    pg.dim_h(X(0.0), X(PAN_Z0), Y(H) - 3.2, "18.84", 3.6)''')
sub('''    pg.dim_h(X(PAN_Z0), X(PAN_Z1), Y(H) - 7.6, "1.56", 3.8)''',
    '''    pg.dim_h(X(PAN_Z0), X(PAN_Z1), Y(H) - 7.4, "1.56", 3.6)''')
sub('''    pg.dim_h(X(PLATE_Z0), X(22.0), Y(H) - 3.0, "1.5", 3.8)''',
    '''    pg.dim_h(X(PLATE_Z0), X(22.0), Y(H) - 11.4, "1.5", 3.6)''')
sub('''    pg.text(X(11.0), Y(0.0) + 5.0, "y-z 剖面（沿 +x 看；z 向右）", size=3.8, col=C_TXT)''',
    '''    pg.text(SX, Y(H) - 16.6, "y-z 剖面 1:1（沿 +x 看；z 向右）", size=3.8, col=C_TXT)''')

# keep the z-stack block clear of the section
sub("    kx, ky = 150.0, 92.0", "    kx, ky = 150.0, 96.0")

io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("patched")
