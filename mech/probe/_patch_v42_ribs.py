# -*- coding: utf-8 -*-
"""_patch_v42_ribs.py - add the A-variant edge ribs (local 1.5 mm skin) and fix checks."""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(HERE, "build_v4_2.py")
s = io.open(p, encoding="utf-8").read()


def sub(old, new):
    global s
    assert old in s, "NOT FOUND: " + old[:70]
    s = s.replace(old, new, 1)


sub('''RELIEF_B_Z1 = 19.4           # low-profile H<=1.3''',
    '''RELIEF_B_Z1 = 19.4           # low-profile H<=1.3
RIB_W = 0.8                  # A-variant edge band width (skin 1.0 -> 1.5)
RIB_Z0 = 20.5                # A-variant edge band underside (= 22.0 - 1.5)''')

sub('''def conn_relief(x0=CONN_X0, x1=CONN_X1, y0=CONN_Y0, y1=CONN_Y1, z1=RELIEF_A_Z1):
    return m.rect(x0, y0, x1, y1)''',
    '''def conn_relief(x0=CONN_X0, x1=CONN_X1, y0=CONN_Y0, y1=CONN_Y1):
    return m.rect(x0, y0, x1, y1)


def conn_relief_inner():
    """A-variant: pocket shrunk by RIB_W on the -x / -y / +y edges, so the
    remaining 0.8 wide bands keep a 1.5 mm thick skin (z20.5-22.0)."""
    return m.rect(CONN_X0 + RIB_W, CONN_Y0 + RIB_W, CONN_X1, CONN_Y1 - RIB_W)''')

sub('''        if CONN_Z0 <= z < relief_z1:
            r = m.d(r, conn_relief())''',
    '''        if CONN_Z0 <= z < relief_z1:
            if relief_z1 > RIB_Z0 and z >= RIB_Z0:
                r = m.d(r, conn_relief_inner())   # thin-skin zone: ribs keep 1.5
            else:
                r = m.d(r, conn_relief())''')

sub('''        ("front frame right of slot solid", front_A, (50.2, 25.0, 20.9), True),
        ("front slot left wall solid", front_A, (48.2, 27.25, 19.0), True),''',
    '''        ("front A rib band solid (skin 1.5)", front_A, (50.2, 27.15, 20.75), True),
        ("front A lid gap open (centre)", front_A, (53.0, 27.15, 20.75), False),
        ("front B rib zone open (skin 2.6)", front_B, (50.2, 27.15, 20.75), False),
        ("front slot area open at z19.0", front_A, (48.2, 27.25, 19.0), False),''')

sub('''"front_skin_above": round(22.0 - RELIEF_A_Z1, 3),
                            "note": "flip lid needs +1.0 above body -> z18..21"},''',
    '''"front_skin_above": round(22.0 - RELIEF_A_Z1, 3),
                            "edge_ribs": {"width": RIB_W, "underside_z": RIB_Z0,
                                          "local_skin": round(22.0 - RIB_Z0, 3),
                                          "note": "0.8 wide bands on -x/-y/+y pocket edges; "
                                                  "lid opening area keeps z18..21"},
                            "note": "flip lid needs +1.0 above body -> z18..21"},''')

sub('''"fpc_slot": {"x": [SLOT_X0, SLOT_X1], "z": [18.0, FRAME_Z0],
                     "width": round(SLOT_X1 - SLOT_X0, 3),
                     "net_opening_with_relief": [SLOT_X0, CONN_X0 + (RELIEF_A_Z1 - CONN_Z0) * 0]},''',
    '''"fpc_slot": {"slot_x": [SLOT_X0, SLOT_X1], "slot_width": round(SLOT_X1 - SLOT_X0, 3),
                     "net_opening_x": [SLOT_X0, CONN_X0 + RIB_W + 0.0],
                     "net_width": 2.0,
                     "note": "48.4-50.4 net (slot + relief merge); lid area 50.7-56.4 x 23.2-31.1 stays z18-21"},''')

io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("patched build_v4_2.py")
