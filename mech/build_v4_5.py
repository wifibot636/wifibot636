# -*- coding: utf-8 -*-
"""build_v4_4.py - v4.3 screen-bay shells (bare FPC panel, RAISED, FH20 deep pocket A).

Derived from v3.3e (back shell unchanged).  Front-shell changes:
  1) window 34.5x18.5 -> 34.6x18.6 R1 (centre unchanged)
  2) panel RAISED: glass bottom 19.40, glass top 20.96 (1.56);
     frame 20.96-22.00 (1.04) + 0.5 mm foam ring groove inside the frame
  3) FPC-connector relief pocket under the connector body x49.9..56.4 /
     y22.4..31.9, two variants:
        A (deep)   z18.0..21.0  -> for HC-FPC-0.5-8P-FH20 (H2.0, flip lid +1.0)
        B (shallow) z18.0..19.4 -> for a future low-profile H<=1.3 connector
  4) FPC vertical slot x48.4..49.9 stays open (inside the old 40x22 module void);
     widens to 2.0 mm effectively (48.4..50.4) where it merges with the relief
  5) relief pocket A edge ribs: 0.8 mm wide bands on -x/-y/+y edges (z 20.0-21.0)

Outputs (draft folder):
  exports/_draft_v4_5/draft_case_v4_5_A_back_shell.STL
  exports/_draft_v4_5/draft_case_v4_5_A_front_shell.STL
  exports/_draft_v4_5/draft_case_v4_5_B_front_shell.STL
  probe/_draft/draft_build_v4_5_report.json
"""
import os
import json

import meshgen as m
import meshutil as mu
import build_v3 as b3
import build_v3_2 as b32
import build_v3_3e as b33

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "exports", "_draft_v4_5")
PROBE = os.path.join(HERE, "probe", "_draft")
os.makedirs(OUT, exist_ok=True)
os.makedirs(PROBE, exist_ok=True)

P = b32.P
P["WIN_W"] = 34.6            # b3.window() picks these up
P["WIN_H"] = 18.6

SCR_CX, SCR_CY = P["SCR_CX"], P["SCR_CY"]
PANEL_Z0, PANEL_Z1 = 19.40, 20.96   # bare glass bottom / top (1.56)
FRAME_Z0 = PANEL_Z1           # window frame back face = glass top
FRAME_T = round(22.0 - FRAME_Z0, 3)
FOAM_D = 0.2                 # bezel light-shield relief (no compression)
FOAM_Z1 = FRAME_Z0 + FOAM_D
PAN_W, PAN_H = 36.28, 19.36  # user-confirmed bare LCM panel (landscape)
GLASS_MAX = 1.56
CAVITY_W, CAVITY_H = 36.60, 19.70   # FDM screen cavity (0.16-0.17 per side)

CONN_X0, CONN_X1 = 49.9, 56.4
CONN_Y0, CONN_Y1 = 22.4, 31.9
CONN_H = 2.0
RELIEF_A_Z1 = 21.0           # FH20 (deep); ribs 0.8 x 1.0 below this
RELIEF_B_Z1 = 19.4           # low-profile H<=1.3
RIB_W = 0.8                  # edge rib width (pocket shrunk by 0.8)
RIB_X0 = 51.1                # -x rib: 0.8 wide starting at the old bay edge (50.3)
RIB_Z0 = 20.0                # ribs span z20.0..21.0 (1.0 tall; connector top 20.0)
RIB_H = round(RELIEF_A_Z1 - RIB_Z0, 3)
CONN_Z0 = 18.0

# --- carrier-frame mounting posts (2x M2 self-tapping, from below) ----------
POST_XY = [(10.2, 35.5), (49.8, 35.5)]   # outside the panel footprint, clear of FPC
POST_R = 2.3                            # dia 4.6
POST_Z0 = PANEL_Z0                      # post bottom = panel back plane 19.40
PILOT_R = 0.8                           # dia 1.6 self-tap pilot
PILOT_Z1 = 21.9                         # blind pilot into the 1.04 bezel (0.1 skin left)
CARRIER_Z0, CARRIER_Z1 = 18.2, 19.10   # carrier frame 0.9 thick
FOAM_CARRIER_Z0, FOAM_CARRIER_Z1 = 19.10, PANEL_Z0   # 0.3 compressed foam (proxy only)
CARRIER_W, CARRIER_H = 36.6, 19.7
CARRIER_OPEN_W, CARRIER_OPEN_H = 33.0, 16.0
FPC_SLOT_X0, FPC_SLOT_X1 = 46.5, 48.0   # 1.5 wide slot in the carrier right border
FPC_SLOT_Y0, FPC_SLOT_Y1 = 22.4, 32.4   # 10.0 along y
CARRIER_TAB_X = [(8.0, 12.4), (47.6, 52.0)]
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
    return g

