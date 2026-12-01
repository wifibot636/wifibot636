# -*- coding: utf-8 -*-
"""_fix_v43.py - fix report filename, rib inner edge and point checks."""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(HERE, "build_v4_3.py")
s = io.open(p, encoding="utf-8").read()


def sub(old, new, cnt=1):
    global s
    assert old in s, "NOT FOUND: " + old[:70]
    s = s.replace(old, new, cnt)


sub('os.path.join(PROBE, "draft_build_v4_2_report.json")',
    'os.path.join(PROBE, "draft_build_v4_3_report.json")')
sub('''RIB_W = 0.8                  # edge rib width (pocket shrunk by 0.8)''',
    '''RIB_W = 0.8                  # edge rib width (pocket shrunk by 0.8)
RIB_X0 = 51.1                # -x rib: 0.8 wide starting at the old bay edge (50.3)''')
sub('''    return m.rect(CONN_X0 + RIB_W, CONN_Y0 + RIB_W, CONN_X1, CONN_Y1 - RIB_W)''',
    '''    return m.rect(RIB_X0, CONN_Y0 + RIB_W, CONN_X1, CONN_Y1 - RIB_W)''')
# point checks: window solid outside groove, ribs at correct x, lid gap
sub('''        ("front window solid (+0.2 right)", front_A, (cx + 34.6 / 2 + 0.2, cy, 21.2), True),''',
    '''        ("front bezel solid left of groove", front_A, (cx - 19.0, cy, 21.2), True),''')
sub('''        ("front window solid (+0.2 top)", front_A, (cx, cy + 18.6 / 2 + 0.2, 21.2), True),''',
    '''        ("front bezel solid above groove", front_A, (cx, cy + 10.4, 21.2), True),''')
sub('''        ("front A rib band solid (-x edge)", front_A, (50.2, 27.15, 20.6), True),''',
    '''        ("front A rib band solid (-x edge)", front_A, (50.7, 27.15, 20.6), True),''')
sub('''        ("front B solid above relief (skin 2.4)", front_B, (50.2, 27.15, 20.6), True),''',
    '''        ("front B solid above relief (skin 2.4)", front_B, (50.7, 27.15, 20.6), True),''')
sub('"edge_ribs": {"width": RIB_W, "z": [RIB_Z0, RELIEF_A_Z1], "height": RIB_H,',
    '"edge_ribs": {"width": RIB_W, "x_inner_edge": RIB_X0, "z": [RIB_Z0, RELIEF_A_Z1], "height": RIB_H,')

io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("fixed build_v4_3.py")
