# -*- coding: utf-8 -*-
"""_fix_v4_1_top3.py - remove crowded in-view labels, move badges."""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(HERE, "make_template_v4_1.py")
s = io.open(p, encoding="utf-8").read()


def sub(old, new):
    global s
    assert old in s, "NOT FOUND: " + old[:70]
    s = s.replace(old, new, 1)


sub('''    pg.text(fx(FPC_EXIT[0]) - 1.0, fy(FPC_EXIT[1]) + 5.6, "FPC 出线（右短边）",
            size=3.0, col=C_GRN, ha="right")''', '''''')
sub('''    pg.text(fx(CONN[0]), fy(CONN_Y0) + 4.6, "FPC 座 6x8（口朝 -x）", size=3.0,
            col=C_PCB, ha="center")''', '''''')
sub('''    pg.text(fx(RELIEF[0]) + 0.6, fy(RELIEF[3]) + 1.6, "前壳新增：连接器让位槽",
            size=3.0, col=C_HOLE)''',
    '''    pg.text(fx(RELIEF[0]) - 0.4, fy(RELIEF[3]) - 1.4, "前壳新增让位槽",
            size=2.9, col=C_HOLE)''')
sub('''    badge(pg, 2, fx(FPC_EXIT[0]) - 1.2, fy(FPC_EXIT[1]) + 3.2)
    badge(pg, 3, fx(CONN[0]) + 1.6, fy(CONN[1]) - 4.2)
    badge(pg, 4, fx(RELIEF[2]) - 2.4, fy(RELIEF[3]) + 2.6)''',
    '''    badge(pg, 2, fx(FPC_EXIT[0]), fy(FPC_EXIT[1]) + 2.4, 1.5)
    badge(pg, 3, fx(CONN_X1) + 2.2, fy(CONN[1]) + 0.0, 1.5)
    badge(pg, 4, fx(RELIEF[2]) + 2.0, fy(RELIEF[3]) + 1.2, 1.5)''')

io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("patched")
