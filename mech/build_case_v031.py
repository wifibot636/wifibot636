"""build_case_v031.py - parametric EDC pocket case (v0.3.1, 60x40x18, dia15 speaker)

Pure python (numpy + shapely) as required: no SolidWorks, no CAD kernel.
Generates two watertight STL shells and a small verification report.

Coordinate system (mm, right handed):
    x : 0 (left)      -> 60 (right)
    y : 0 (bottom)    -> 40 (top)    front view, y measured from bottom
    z : 0 (back face) -> 18 (front face), z is the assembly / print depth

Depth stack (back -> front):
    0.0 - 1.5   back shell plate
    1.5 - 11.0  battery (903040, 40 x 30 x 9.5)
   11.0 - 11.6  wiring gap 0.6
   11.6 - 13.2  PCB 1.6
   13.2 - 15.7  LCD module 2.5
   15.7 - 16.5  foam gap 0.8
   16.5 - 18.0  front shell plate 1.5
Part split: back shell 0.0..16.5, front shell 13.2..18.0 (skirt 15.0..16.5).
"""
import json
import math
import os
import sys

import meshgen as m
import meshutil as mu

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "exports")
PROBE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "probe")

# ------------------------------------------------------------------ parameters
P = dict(
    W=60.0, H=40.0, D=18.0,
    WALL=1.5,
    CORNER=3.0,            # outer corner radius
    CAV_CORNER=2.0,        # cavity corner radius
    # depth stack
    Z_PLATE=1.5,           # back plate
    Z_BAT=11.0,            # battery top
    Z_WIRE=11.6,           # wiring gap top = PCB bottom
    Z_PCB=13.2,            # PCB top
    Z_SCREEN=15.7,         # screen module top
    Z_FOAM=16.5,           # foam gap top = plate inner face
    # front face features
    WIN_W=34.5, WIN_H=18.5, WIN_R=1.0,
    WIN_CX=30.0, WIN_TOP=12.75,      # window centre 12.75 from top
    SCR_MOD_W=40.0, SCR_MOD_H=22.0,  # LCD module outline (assumed)
    BTN_D=8.6, BTN_PITCH=11.0, BTN_TOP=28.0,
    FOAM_OUT_W=36.9, FOAM_OUT_H=20.9, FOAM_OUT_R=1.5, FOAM_DEPTH=0.3,
    # back shell
    BAT_W=40.0, BAT_H=30.0, BAT_X0=2.0, BAT_Y0=5.0, BAT_CLR=0.2,
    SPK_D=15.0, SPK_CX=50.0, SPK_CY=20.0,
    SPK_RECESS_D=15.4, SPK_RECESS_DEPTH=0.6,
    GRILLE_HOLE_D=0.8, GRILLE_R1=2.9, GRILLE_R2=5.6,
    POGO_D=1.8, POGO_Y=3.0, POGO_X0=42.5, POGO_PITCH=2.0, POGO_N=5,
    POGO_RECESS=(41.0, 1.6, 52.0, 4.6), POGO_RECESS_DEPTH=0.4,
    # screws / posts
    SCREW_X=54.6, SCREW_Y=(26.0, 34.0),
    POST_D=7.0, PILOT_D=1.6, PILOT_TOP=11.6, PILOT_BOTTOM=5.6,
    SCREW_HOLE_D=2.4, CBORE_D=4.2, CBORE_DEPTH=0.6,
    # side wall openings
    USBC=(58.5, 1.5, 60.2, 10.5), USBC_Z=(13.0, 16.5),
    SW=(58.5, 11.8, 60.2, 25.0), SW_Z=(6.6, 12.6),
    RGB_D=3.0, RGB_Y=(28.0, 33.0), RGB_ZC=14.0,
    # skirt (front shell plug in) and its USB-C relief
    SKIRT_W=56.6, SKIRT_H=36.6, SKIRT_IN_W=53.6, SKIRT_IN_H=33.6, SKIRT_R=1.9,
    SKIRT_RELIEF=(56.4, 0.9, 58.6, 11.1),
)

W, H = P["W"], P["H"]
OUTER = m.rrect(W / 2, H / 2, W, H, P["CORNER"])
CAV = m.rrect(W / 2, H / 2, W - 2 * P["WALL"], H - 2 * P["WALL"], P["CAV_CORNER"])
WALL = m.d(OUTER, CAV)

