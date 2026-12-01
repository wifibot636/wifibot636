"""build_v3.py - car-edc V3 (racing) structure v3.0, review geometry.

Shells are generated as z-band prisms with meshgen.mesh_solid(); the internal
components (screen module, PCB, battery, speaker, wheel encoder, switches) are
rendered as proxy solids so that the review renders show the layout.

Coordinate system (same as v0.3.1):
    x 0..60   left -> right
    y 0..40   bottom -> top   (y = 40 is the screen/top edge)
    z 0..22   back outer face -> front outer face

Z stack (22.0 mm):
    0.0 - 1.5  back plate (speaker recess 1.0 + 0.5 floor with grille holes)
    1.5 - 4.9  speaker chamber (~6.5 cm3 sealed)
    4.9 - 5.9  chamber lid / battery shelf
    5.9 - 15.4 battery 903040 (40 x 30 x 9.5)
   15.4 - 16.4 wiring gap
   16.4 - 18.0 PCB 1.6 (front face = deck at z=18.0)
   18.0 - 20.5 LCD module 40 x 22 x 2.5
   20.5 - 22.0 front bezel 1.5 (window 34.5 x 18.5)

Parts:
    back_shell  z 0.0 .. 18.0  (walls + chamber + lid + 2 x M2 posts)
    front_shell z 18.0 .. 22.0 (bezel + screen frame + deck rim 1.5)
"""
import os
import json
import math
import numpy as np
from shapely.geometry import box as sbox
from shapely.ops import unary_union

import meshgen as m
import meshutil as mu

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "exports")
PROBE = os.path.join(HERE, "probe")

# ---------------------------------------------------------------- parameters
P = dict(
    W=60.0, H=40.0, D=22.0, R=3.0,
    WALL=1.5,
    # z levels
    Z_BACK_PLATE=1.5, Z_SPK_RECESS=1.0,
    Z_CHAMBER_TOP=5.6, Z_LID_TOP=6.6,
    Z_PCB_BOT=16.4, Z_PCB_TOP=18.0,
    Z_SCREEN_TOP=20.5, Z_TOP=22.0,
    Z_POST_BOT=6.6, Z_POST_TOP=16.4, Z_POST_PILOT_BOT=11.0,
    # screen
    SCR_CX=30.0, SCR_CY=27.25, WIN_W=34.5, WIN_H=18.5, WIN_R=1.0,
    MOD_W=40.0, MOD_H=22.0, MOD_T=2.5,
    # PCB
    PCB_W=55.0, PCB_H=35.0,
    # battery
    BAT_W=40.0, BAT_H=30.0, BAT_T=9.5, BAT_CX=28.0, BAT_CY=20.0,
    # speaker
    SPK_CX=30.0, SPK_CY=13.0, SPK_R=10.0, SPK_DRV_T=4.1,
    GRILLE_R1=2.6, GRILLE_R2=5.2, GRILLE_HOLE_R=0.4,
    # screws (M2 self tapping, only 2 because the battery fills the cavity)
    POST_R=3.0,        # outer dia 6
    POST_PILOT_R=0.65,  # pilot dia 1.3
    POST_XY=[(4.7, 36.0), (55.3, 36.0)],
    SCR_HOLE_R=1.35,   # dia 2.7 clearance through bezel/frame
    # wheel encoder (SIQ-02FVS3-360): axis along X, right side
    WHL_CX=60.0, WHL_CY=10.0, WHL_CZ=14.0, WHL_R=7.25, WHL_LEN=6.0,
    ENC_BOX=(50.0, 4.0, 58.0, 16.0, 7.0, 16.4),   # x0,y0,x1,y1,z0,z1
    # micro switches (HX DM1-3P) on the deck, lever printed separately
    MSW_SIZE=(12.8, 5.8, 7.3), MSW_LEVER=(3.0, 3.0, 10.0),
    MSW_XY=[(14.0, 7.0), (46.0, 7.0)],
    # 5.1 mm tactile switches, no caps
    TACT_SIZE=(5.1, 5.1, 5.1), TACT_XY=[(24.0, 12.5), (36.0, 12.5)],
    # USB-C 16P on the left wall, power switch also left wall
    USBC=(2.0, 11.0, 16.0, 19.5),   # y0,y1,z0,z1
    PWR=(12.0, 16.0, 15.5, 19.5),   # y0,y1,z0,z1
)

