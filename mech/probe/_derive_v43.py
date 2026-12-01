# -*- coding: utf-8 -*-
"""_derive_v43.py - create build_v4_3.py from build_v4_2.py (raised panel + ribs)."""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = os.path.join(HERE, "build_v4_2.py")
dst = os.path.join(HERE, "build_v4_3.py")
s = io.open(src, encoding="utf-8").read()


def sub(old, new):
    global s
    assert old in s, "NOT FOUND: " + old[:80]
    s = s.replace(old, new, 1)


sub('"""build_v4_2.py - v4.2 screen-bay shells (bare FPC panel), DRAFT (two relief depths).',
    '"""build_v4_3.py - v4.3 screen-bay shells (bare FPC panel, RAISED, FH20 deep pocket A).')
sub('''  1) window 34.5x18.5 -> 34.6x18.6 R1 (centre unchanged)
  2) frame back 20.44 (glass max 1.60 + 0.1 adhesive) + 0.5 mm foam ring groove''',
    '''  1) window 34.5x18.5 -> 34.6x18.6 R1 (centre unchanged)
  2) panel RAISED: glass bottom 19.40, glass top 20.96 (1.56);
     frame 20.96-22.00 (1.04) + 0.5 mm foam ring groove inside the frame''')
sub('''  4) FPC vertical slot x48.4..49.9 stays open (inside the old 40x22 module void);
     widens to 2.0 mm effectively (48.4..50.4) where it merges with the relief''',
    '''  4) FPC vertical slot x48.4..49.9 stays open (inside the old 40x22 module void);
     widens to 2.0 mm effectively (48.4..50.4) where it merges with the relief
  5) relief pocket A edge ribs: 0.8 mm wide bands on -x/-y/+y edges (z 20.0-21.0)''')
sub('OUT = os.path.join(HERE, "exports", "_draft_v4_2")',
    'OUT = os.path.join(HERE, "exports", "_draft_v4_3")')
sub('os.makedirs(OUT, exist_ok=True)', 'os.makedirs(OUT, exist_ok=True)')
sub('''FRAME_Z0 = 20.44             # window frame back face''',
    '''PANEL_Z0, PANEL_Z1 = 19.40, 20.96   # bare glass bottom / top (1.56)
FRAME_Z0 = PANEL_Z1           # window frame back face = glass top
FRAME_T = round(22.0 - FRAME_Z0, 3)''')
sub('''GLASS_MAX = 1.60''', '''GLASS_MAX = 1.56''')
sub('''RELIEF_A_Z1 = 21.0           # FH20 (deep)''',
    '''RELIEF_A_Z1 = 21.0           # FH20 (deep); ribs 0.8 x 1.0 below this''')
sub('''RIB_W = 0.8                  # A-variant edge band width (skin 1.0 -> 1.5)
RIB_Z0 = 20.5                # A-variant edge band underside (= 22.0 - 1.5)''',
    '''RIB_W = 0.8                  # edge rib width (pocket shrunk by 0.8)
RIB_Z0 = 20.0                # ribs span z20.0..21.0 (1.0 tall; connector top 20.0)
RIB_H = round(RELIEF_A_Z1 - RIB_Z0, 3)''')
sub('''            if relief_z1 > RIB_Z0 and z >= RIB_Z0:
                r = m.d(r, conn_relief_inner())   # thin-skin zone: ribs keep 1.5
            else:
                r = m.d(r, conn_relief())''',
    '''            if z >= RIB_Z0:
                r = m.d(r, conn_relief_inner())   # 0.8 edge ribs left standing
            else:
                r = m.d(r, conn_relief())''')
sub('''    levels = sorted(set([18.0, 19.5, relief_z1, CONN_Z0 + 1.4, FRAME_Z0, FOAM_Z1, 22.0]))''',
    '''    levels = sorted(set([18.0, 19.5, RIB_Z0, relief_z1, FRAME_Z0, FOAM_Z1, 22.0]))''')
# report fields
sub('"note": "DRAFT - two connector-relief depths pending the hw connector part "\n                "number (FH20 = deep A, future H<=1.3 = shallow B). Panel 1.60 "\n                "reserved, frame back 20.44, 0.5 foam groove, window 34.6x18.6.",',
    '"note": "v4.3: panel raised (glass 19.40-20.96, 1.56), frame 1.04 (20.96-22.0), "\n                "0.5 foam groove inside the frame, FH20 deep pocket A with 0.8x1.0 edge ribs.",')
sub('"panel": {"w": PAN_W, "h": PAN_H, "glass_max": GLASS_MAX,',
    '"panel": {"w": PAN_W, "h": PAN_H, "thickness": GLASS_MAX,')
sub('''"z_front_face": FRAME_Z0, "z_back": round(FRAME_Z0 - GLASS_MAX, 3)},''',
    '''"z_top": PANEL_Z1, "z_bottom": PANEL_Z0,
                  "clearance_to_pcb": round(PANEL_Z0 - 18.0, 3)},''')
sub('''"frame": {"back_z": FRAME_Z0, "front_z": 22.0,
                  "thickness": round(22.0 - FRAME_Z0, 3),''',
    '''"frame": {"back_z": FRAME_Z0, "front_z": 22.0,
                  "thickness": FRAME_T,''')
sub('''"foam_groove": {"depth": FOAM_D, "z": [FRAME_Z0, FOAM_Z1],''',
    '''"foam_groove": {"depth": FOAM_D, "z": [FRAME_Z0, round(FOAM_Z1, 3)],''')