WIN_CY = H - P["WIN_TOP"]
WINDOW = m.rrect(P["WIN_CX"], WIN_CY, P["WIN_W"], P["WIN_H"], P["WIN_R"])
FOAM_OUT = m.rrect(P["WIN_CX"], WIN_CY, P["FOAM_OUT_W"], P["FOAM_OUT_H"], P["FOAM_OUT_R"])
FOAM_RING = m.d(FOAM_OUT, WINDOW)

btn_y = H - P["BTN_TOP"]
BTN_X = [P["WIN_CX"] + P["BTN_PITCH"] * k for k in (-2, -1, 0, 1, 2)]
BUTTONS = m.u(*[m.circ(x, btn_y, P["BTN_D"] / 2.0) for x in BTN_X])

SCREW_CB = m.u(*[m.circ(P["SCREW_X"], y, P["CBORE_D"] / 2.0) for y in P["SCREW_Y"]])
SCREW_HOLES = m.u(*[m.circ(P["SCREW_X"], y, P["SCREW_HOLE_D"] / 2.0)
                    for y in P["SCREW_Y"]])
POSTS = m.u(*[m.circ(P["SCREW_X"], y, P["POST_D"] / 2.0).intersection(CAV)
              for y in P["SCREW_Y"]])
PILOTS = m.u(*[m.circ(P["SCREW_X"], y, P["PILOT_D"] / 2.0) for y in P["SCREW_Y"]])

# battery bay
BAT = m.rect(P["BAT_X0"], P["BAT_Y0"],
             P["BAT_X0"] + P["BAT_W"], P["BAT_Y0"] + P["BAT_H"])
BAT_CLR = m.rect(P["BAT_X0"] - P["BAT_CLR"], P["BAT_Y0"] - P["BAT_CLR"],
                 P["BAT_X0"] + P["BAT_W"] + P["BAT_CLR"],
                 P["BAT_Y0"] + P["BAT_H"] + P["BAT_CLR"])
RIB_BOT = m.rect(P["BAT_X0"], 3.0, P["BAT_X0"] + 39.5, P["BAT_Y0"] - P["BAT_CLR"])
RIB_TOP = m.rect(P["BAT_X0"], P["BAT_Y0"] + P["BAT_H"] + P["BAT_CLR"],
                 P["BAT_X0"] + P["BAT_W"], P["BAT_Y0"] + P["BAT_H"] + 2.0)
RIB_RIGHT = m.rect(P["BAT_X0"] + P["BAT_W"] + P["BAT_CLR"], P["BAT_Y0"],
                   P["BAT_X0"] + P["BAT_W"] + 1.0, P["BAT_Y0"] + P["BAT_H"])
RIBS = m.u(RIB_BOT, RIB_TOP, RIB_RIGHT, *[
    m.rect(P["WALL"], 6.0, 8.5, 8.0), m.rect(P["WALL"], 32.0, 8.5, 34.0)])

# speaker
SPK_RING = m.d(m.circ(P["SPK_CX"], P["SPK_CY"], 8.3),
               m.circ(P["SPK_CX"], P["SPK_CY"], 7.4))
SPK_RING = m.d(m.d(SPK_RING, BAT_CLR.buffer(0.1)), POSTS)
SPK_RING = SPK_RING.intersection(CAV)
SPK_RECESS = m.circ(P["SPK_CX"], P["SPK_CY"], P["SPK_RECESS_D"] / 2.0)
GRILLE = m.u(*[m.circ(P["SPK_CX"] + r * math.cos(math.radians(a)),
                      P["SPK_CY"] + r * math.sin(math.radians(a)),
                      P["GRILLE_HOLE_D"] / 2.0)
               for r, a0 in ((P["GRILLE_R1"], 90.0), (P["GRILLE_R2"], 60.0))
               for a in [a0 + (360.0 / 6.0) * k for k in range(6)]])

POGO = m.u(*[m.circ(P["POGO_X0"] + P["POGO_PITCH"] * k, P["POGO_Y"], P["POGO_D"] / 2.0)
              for k in range(P["POGO_N"])])
POGO_REC = m.rect(*P["POGO_RECESS"])