W, H, R, WALL = P["W"], P["H"], P["R"], P["WALL"]
CX, CY = W / 2.0, H / 2.0


def outline():
    return m.rrect(CX, CY, W, H, R)


def cavity():
    return m.rrect(CX, CY, W - 2 * WALL, H - 2 * WALL, 2.0)


def pcb_footprint():
    return m.rect(CX - P["PCB_W"] / 2, CY - P["PCB_H"] / 2,
                  CX + P["PCB_W"] / 2, CY + P["PCB_H"] / 2)


def screen_clear():
    return m.rrect(P["SCR_CX"], P["SCR_CY"], P["MOD_W"] + 0.6, P["MOD_H"] + 0.6, 1.2)


def window():
    return m.rrect(P["SCR_CX"], P["SCR_CY"], P["WIN_W"], P["WIN_H"], P["WIN_R"])


def grille_holes():
    gs = []
    for i in range(6):
        a = math.radians(90 + i * 60)
        gs.append(m.circ(P["SPK_CX"] + P["GRILLE_R1"] * math.cos(a),
                         P["SPK_CY"] + P["GRILLE_R1"] * math.sin(a),
                         P["GRILLE_HOLE_R"]))
    for i in range(6):
        a = math.radians(60 + i * 60)
        gs.append(m.circ(P["SPK_CX"] + P["GRILLE_R2"] * math.cos(a),
                         P["SPK_CY"] + P["GRILLE_R2"] * math.sin(a),
                         P["GRILLE_HOLE_R"]))
    return unary_union(gs)


def post_circles():
    return unary_union([m.circ(x, y, P["POST_R"]) for x, y in P["POST_XY"]])


def post_rings():
    return unary_union([m.d(m.circ(x, y, P["POST_R"]),
                            m.circ(x, y, P["POST_PILOT_R"])) for x, y in P["POST_XY"]])


def screw_holes():
    return unary_union([m.circ(x, y, P["SCR_HOLE_R"]) for x, y in P["POST_XY"]])


def wheel_slot():
    return m.rect(58.3, P["WHL_CY"] - P["WHL_R"] - 0.25,
                  60.3, P["WHL_CY"] + P["WHL_R"] + 0.25)


def usbc_slot():
    y0, y1, z0, z1 = P["USBC"]
    return m.rect(-0.3, y0, 1.7, y1)


def pwr_slot():
    y0, y1, z0, z1 = P["PWR"]
    return m.rect(-0.3, y0, 1.7, y1)


def deck_open():
    """Deck opening of the front shell: the PCB front face stays exposed."""
    return m.rect(CX - P["PCB_W"] / 2, CY - P["PCB_H"] / 2,
                  CX + P["PCB_W"] / 2, 16.5)


# ------------------------------------------------------------------ shells
BACK_BANDS = [
    (0.0, 1.0, "plate + speaker recess"),
    (1.0, 1.5, "plate + grille holes"),
    (1.5, 5.6, "speaker chamber walls"),
    (5.6, 6.6, "chamber lid"),
    (6.6, 6.95, "walls + posts"),
    (6.95, 10.5, "walls + posts + wheel slot"),
    (10.5, 15.5, "walls + post rings + wheel slot"),
    (15.5, 16.0, "walls + post rings + wheel slot + pwr slot"),
    (16.0, 16.4, "walls + post rings + wheel slot + pwr + usb-c"),
    (16.4, 18.0, "pcb ledge + wheel slot + pwr + usb-c"),
]

