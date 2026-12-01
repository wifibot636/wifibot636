# -*- coding: utf-8 -*-
"""_fix_v4_1_section2.py - replace the cluttered section dims with a small text list."""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(HERE, "make_template_v4_1.py")
s = io.open(p, encoding="utf-8").read()


def sub(old, new):
    global s
    assert old in s, "NOT FOUND: " + old[:70]
    s = s.replace(old, new, 1)


sub('''    # element labels
    pg.text(X(9.2), Y(20.5), "电池 903040", size=3.4, col=C_TXT)
    pg.text(X(17.2), Y(24.5), "PCB", size=3.4, col=C_PCB)
    pg.text(X(19.0), Y(33.2), "FPC 座", size=3.2, col=C_PCB)
    pg.text(X(19.7), Y(21.0), "面板", size=3.4, col=C_TXT)
    pg.text(X(21.2), Y(17.2), "窗框+前板", size=3.2, col=C_TXT)''',
    '''    # z legend beside the section (avoids overlapping dimension text)
    tx = SX - 40.0
    ty = Y(H) - 2.0
    legend = [
        ("面板 1.56  z18.84-20.40", C_TXT),
        ("窗框 1.6  z20.40-22.0", C_TXT),
        ("FPC 座 1.4  z18.0-19.4", C_PCB),
        ("PCB 1.6  z16.4-18.0", C_PCB),
        ("电池 9.5  z6.6-16.1", C_TXT),
        ("后壳 1.5  z0-1.5", C_TXT),
    ]
    for i, (t, c) in enumerate(legend):
        pg.text(tx, ty + i * 4.6, t, size=3.5, col=c)''')

# remove the three overlapping z dims
sub('''    pg.dim_h(X(0.0), X(PAN_Z0), Y(H) - 3.2, "18.84", 3.6)''', '''    # (z values are listed beside the section)''')
sub('''    pg.dim_h(X(PAN_Z0), X(PAN_Z1), Y(H) - 7.4, "1.56", 3.6)''', '''''')
sub('''    pg.dim_h(X(PLATE_Z0), X(22.0), Y(H) - 11.4, "1.5", 3.6)''',
    '''    pg.dim_h(X(0.0), X(22.0), Y(0.0) + 6.0, "22.0", 3.8)''')

io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("patched")