SLOT_X0, SLOT_X1 = 48.4, 49.9      # FPC vertical slot (void); +relief -> 2.0 net
PANEL_EDGE_X = SCR_CX + PAN_W / 2  # 48.43

# clearance requested by hw for FPC insertion / bend
FPC_CLEAR = dict(x=[44.5, 50.0], y=[22.0, 32.0], z=[18.0, 21.0])


def foam_groove():
    outer = m.rrect(SCR_CX, SCR_CY, P["WIN_W"] + 3.0, P["WIN_H"] + 3.0, P["WIN_R"] + 1.5)
    inner = m.rrect(SCR_CX, SCR_CY, P["WIN_W"] + 0.2, P["WIN_H"] + 0.2, P["WIN_R"])
    return m.d(outer, inner)


def conn_relief(x0=CONN_X0, x1=CONN_X1, y0=CONN_Y0, y1=CONN_Y1):
    return m.rect(x0, y0, x1, y1)


def conn_relief_inner():
    """A-variant: pocket shrunk by RIB_W on the -x / -y / +y edges, so the
    remaining 0.8 wide bands keep a 1.5 mm thick skin (z20.5-22.0)."""
    return m.rect(RIB_X0, CONN_Y0 + RIB_W, CONN_X1, CONN_Y1 - RIB_W)


def make_front(relief_z1):
    def region(z):
        if z < 19.5:
            r = b32.front_region(z)
        elif z < FRAME_Z0:
            r = b32.front_region(20.0)
        else:
            r = b32.front_region(21.0)     # bezel - window - screws
        if CONN_Z0 <= z < relief_z1:
            if z >= RIB_Z0:
                r = m.d(r, conn_relief_inner())   # 0.8 edge ribs left standing
            else:
                r = m.d(r, conn_relief())
        if z >= POST_Z0:
            r = m.u(r, posts())
        if POST_Z0 <= z < PILOT_Z1:
            r = m.d(r, post_pilots())
        if FRAME_Z0 <= z < FOAM_Z1:
            r = m.d(r, foam_groove())
        return r

    levels = sorted(set([18.0, POST_Z0, 19.5, RIB_Z0, relief_z1, FRAME_Z0, PILOT_Z1, FOAM_Z1, 22.0]))
    return m.mesh_solid(levels, region)


