# -*- coding: utf-8 -*-
"""_fix_v4_1_section.py - cleaner y-z section for the v4.1 draft."""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(HERE, "make_template_v4_1.py")
s = io.open(p, encoding="utf-8").read()


def sub(old, new):
    global s
    assert old in s, "NOT FOUND: " + old[:70]
    s = s.replace(old, new, 1)


sub('''    # FPC bend (diaphragm) in the side slot
    line(pg, X(19.2), Y(27.25), X(19.2), Y(26.2), C_GRN, 1.2)
    line(pg, X(19.2), Y(26.2), X(19.6), Y(25.4), C_GRN, 1.2)''',
    '''    # FPC connector (case x50..56 / y24..32) seen edge-on -> a small box at z18..19.4
    rect(pg, X(18.0), Y(32.0), X(19.4), Y(24.0), C_PCB, 0.5)
    # element labels
    pg.text(X(9.2), Y(20.5), "电池 903040", size=3.4, col=C_TXT)
    pg.text(X(17.2), Y(24.5), "PCB", size=3.4, col=C_PCB)
    pg.text(X(19.0), Y(33.2), "FPC 座", size=3.2, col=C_PCB)
    pg.text(X(19.7), Y(21.0), "面板", size=3.4, col=C_TXT)
    pg.text(X(21.2), Y(17.2), "窗框+前板", size=3.2, col=C_TXT)''')

# window edges of the plate: only the front face edge is needed
sub('''    # window opening in the plate (draw two edges)
    line(pg, X(PLATE_Z0), Y(SCR_CY + WIN_H / 2), X(PLATE_Z1), Y(SCR_CY + WIN_H / 2), C_HOLE, 0.6)
    line(pg, X(PLATE_Z0), Y(SCR_CY - WIN_H / 2), X(PLATE_Z1), Y(SCR_CY - WIN_H / 2), C_HOLE, 0.6)''',
    '''    # window opening (drawn on the inner face of the plate)
    line(pg, X(PLATE_Z0), Y(SCR_CY + WIN_H / 2), X(PLATE_Z0), Y(SCR_CY - WIN_H / 2), C_HOLE, 0.8)''')

# section caption position
sub('''    pg.text(SX, Y(H) - 16.6, "y-z 剖面 1:1（沿 +x 看；z 向右）", size=3.8, col=C_TXT)''',
    '''    pg.text(SX, Y(H) - 17.4, "y-z 剖面 1:1（沿 +x 看；z 向右）", size=3.6, col=C_TXT)''')

io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("patched")
