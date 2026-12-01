# -*- coding: utf-8 -*-
"""build_carrier_v4_4.py - 3D printed carrier frame that clamps the bare LCD.

Geometry (case frame, mm):
  outer 36.4 x 19.5, centred at (30, 27.25), z 18.2 .. 19.40 (= 1.2 thick)
  central opening 33.0 x 16.0 (FPC folds freely inside)
  right border FPC exit slot 1.5 (x) x 10.0 (y)  -> x46.5..48.0, y22.4..32.4
  two screw tabs at y34.0..37.0: x9.2..11.6 and x48.4..50.8
  M2x3.5 self-tapping from below: counterbore dia3.6 x 0.5 (18.2..18.7),
  through hole dia2.2 (18.7..19.40); screws go up into the shell posts
  top face: 0.5 deep foam recess ring (z18.9..19.4) for the 0.5 foam gasket
"""
import os
import json

import meshgen as m
import meshutil as mu

HERE = os.path.dirname(os.path.abspath(__file__))
EXP = os.path.join(HERE, "exports", "_draft_v4_5")
PROBE = os.path.join(HERE, "probe", "_draft")
os.makedirs(EXP, exist_ok=True)
os.makedirs(PROBE, exist_ok=True)

CX, CY = 30.0, 27.25
W, H = 36.6, 19.7
OPEN_W, OPEN_H = 33.0, 16.0
Z0, Z1 = 18.2, 19.10
CB_Z1 = 18.7          # counterbore floor
RECESS_Z0 = 18.80     # foam recess floor (0.30 deep)
FOAM_W = 35.2         # recess ring outer width
FOAM_H = 18.2         # recess ring outer height
SLOT = (46.5, 22.4, 48.0, 32.4)   # x0,y0,x1,y1
TABS = [(8.0, 34.0, 12.4, 37.0), (47.6, 34.0, 52.0, 37.0)]
POSTS = [(10.2, 35.5), (49.8, 35.5)]


def ring():
    outer = m.rrect(CX, CY, W, H, 1.2)
    inner = m.rrect(CX, CY, OPEN_W, OPEN_H, 1.2)
    return m.d(outer, inner)


def foam_recess():
    outer = m.rrect(CX, CY, FOAM_W, FOAM_H, 1.2)
    inner = m.rrect(CX, CY, OPEN_W, OPEN_H, 1.2)
    return m.d(outer, inner)


def region(z):
    r = ring()
    for (x0, y0, x1, y1) in TABS:
        r = m.u(r, m.rect(x0, y0, x1, y1))
    r = m.d(r, m.rect(*SLOT))
    if z < CB_Z1:
        for (x, y) in POSTS:
            r = m.d(r, m.circ(x, y, 1.8))
    else:
        for (x, y) in POSTS:
            r = m.d(r, m.circ(x, y, 1.1))
    if z >= RECESS_Z0:
        r = m.d(r, foam_recess())
    return r


def main():
    levels = [Z0, CB_Z1, RECESS_Z0, Z1]
    tris = m.mesh_solid(levels, region, weld=1e-4)
    out = os.path.join(EXP, "draft_carrier_v4_5.STL")
    mu.write_stl(tris, out)
    rep = mu.report(out)
    print("carrier:", rep["n_tri"], "tris", rep["size_mm"], "watertight",
          rep["watertight"]["watertight"])

    checks = [
        ("carrier frame solid (left border)", (12.2, 27.25, 18.55), True),
        ("carrier frame solid (right border above slot)", (47.2, 33.5, 18.55), True),
        ("carrier opening void (centre)", (30.0, 27.25, 18.6), False),
        ("carrier FPC slot void", (47.2, 27.0, 18.6), False),
        ("carrier tab solid", (8.7, 34.5, 19.0), True),
        ("carrier screw hole void", (10.2, 35.5, 19.0), False),
        ("carrier counterbore void (bottom)", (10.2, 36.8, 18.4), False),
        ("carrier foam recess floor solid", (12.9, 27.25, 19.0), False),
        ("carrier foam recess wall solid", (12.0, 27.25, 19.0), True),
    ]
    results = []
    for name, p, want in checks:
        got = bool(mu.inside_point(tris, p))
        results.append({"name": name, "point": list(p), "want": want, "got": got,
                        "ok": got == want})
        if got != want:
            print("MISMATCH", name, p, "want", want, "got", got)
    failed = [r for r in results if not r["ok"]]
    print("checks failed:", len(failed))

    data = {
        "version": "v4.5-carrier-frame-0.9",
        "file": out,
        "stl": rep,
        "params": {
            "outer": [W, H], "z": [Z0, Z1], "thickness": round(Z1 - Z0, 3),
            "opening": [OPEN_W, OPEN_H],
            "fpc_slot": {"x": [SLOT[0], SLOT[2]], "y": [SLOT[1], SLOT[3]],
                         "size": [round(SLOT[2] - SLOT[0], 2), round(SLOT[3] - SLOT[1], 2)]},
            "tabs": TABS, "posts": POSTS,
            "screw": "M2x3.0 self-tapping from below; CB dia3.6x0.5, hole dia2.2, post pilot dia1.6 x 2.5 deep",
            "foam_recess": {"depth": round(Z1 - RECESS_Z0, 2),
                            "ring_outer": [FOAM_W, FOAM_H]},
        },
        "point_checks": results,
        "checks_failed": len(failed),
    }
    rp = os.path.join(PROBE, "draft_build_v4_5_carrier_report.json")
    with open(rp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    print("report ->", rp)


if __name__ == "__main__":
    main()