FRONT_BANDS = [
    (18.0, 19.5, "deck rim 1.5 + screen frame"),
    (19.5, 20.5, "screen frame only"),
    (20.5, 22.0, "bezel plate + window"),
]


def back_region(z):
    base = outline()
    if z < 1.0:
        return m.d(base, m.circ(P["SPK_CX"], P["SPK_CY"], P["SPK_R"] + 0.2))
    if z < 1.5:
        return m.d(base, grille_holes())
    if z < 5.6:
        return m.d(base, m.rect(2.5, 2.5, 57.5, 37.5))
    if z < 6.6:
        return base
    if z < 16.4:
        reg = m.u(m.d(base, cavity()), post_circles())
        if z >= 10.5:
            reg = m.u(m.d(base, cavity()), post_rings())
        if z >= 6.95:
            reg = m.d(reg, wheel_slot())
        if z >= 15.5:
            reg = m.d(reg, pwr_slot())
        if z >= 16.0:
            reg = m.d(reg, usbc_slot())
        return reg
    reg = m.d(base, pcb_footprint())
    return m.d(m.d(m.d(reg, wheel_slot()), usbc_slot()), pwr_slot())


def front_region(z):
    base = outline()
    if z < 19.5:
        reg = m.d(m.d(m.d(base, deck_open()), screen_clear()), screw_holes())
        reg = m.d(m.d(reg, wheel_slot()), usbc_slot())
        return m.d(reg, pwr_slot())
    base = m.d(base, m.rect(-0.5, -0.5, 60.5, 16.5))   # open deck above the rim
    if z < 20.5:
        return m.d(m.d(base, screen_clear()), screw_holes())
    return m.d(m.d(base, window()), screw_holes())


# ------------------------------------------------------------- proxy solids
def box_solid(x0, y0, z0, x1, y1, z1):
    levels = [z0, z1]
    return m.mesh_solid(levels, lambda z: m.rect(x0, y0, x1, y1))


def box_center(cx, cy, cz, sx, sy, sz):
    return box_solid(cx - sx / 2, cy - sy / 2, cz - sz / 2,
                     cx + sx / 2, cy + sy / 2, cz + sz / 2)


def cyl_x(cy, cz, r, x0, x1, n=48):
    """Cylinder with its axis along X, capped, watertight."""
    tri = []
    for i in range(n):
        a0 = 2 * math.pi * i / n
        a1 = 2 * math.pi * (i + 1) / n
        y0, z0 = cy + r * math.cos(a0), cz + r * math.sin(a0)
        y1, z1 = cy + r * math.cos(a1), cz + r * math.sin(a1)
        p0 = np.array([x0, y0, z0]); p1 = np.array([x1, y0, z0])
        q0 = np.array([x0, y1, z1]); q1 = np.array([x1, y1, z1])
        tri += [[p0, p1, q1], [p0, q1, q0]]
        tri += [[np.array([x0, cy, cz]), q0, p0], [np.array([x1, cy, cz]), p1, q1]]
    return np.array(tri, dtype=np.float64)


def cyl_z(cx, cy, r, z0, z1, n=48):
    tri = []
    for i in range(n):
        a0 = 2 * math.pi * i / n
        a1 = 2 * math.pi * (i + 1) / n
        x0, y0 = cx + r * math.cos(a0), cy + r * math.sin(a0)
        x1, y1 = cx + r * math.cos(a1), cy + r * math.sin(a1)
        b0 = np.array([x0, y0, z0]); b1 = np.array([x1, y1, z0])
        t0 = np.array([x0, y0, z1]); t1 = np.array([x1, y1, z1])
        tri += [[b0, b1, t1], [b0, t1, t0]]
        tri += [[np.array([cx, cy, z0]), b1, b0], [np.array([cx, cy, z1]), t0, t1]]
    return np.array(tri, dtype=np.float64)


