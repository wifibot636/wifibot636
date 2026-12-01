# -*- coding: utf-8 -*-
"""_derive_v44.py - build_v4_4.py (v4.3 + carrier-frame screw posts + smaller panel)."""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = os.path.join(HERE, "build_v4_3.py")
dst = os.path.join(HERE, "build_v4_4.py")
s = io.open(src, encoding="utf-8").read()


def sub(old, new):
    global s
    assert old in s, "NOT FOUND: " + old[:80]
    s = s.replace(old, new, 1)


# header / docstring
sub('"""build_v4_3.py', '"""build_v4_4.py')
s = s.replace("draft_build_v4_3_report.json", "draft_build_v4_4_report.json")
s = s.replace("draft_case_v4_3_", "draft_case_v4_4_")

# panel size -> user-confirmed 36.28 x 19.36
sub('PAN_W, PAN_H = 36.86, 19.75  # bare LCM panel (landscape)',
    'PAN_W, PAN_H = 36.28, 19.36  # user-confirmed bare LCM panel (landscape)')
sub('GLASS_MAX = 1.56', 'GLASS_MAX = 1.56\nCAVITY_W, CAVITY_H = 36.40, 19.50   # screen cavity (panel + 0.1 dia)')

# screw posts for the carrier frame (hang from the bezel, bottom at panel back)
sub('''CONN_Z0 = 18.0''',
    '''CONN_Z0 = 18.0

# --- carrier-frame mounting posts (2x M2 self-tapping, from below) ----------
POST_XY = [(9.2, 35.5), (50.8, 35.5)]   # outside the panel footprint, clear of FPC
POST_R = 2.3                            # dia 4.6
POST_Z0 = PANEL_Z0                      # post bottom = panel back plane 19.40
PILOT_R = 0.8                           # dia 1.6 self-tap pilot
PILOT_Z1 = 21.4                         # blind pilot into the 1.04 bezel
CARRIER_Z0, CARRIER_Z1 = 18.2, PANEL_Z0 # carrier frame 1.2 thick
CARRIER_W, CARRIER_H = 36.4, 19.5
CARRIER_OPEN_W, CARRIER_OPEN_H = 33.0, 16.0
FPC_SLOT_X0, FPC_SLOT_X1 = 46.5, 48.0   # 1.5 wide slot in the carrier right border
FPC_SLOT_Y0, FPC_SLOT_Y1 = 22.4, 32.4   # 10.0 along y
CARRIER_TAB_X = [(9.2, 11.8), (48.2, 50.8)]
CARRIER_TAB_Y0, CARRIER_TAB_Y1 = 34.0, 37.0
SCR_HOLE_R = 1.1                        # dia 2.2 clearance
SCR_CB_R, SCR_CB_Z1 = 1.8, 18.7         # dia 3.6 counterbore, 0.5 deep


def posts():
    g = None
    for (x, y) in POST_XY:
        c = m.circ(x, y, POST_R)
        g = c if g is None else m.u(g, c)
    return g


def post_pilots():
    g = None
    for (x, y) in POST_XY:
        c = m.circ(x, y, PILOT_R)
        g = c if g is None else m.u(g, c)
    return g''')

# make_front: add posts + pilots
sub('''        if FRAME_Z0 <= z < FOAM_Z1:
            r = m.d(r, foam_groove())
        return r''',
    '''        if z >= POST_Z0:
            r = m.u(r, posts())
            r = m.d(r, post_pilots())
        if FRAME_Z0 <= z < FOAM_Z1:
            r = m.d(r, foam_groove())
        return r''')
sub("levels = sorted(set([18.0, 19.5, RIB_Z0, relief_z1, FRAME_Z0, FOAM_Z1, 22.0]))",
    "levels = sorted(set([18.0, POST_Z0, 19.5, RIB_Z0, relief_z1, FRAME_Z0, PILOT_Z1, FOAM_Z1, 22.0]))")

# report: panel / carrier data
sub('''        "panel": {"w": PAN_W, "h": PAN_H, "thickness": GLASS_MAX,''',
    '''        "panel": {"w": PAN_W, "h": PAN_H, "thickness": GLASS_MAX, "cavity_w": CAVITY_W, "cavity_h": CAVITY_H,''')
sub('''        "frame": {"back_z": FRAME_Z0, "front_z": 22.0,''',
    '''        "carrier_frame": {"w": CARRIER_W, "h": CARRIER_H, "z": [CARRIER_Z0, CARRIER_Z1],
                          "thickness": round(CARRIER_Z1 - CARRIER_Z0, 3),
                          "opening": [CARRIER_OPEN_W, CARRIER_OPEN_H],
                          "fpc_slot": [FPC_SLOT_X1 - FPC_SLOT_X0, FPC_SLOT_Y1 - FPC_SLOT_Y0],
                          "posts": POST_XY, "post_dia": round(POST_R * 2, 2),
                          "screw": "M2x3.5 self-tapping from below, head in carrier counterbore"},
        "frame": {"back_z": FRAME_Z0, "front_z": 22.0,''')

sub('"version": "v4.3-fpc-screen-bay-raised",', '"version": "v4.4-carrier-frame",')

io.open(dst, "w", encoding="utf-8", newline="\n").write(s)
print("wrote", dst)