# front shell pieces
SKIRT = m.d(m.rrect(W / 2, H / 2, P["SKIRT_W"], P["SKIRT_H"], P["SKIRT_R"]),
            m.rrect(W / 2, H / 2, P["SKIRT_IN_W"], P["SKIRT_IN_H"], P["SKIRT_R"]))
SKIRT = m.d(SKIRT, m.rect(*P["SKIRT_RELIEF"]))
PLATE = OUTER


def rgb_chords(z):
    """Stepped approximation of the 2 x dia 3.0 light guide holes (axis = x)."""
    r = P["RGB_D"] / 2.0
    dz = z - P["RGB_ZC"]
    if abs(dz) >= r:
        return None
    w = math.sqrt(r * r - dz * dz)
    return m.u(*[m.rect(-0.2, yc - w, P["WALL"] + 0.12, yc + w) for yc in P["RGB_Y"]])


# ------------------------------------------------------------------ regions
def back_region(z):
    if z < P["Z_PLATE"]:
        g = m.d(OUTER, GRILLE)
        g = m.d(g, POGO)
        if z < 0.4:
            g = m.d(g, POGO_REC)
        if z >= P["Z_PLATE"] - P["SPK_RECESS_DEPTH"]:
            g = m.d(g, SPK_RECESS)
        return g
    g = WALL
    if z < 3.5:
        g = m.u(g, RIBS)
    if z < 2.7:
        g = m.u(g, SPK_RING)
    if z < P["PILOT_TOP"]:
        g = m.u(g, POSTS)
        if z >= P["PILOT_BOTTOM"]:
            g = m.d(g, PILOTS)
    if P["SW_Z"][0] <= z <= P["SW_Z"][1]:
        g = m.d(g, m.rect(*P["SW"]))
    if P["USBC_Z"][0] <= z <= P["USBC_Z"][1]:
        g = m.d(g, m.rect(*P["USBC"]))
    ch = rgb_chords(z)
    if ch is not None:
        g = m.d(g, ch)
    return g


def front_region(z):
    if z < P["Z_PCB"]:
        return m.Polygon()
    if z < 15.0:
        return POSTS
    if z < P["Z_FOAM"]:
        return m.u(SKIRT, m.d(POSTS, m.rect(*P["SKIRT_RELIEF"])))
    g = m.d(PLATE, WINDOW)
    g = m.d(g, BUTTONS)
    if z < P["Z_FOAM"] + P["FOAM_DEPTH"]:
        g = m.d(g, FOAM_RING)
        g = m.d(g, SCREW_HOLES)
        return g
    if z < P["D"] - P["CBORE_DEPTH"]:
        g = m.d(g, SCREW_HOLES)
        return g
    g = m.d(g, SCREW_CB)
    return g


def levels_back():
    lv = [0.0, 0.4, P["Z_PLATE"] - P["SPK_RECESS_DEPTH"], P["Z_PLATE"], 2.7, 3.5,
          P["PILOT_BOTTOM"], P["SW_Z"][0]]
    lv += [round(P["RGB_ZC"] - P["RGB_D"] / 2.0 + 0.1 * i, 3) for i in range(
        int(round(P["RGB_D"] / 0.1)) + 1)]
    lv += [P["PILOT_TOP"], P["PILOT_TOP"], P["SW_Z"][1], P["USBC_Z"][0], P["USBC_Z"][1],
           P["Z_FOAM"]]
    return sorted(set(lv))


def levels_front():
    return [P["Z_PCB"], 15.0, P["Z_FOAM"], P["Z_FOAM"] + P["FOAM_DEPTH"],
            P["D"] - P["CBORE_DEPTH"], P["D"]]