def components():
    """Proxy solids for the review renders (not part of the shells)."""
    comp = {}
    # PCB
    comp["pcb"] = box_center(CX, CY, (P["Z_PCB_BOT"] + P["Z_PCB_TOP"]) / 2,
                             P["PCB_W"], P["PCB_H"], 1.6)
    # screen module
    comp["screen"] = box_center(P["SCR_CX"], P["SCR_CY"],
                                (P["Z_PCB_TOP"] + P["Z_SCREEN_TOP"]) / 2,
                                P["MOD_W"], P["MOD_H"], P["MOD_T"])
    # battery
    comp["battery"] = box_center(P["BAT_CX"], P["BAT_CY"], (6.6 + 16.1) / 2,
                                 P["BAT_W"], P["BAT_H"], P["BAT_T"])
    # speaker driver
    comp["speaker"] = cyl_z(P["SPK_CX"], P["SPK_CY"], P["SPK_R"],
                            P["Z_BACK_PLATE"], P["Z_BACK_PLATE"] + P["SPK_DRV_T"])
    # wheel encoder
    comp["wheel"] = cyl_x(P["WHL_CY"], P["WHL_CZ"], P["WHL_R"],
                          P["WHL_CX"] - P["WHL_LEN"] / 2,
                          P["WHL_CX"] + P["WHL_LEN"] / 2)
    x0, y0, x1, y1, z0, z1 = P["ENC_BOX"]
    comp["enc_body"] = box_solid(x0, y0, z0, x1, y1, z1)
    # micro switches + printed levers
    sx, sy, sz = P["MSW_SIZE"]
    lx, ly, lz = P["MSW_LEVER"]
    for i, (x, y) in enumerate(P["MSW_XY"]):
        comp["msw%d" % i] = box_center(x, y, P["Z_PCB_TOP"] + sz / 2, sx, sy, sz)
        comp["lever%d" % i] = box_center(x, y + ly / 2 - 1.0,
                                         P["Z_PCB_TOP"] + sz + lz / 2, lx, ly, lz)
    # tactile switches
    tx, ty, tz = P["TACT_SIZE"]
    for i, (x, y) in enumerate(P["TACT_XY"]):
        comp["tact%d" % i] = box_center(x, y, P["Z_PCB_TOP"] + tz / 2, tx, ty, tz)
    return comp


# ------------------------------------------------------------------- checks
def point_checks(back, front):
    """(name, tris, point, expected_inside) functional spot checks."""
    cy = P["SCR_CY"]
    return [
        ("back plate solid", back, (20.0, 20.0, 0.3), True),
        ("back speaker recess open", back, (P["SPK_CX"] + 8.0, P["SPK_CY"], 0.5), False),
        ("back grille hole open", back, (P["SPK_CX"], P["SPK_CY"] + P["GRILLE_R1"], 1.25), False),
        ("back chamber empty", back, (30.0, 30.0, 3.0), False),
        ("back chamber lid solid", back, (30.0, 30.0, 6.1), True),
        ("back cavity empty", back, (20.0, 20.0, 10.0), False),
        ("back post solid", back, (P["POST_XY"][0][0] + 2.0, P["POST_XY"][0][1], 8.0), True),
        ("back post pilot open", back, (P["POST_XY"][0][0], P["POST_XY"][0][1], 14.0), False),
        ("back wheel slot open", back, (59.3, P["WHL_CY"], 12.0), False),
        ("back usb-c open", back, (0.7, 6.0, 17.0), False),
        ("back pwr slot open", back, (0.7, 14.0, 17.0), False),
        ("back shell right wall solid (above wheel)", back, (59.3, P["WHL_CY"], 20.0), False),
        ("front rim solid", front, (1.0, 21.0, 18.5), True),
        ("front deck open", front, (20.0, 8.0, 18.5), False),
        ("front window open", front, (P["SCR_CX"], cy, 21.0), False),
        ("front bezel solid", front, (P["SCR_CX"], 38.5, 21.0), True),
        ("front screen frame solid", front, (6.0, cy, 19.0), True),
        ("front screw hole open", front, (P["POST_XY"][0][0], P["POST_XY"][0][1], 21.0), False),
        ("front wheel slot open", front, (59.3, P["WHL_CY"], 19.0), False),
        ("front usb-c open", front, (0.7, 6.0, 19.0), False),
        ("front pwr slot open", front, (0.7, 14.0, 19.0), False),
    ]


