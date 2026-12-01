# -*- coding: utf-8 -*-
"""_fix_v4_0_top.py - declutter the top view labels and swap the section z dims."""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(HERE, "make_template_v4_0.py")
s = io.open(p, encoding="utf-8").read()


def drop(substr):
    global s
    assert substr in s, "NOT FOUND: " + substr[:70]
    s = s.replace(substr, "", 1)


# drop the crowded in-view texts
drop('''    pg.text(fx(SCR_CX), fy(38.6), "窗口 35.6x18.6 R1（盖住 AA）", size=3.4, col=C_HOLE)''')
drop('''    pg.text(fx(SCR_CX), fy(21.0), "面板 36.28x19.39", size=3.3, col=C_REF)''')
drop('''    pg.text(fx(SCR_CX), fy(19.2), "AA 32.35x17.39", size=3.3, col=C_REF)''')
drop('''    pg.text(fx(43.0), fy(6.2), "候选 A (40,20) 路径 15.4+7.3", size=3.3, col=C_PCB)''')
drop('''    pg.text(fx(15.0), fy(4.6), "候选 B (30,20) 需 25.4 > 20.09", size=3.3, col=C_HOLE)''')
drop('''    pg.text(fx(35.0), fy(28.6), "屏仓 36.68x19.79（0.2 让位）", size=3.3, col=C_GRN)''')

# section: put the 20.0 dim (z0->20) above the 2.0 dim (z20->22)
s = s.replace('pg.dim_h(X(0.0), X(PAN_Z0), Y(40.0) - 6.0, "20.0", 3.8)',
              'pg.dim_h(X(0.0), X(PAN_Z0), Y(40.0) - 11.0, "20.0", 3.8)')
s = s.replace('pg.dim_h(X(PAN_Z0), X(22.0), Y(40.0) - 11.0, "2.0", 3.8)',
              'pg.dim_h(X(PAN_Z0), X(22.0), Y(40.0) - 6.0, "2.0", 3.8)')

io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("patched", p)