# ------------------------------------------------------------------ build
def build():
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(PROBE, exist_ok=True)
    rep = {}

    back = m.mesh_solid(levels_back(), back_region)
    front = m.mesh_solid(levels_front(), front_region)

    for name, tris, path in (
            ("back_shell", back, os.path.join(OUT, "case_pocket_v031_back_shell.STL")),
            ("front_shell", front, os.path.join(OUT, "case_pocket_v031_front_shell.STL"))):
        mu.write_stl(tris, path, header="car-edc v0.3.1")
        lo, hi = mu.bbox(tris)
        st = mu.watertight_stats(tris)
        vol = mu.volume(tris)
        rep[name] = dict(
            path=path, n_tri=int(len(tris)),
            bbox_min=[round(float(v), 3) for v in lo],
            bbox_max=[round(float(v), 3) for v in hi],
            size=[round(float(v), 3) for v in (hi - lo)],
            volume_cm3=round(vol / 1000.0, 3),
            watertight=st,
        )
        print("%-11s tris=%6d size=%.3f x %.3f x %.3f vol=%7.2f cm3 open=%d nonman=%d"
              % (name, len(tris), hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2],
                 vol / 1000.0, st["open_edges"], st["nonmanifold_edges"]))

    # ---- functional spot checks (point inside solid?) -----------------------
    checks = [
        ("front window open", front, (P["WIN_CX"], WIN_CY, 17.25), False),
        ("front button open", front, (BTN_X[0], btn_y, 17.25), False),
        ("front plate solid", front, (5.0, 5.0, 17.25), True),
        ("front screw hole open", front, (P["SCREW_X"], P["SCREW_Y"][0], 17.0), False),
        ("front counterbore open", front, (P["SCREW_X"] + 1.6, P["SCREW_Y"][0], 17.8), False),
        ("front skirt solid", front, (2.4, 20.0, 15.75), True),
        ("front collar solid", front, (55.0, 26.0 + 2.6, 14.0), True),
        ("back plate solid", back, (20.0, 20.0, 0.75), True),
        ("back grille open", back, (P["SPK_CX"], P["SPK_CY"] + P["GRILLE_R1"], 0.3), False),
        ("back cavity empty", back, (20.0, 20.0, 8.0), False),
        ("back post solid", back, (P["SCREW_X"] - 2.5, P["SCREW_Y"][0], 9.0), True),
        ("back pilot open", back, (P["SCREW_X"], P["SCREW_Y"][0], 8.0), False),
        ("back switch open", back, (59.2, 18.0, 9.0), False),
        ("back usbc open", back, (59.2, 5.0, 15.0), False),
        ("back rgb open", back, (0.75, 28.0, 14.0), False),
        ("back rib solid", back, (2.5, 3.9, 2.5), True),
        ("back speaker ring solid", back, (P["SPK_CX"], P["SPK_CY"] + 8.0, 2.0), True),
        ("back battery bay empty", back, (20.0, 20.0, 6.0), False),
    ]
    spot = []
    for label, tris, pt, want in checks:
        got = mu.inside_point(tris, pt)
        ok = got == want
        spot.append(dict(check=label, point=list(pt), want=want, got=bool(got), ok=ok))
        print("  %-26s %s  %s" % (label, "ok" if ok else "MISMATCH", "inside" if got else "outside"))

    # assembled envelope
    all_tris = []
    bi = mu.read_stl(rep["back_shell"]["path"])
    fi = mu.read_stl(rep["front_shell"]["path"])
    all_tris.append(bi)
    all_tris.append(fi)
    import numpy as np
    allv = np.concatenate(all_tris, axis=0)
    lo, hi = mu.bbox(allv)
    rep["assembly"] = dict(
        bbox_min=[round(float(v), 3) for v in lo],
        bbox_max=[round(float(v), 3) for v in hi],
        size=[round(float(v), 3) for v in (hi - lo)],
        n_tri=int(len(bi) + len(fi)),
    )
    print("assembly   size=%.3fx%.3fx%.3f (target 60/40/18 +-0.15)"
          % tuple(rep["assembly"]["size"]))
    rep["spot_checks"] = spot

    # clearance claims (analytic, from parameters)
    rep["clearances"] = dict(
        skirt_to_cavity_per_side=round(
            (P["W"] - 2 * P["WALL"] - P["SKIRT_W"]) / 2.0, 3),
        screen_module_gap_to_window_per_side=round(
            (P["SCR_MOD_W"] - P["WIN_W"]) / 2.0, 3),
        battery_clearance_per_side=P["BAT_CLR"],
        usbc_clearance_per_side=0.1,
        switch_clearance_per_side=0.1,
        screw_pilot_engagement_mm=round(P["PILOT_TOP"] - 6.0, 3),
    )
    with open(os.path.join(PROBE, "build_v031_report.json"), "w", encoding="utf-8") as f:
        json.dump(rep, f, indent=2, ensure_ascii=False)
    print("\nreport -> probe/build_v031_report.json")
    return rep


if __name__ == "__main__":
    build()