def point_checks(back, front_A, front_B):
    cx, cy = SCR_CX, SCR_CY
    midx = (CONN_X0 + CONN_X1) / 2
    midy = (CONN_Y0 + CONN_Y1) / 2
    return [
        # back shell (unchanged vs v3.3e)
        ("back plate solid", back, (20.0, 20.0, 0.3), True),
        ("back chamber empty", back, (30.0, 30.0, 3.0), False),
        ("back chamber lid solid", back, (30.0, 30.0, 6.1), True),
        ("back cavity empty", back, (20.0, 20.0, 10.0), False),
        ("back usb-c open", back, (0.7, 6.0, 17.0), False),
        ("back pwr slot open (z17.9)", back, (0.7, 15.2, 17.9), False),
        ("back solid below pwr slot (z17.5)", back, (0.7, 15.2, 17.5), True),
        ("back right wall solid", back, (59.3, 10.0, 13.4), True),
        # window 34.6x18.6
        ("front window open (centre)", front_A, (cx, cy, 21.2), False),
        ("front window open (right -0.1)", front_A, (cx + 34.6 / 2 - 0.1, cy, 21.2), False),
        ("front bezel solid left of groove", front_A, (cx - 19.0, cy, 21.2), True),
        ("front window open (top -0.1)", front_A, (cx, cy + 18.6 / 2 - 0.1, 21.2), False),
        ("front bezel solid above groove", front_A, (cx, 39.2, 21.2), True),
        # foam groove ring (0.5 deep)
        ("front foam groove open (top)", front_A, (cx, cy + (18.6 + 1.5) / 2, FRAME_Z0 + 0.10), False),
        ("front foam groove open (left)", front_A, (cx - (34.6 + 1.5) / 2, cy, FRAME_Z0 + 0.10), False),
        ("front frame solid above groove", front_A, (cx, cy + (18.6 + 1.5) / 2, FOAM_Z1 + 0.2), True),
        ("front bay open under panel back", front_A, (cx, cy + 3.0, FRAME_Z0 - 0.1), False),
        ("front bay open (screen centre, z20.5)", front_A, (cx, cy, 20.5), False),
        ("front screen under-gap void", front_A, (cx, cy, 18.7), False),
        # connector relief A vs B
        ("front relief A open at z20.6", front_A, (midx, midy, 20.6), False),
        ("front relief B solid at z20.6", front_B, (midx, midy, 20.6), True),
        ("front relief B open at z18.6", front_B, (midx, midy, 18.6), False),
        ("front A solid above z21.1", front_A, (midx, midy, 21.1), True),
        ("front B solid above z19.5", front_B, (midx, midy, 19.5), True),
        # FPC slot (void) and thin skin around it
        ("front FPC slot open (48.6)", front_A, (48.6, 27.25, 19.0), False),
        ("front FPC slot open high (48.6,z20.2)", front_A, (48.6, 27.25, 20.2), False),
        ("front A rib band solid (-x edge)", front_A, (50.7, 27.15, 20.6), True),
        ("front A rib band solid (-y edge)", front_A, (53.0, 22.8, 20.6), True),
        ("front A lid gap open (centre)", front_A, (53.0, 27.15, 20.6), False),
        ("front B solid above relief (skin 2.4)", front_B, (50.7, 27.15, 20.6), True),
        ("front slot area open at z19.0", front_A, (48.2, 27.25, 19.0), False),
        # unchanged structural checks
        ("front deck open", front_A, (20.0, 8.0, 18.5), False),
        ("front rim solid", front_A, (1.0, 21.0, 18.5), True),
        ("front bezel solid (top)", front_A, (cx, 38.5, 21.2), True),
        ("front screw hole open", front_A, (4.7, 36.0, 21.2), False),
        ("post pilot open (carrier screw)", front_A, (10.2, 35.5, 21.5), False),
        ("post pilot skin solid (0.1)", front_A, (10.2, 35.5, 21.95), True),
        ("front usb-c open", front_A, (0.7, 6.0, 19.0), False),
        ("front pwr slot open", front_A, (0.7, 15.2, 19.0), False),
    ]