sub('''"edge_ribs": {"width": RIB_W, "underside_z": RIB_Z0,
                                          "local_skin": round(22.0 - RIB_Z0, 3),
                                          "note": "0.8 wide bands on -x/-y/+y pocket edges; "
                                                  "lid opening area keeps z18..21"},''',
    '''"edge_ribs": {"width": RIB_W, "z": [RIB_Z0, RELIEF_A_Z1], "height": RIB_H,
                                          "note": "0.8 x 1.0 ribs on -x/-y/+y pocket edges; "
                                                  "height limited by the connector top z20.0"},''')
sub('''"stack": {"back_plate": [0.0, 1.5], "chamber": [1.5, 6.6],
                  "battery": [6.6, 16.1], "pcb": [16.4, 18.0],
                  "fpc_space": [18.0, FRAME_Z0],
                  "panel": [round(FRAME_Z0 - GLASS_MAX, 3), FRAME_Z0],''',
    '''"stack": {"back_plate": [0.0, 1.5], "chamber": [1.5, 6.6],
                  "battery": [6.6, 16.1], "pcb": [16.4, 18.0],
                  "screen_under_gap": [18.0, PANEL_Z0],
                  "panel": [PANEL_Z0, PANEL_Z1],''')
sub('''"stl": reps,''', '''"fpc_fold": {
            "tail_mm": 21.0, "ribbon_w": 8.0, "thickness": 0.30, "r_min": 0.8,
            "slot": {"x": [48.4, 50.4], "y": [22.4, 32.0], "z": [18.0, 21.0]},
            "hw_clear_zone": FPC_CLEAR,
            "verdict": "INFEASIBLE in-slot: with r>=0.8 a ribbon 8 mm wide can only "
                       "run along +-x (width along y) and stack at most 2 layers in the "
                       "3.0 mm slot height (pitch 2r+t=1.9 -> z19.0/20.9), i.e. ~2 x 1.5 "
                       "= 3 mm of length in the 2.0 mm slot; even using the 5.5 mm wide "
                       "hw clear zone the passes are ~4.6 mm each -> max ~9 mm. 21 mm "
                       "cannot be stored inside the case with r>=0.8.",
            "options": [
                "A (recommended): ask hw2/vendor for a pre-folded or shorter FPC tail "
                "<= 8-10 mm (2 passes in the 5.5 mm clear zone with r0.8)",
                "B: vendor Z-fold the tail (folded length ~10 mm) - FPC houses can do this",
                "C: add an external/inner loop pocket - conflicts with the 22 mm envelope",
            ],
        },
        "stl": reps,''')
sub('"version": "v4.2-fpc-screen-bay-draft",', '"version": "v4.3-fpc-screen-bay-raised",')
sub('draft_case_v4_2_A_back_shell.STL', 'draft_case_v4_3_A_back_shell.STL')
sub('draft_case_v4_2_A_front_shell.STL', 'draft_case_v4_3_A_front_shell.STL')
sub('draft_case_v4_2_B_front_shell.STL', 'draft_case_v4_3_B_front_shell.STL')
sub('draft_build_v4_2_report.json', 'draft_build_v4_3_report.json')
# point checks fixes: raise panel checks
sub('''        ("front foam groove open (top)", front_A, (cx, cy + (18.6 + 1.5) / 2, FRAME_Z0 + 0.25), False),
        ("front foam groove open (left)", front_A, (cx - (34.6 + 1.5) / 2, cy, FRAME_Z0 + 0.25), False),
        ("front frame solid above groove", front_A, (cx, cy + (18.6 + 1.5) / 2, FOAM_Z1 + 0.2), True),
        ("front old module void below groove", front_A, (cx, cy + (18.6 + 1.5) / 2, FRAME_Z0 - 0.1), False),''',
    '''        ("front foam groove open (top)", front_A, (cx, cy + (18.6 + 1.5) / 2, FRAME_Z0 + 0.25), False),
        ("front foam groove open (left)", front_A, (cx - (34.6 + 1.5) / 2, cy, FRAME_Z0 + 0.25), False),
        ("front frame solid above groove", front_A, (cx, cy + (18.6 + 1.5) / 2, FOAM_Z1 + 0.2), True),
        ("front bay open under panel back", front_A, (cx, cy + 3.0, FRAME_Z0 - 0.1), False),
        ("front bay open (screen centre, z20.5)", front_A, (cx, cy, 20.5), False),
        ("front screen under-gap void", front_A, (cx, cy, 18.7), False),''')
sub('''        ("front A rib band solid (skin 1.5)", front_A, (50.2, 27.15, 20.75), True),
        ("front A lid gap open (centre)", front_A, (53.0, 27.15, 20.75), False),
        ("front B solid above relief (skin 2.6)", front_B, (50.2, 27.15, 20.75), True),''',
    '''        ("front A rib band solid (-x edge)", front_A, (50.2, 27.15, 20.6), True),
        ("front A rib band solid (-y edge)", front_A, (53.0, 22.8, 20.6), True),
        ("front A lid gap open (centre)", front_A, (53.0, 27.15, 20.6), False),
        ("front B solid above relief (skin 2.4)", front_B, (50.2, 27.15, 20.6), True),''')

io.open(dst, "w", encoding="utf-8", newline="\n").write(s)
print("wrote", dst, len(s))