def main():
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(PROBE, exist_ok=True)
    rep = {}

    back = m.mesh_solid([b[0] for b in BACK_BANDS] + [18.0], back_region)
    front = m.mesh_solid([b[0] for b in FRONT_BANDS] + [22.0], front_region)

    for name, tris, fn in (("back_shell", back, "case_v3_back_shell.STL"),
                           ("front_shell", front, "case_v3_front_shell.STL")):
        path = os.path.join(OUT, fn)
        mu.write_stl(tris, path, header="car-edc v3.0 review")
        lo, hi = mu.bbox(tris)
        st = mu.watertight_stats(tris)
        vol = mu.volume(tris)
        rep[name] = dict(path=path, n_tri=int(len(tris)),
                         bbox_min=[round(float(v), 3) for v in lo],
                         bbox_max=[round(float(v), 3) for v in hi],
                         size=[round(float(v), 3) for v in (hi - lo)],
                         volume_cm3=round(vol / 1000.0, 3), watertight=st)
        print("%-11s tris=%6d size=%.3f x %.3f x %.3f vol=%7.2f cm3 open=%d nonman=%d"
              % (name, len(tris), hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2],
                 vol / 1000.0, st["open_edges"], st["nonmanifold_edges"]))

    checks = []
    bad = 0
    for name, tris, pt, want in point_checks(back, front):
        got = mu.inside_point(tris, pt)
        ok = (got == want)
        bad += 0 if ok else 1
        checks.append(dict(name=name, point=pt, expect=want, got=bool(got), ok=ok))
        print("  %-42s %s %s" % (name, "ok " if ok else "MISMATCH", pt))
    rep["checks"] = checks
    rep["checks_failed"] = bad

    # assembled envelope (shells only, plus wheel overhang noted separately)
    lo_b, hi_b = mu.bbox(back)
    lo_f, hi_f = mu.bbox(front)
    lo = np.minimum(lo_b, lo_f); hi = np.maximum(hi_b, hi_f)
    rep["assembly_size"] = [round(float(v), 3) for v in (hi - lo)]
    print("assembly shells size = %.3f x %.3f x %.3f" % tuple(hi - lo))

    # component proxies are written to a separate npz for the renderer
    comp = components()
    np.savez(os.path.join(PROBE, "v3_components.npz"),
             **{k: v for k, v in comp.items()})
    # chamber volume estimate
    chamber = (55.0 * 35.0) * (P["Z_CHAMBER_TOP"] - P["Z_BACK_PLATE"]) \
        - math.pi * P["SPK_R"] ** 2 * P["SPK_DRV_T"]
    rep["speaker_chamber_cm3"] = round(chamber / 1000.0, 2)
    print("speaker chamber ~ %.2f cm3 (gross %.2f)"
          % (chamber / 1000.0, 55.0 * 35.0 * (P["Z_CHAMBER_TOP"] - 1.5) / 1000.0))

    with open(os.path.join(PROBE, "build_v3_report.json"), "w", encoding="utf-8") as f:
        json.dump(rep, f, ensure_ascii=False, indent=1)
    print("report ->", os.path.join(PROBE, "build_v3_report.json"))
    if bad:
        raise SystemExit("FAILED %d point checks" % bad)


if __name__ == "__main__":
    main()