def main():
    print("building back shell (v3.3e geometry, unchanged) ...", flush=True)
    back = m.mesh_solid(b33.back_levels(), b33.back_region_e)
    print("back tris:", len(back), flush=True)

    print("building front shell A (deep relief z18..21) ...", flush=True)
    front_A = make_front(RELIEF_A_Z1)
    print("front A tris:", len(front_A), flush=True)

    print("building front shell B (shallow relief z18..19.4) ...", flush=True)
    front_B = make_front(RELIEF_B_Z1)
    print("front B tris:", len(front_B), flush=True)

    files = {
        "back": (back, "draft_case_v4_5_A_back_shell.STL"),
        "front_A": (front_A, "draft_case_v4_5_A_front_shell.STL"),
        "front_B": (front_B, "draft_case_v4_5_B_front_shell.STL"),
    }
    reps = {}
    for key, (tris, name) in files.items():
        path = os.path.join(OUT, name)
        mu.write_stl(tris, path)
        reps[key] = mu.report(path)

    checks = []
    for name, mesh, p, want in point_checks(back, front_A, front_B):
        got = bool(mu.inside_point(mesh, p))
        checks.append(dict(check=name, point=list(p), want=want, got=got,
                           ok=(got == bool(want))))
    failed = [c for c in checks if not c["ok"]]

    rep = {
        "version": "v4.5-foam-stack",
        "note": "v4.3: panel raised (glass 19.40-20.96, 1.56), frame 1.04 (20.96-22.0), "
                "0.5 foam groove inside the frame, FH20 deep pocket A with 0.8x1.0 edge ribs.",
        "back_shell": "unchanged from v3.3e",
        "window": {"w": P["WIN_W"], "h": P["WIN_H"], "r": P["WIN_R"],
                   "centre": [SCR_CX, SCR_CY]},
        "panel": {"w": PAN_W, "h": PAN_H, "thickness": GLASS_MAX, "cavity_w": CAVITY_W, "cavity_h": CAVITY_H,
                  "foam": {"compressed": 0.3, "z": [FOAM_CARRIER_Z0, FOAM_CARRIER_Z1],
                           "note": "0.3 compressed foam ring on carrier front, presses panel back"},
                  "z_top": PANEL_Z1, "z_bottom": PANEL_Z0,
                  "clearance_to_pcb": round(PANEL_Z0 - 18.0, 3)},
        "carrier_frame": {"w": CARRIER_W, "h": CARRIER_H, "z": [CARRIER_Z0, CARRIER_Z1],
                          "thickness": round(CARRIER_Z1 - CARRIER_Z0, 3),
                          "opening": [CARRIER_OPEN_W, CARRIER_OPEN_H],
                          "fpc_slot": [FPC_SLOT_X1 - FPC_SLOT_X0, FPC_SLOT_Y1 - FPC_SLOT_Y0],
                          "posts": POST_XY, "post_dia": round(POST_R * 2, 2),
                          "screw": "M2x3.0 self-tapping from below, head in carrier counterbore; thread 18.7-21.7 inside pilot 19.4-21.9 (0.2 spare); 0.1 skin left under the 22.0 top face"},
        "frame": {"back_z": FRAME_Z0, "front_z": 22.0,
                  "thickness": FRAME_T,
                  "foam_groove": {"depth": FOAM_D, "z": [FRAME_Z0, round(FOAM_Z1, 3)],
                                  "ring": "window +0.2 .. +3.0 (R+1.5)"}},
        "connector": {"body_x": [CONN_X0, CONN_X1], "body_y": [CONN_Y0, CONN_Y1],
                      "height": CONN_H, "mouth": "-x", "insert_depth": 4.5,
                      "mech_pads_pm": 3.45,
                      "part": "HC-FPC-0.5-8P-FH20 (pending hw low-profile alternative)"},
        "relief_variants": {
            "A_deep_FH20": {"z": [18.0, RELIEF_A_Z1],
                            "front_skin_above": round(22.0 - RELIEF_A_Z1, 3),
                            "edge_ribs": {"width": RIB_W, "x_inner_edge": RIB_X0, "z": [RIB_Z0, RELIEF_A_Z1], "height": RIB_H,
                                          "note": "0.8 x 1.0 ribs on -x/-y/+y pocket edges; "
                                                  "height limited by the connector top z20.0"},
                            "note": "flip lid needs +1.0 above body -> z18..21"},
            "B_shallow_low_profile": {"z": [18.0, RELIEF_B_Z1],
                                      "front_skin_above": round(22.0 - RELIEF_B_Z1, 3),
                                      "note": "for H<=1.3 connector"},
        },
        "fpc_slot": {
            "panel_edge_x": PANEL_EDGE_X,
            "slot_x": [SLOT_X0, SLOT_X1],
            "slot_width": round(SLOT_X1 - SLOT_X0, 3),
            "channel_x": [SLOT_X0, 50.4],
            "channel_width": 2.0,
            "relief_x": [CONN_X0, CONN_X1],
            "merged_void_at_z18_20.44": [SLOT_X0, CONN_X1],
            "lid_open_area_x": [CONN_X0 + RIB_W, CONN_X1],
            "lid_open_area_y": [CONN_Y0 + RIB_W, CONN_Y1 - RIB_W],
            "lid_open_area_z": [CONN_Z0, RELIEF_A_Z1],
            "note": "net FPC channel 48.4-50.4 (2.0): 48.4-50.0 was already open from the old "
                    "40x22 module clearance, 49.9+ is the connector relief pocket",
        },
        "hw_fpc_clearance": FPC_CLEAR,
        "stack": {"back_plate": [0.0, 1.5], "chamber": [1.5, 6.6],
                  "battery": [6.6, 16.1], "pcb": [16.4, 18.0],
                  "screen_under_gap": [18.0, PANEL_Z0],
                  "panel": [PANEL_Z0, PANEL_Z1],
                  "frame": [FRAME_Z0, 22.0], "total": 22.0},
        "fpc_fold": {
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
        "stl": reps,
        "assembly_size": [60.0, 40.0, 22.0],
        "point_checks": checks,
        "checks_failed": len(failed),
    }
    rp = os.path.join(PROBE, "draft_build_v4_5_report.json")
    with open(rp, "w", encoding="utf-8") as f:
        json.dump(rep, f, ensure_ascii=False, indent=1)
    for c in checks:
        if not c["ok"]:
            print("MISMATCH:", c)
    print("checks failed:", len(failed))
    print("report ->", rp)


if __name__ == "__main__":
    main()
