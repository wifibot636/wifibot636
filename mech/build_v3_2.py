"""build_v3_2.py - car-edc V3.2-A structure review geometry (NOT printable).

Lead m01564 / m01579: the SIQ-02FVS3 dial moves to the PCB FRONT (deck face),
axis z, disc dia 14.5 x 2.0 at z 20..22, encoder body 11.1 x 10 x 2.0 at
z 18..20 (total 4.0 from the PCB front plane).  Consequences vs v3.1:

  * right-wall dial slot REMOVED (wall solid again), no local widening
  * battery stays at case (28, 20) - the dial is above the PCB, no interference
  * deck keys (per Lead): SW9 throttle (14,7), SW10 brake (34,6),
    SW6 ignition (24,12.5), SW7 mode (36,12.5)
  * SWD pogo window (5 x dia 1.8 + 0.5 recess, case y 13.4..26.6) unchanged
  * no RGB window (D3/D4/D5 sit in the open deck area)

Frames: x 0..60 right, y 0..40 up (+y towards the screen), z 0..22 forward.
"""
import os
import json
import numpy as np
from shapely.ops import unary_union
from shapely.geometry import box, Point

import meshgen as m
import meshutil as mu
import build_v3 as b3

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "exports")
PROBE = os.path.join(HERE, "probe")

P = b3.P
P.update(
    BAT_CX=28.0, BAT_CY=20.0,
    DIAL_CX=51.0, DIAL_CY=8.7, DIAL_R=7.25,   # Lead m01655: x->51.0 (wall 0.25), y->8.7
    DIAL_Z0=20.0, DIAL_Z1=22.0,          # dial disc drop-in plane
    ENC_Z0=18.0, ENC_Z1=20.0, ENC_W=11.1, ENC_H=10.0,
    POGO_X=5.2, POGO_Y=20.0, POGO_PITCH=2.54,
)

# deck controls (Lead m01579)
SW_KEYS = [("throttle", 14.0, 7.0), ("brake", 34.0, 5.9)]
TACT_KEYS = [("ignition", 24.0, 12.5), ("mode", 36.0, 12.5)]
SW_W, SW_H, SW_T = 12.8, 5.8, 7.3
LEV_W, LEV_H, LEV_T = 3.0, 3.0, 10.0
SWEEP_W, SWEEP_H = 4.0, 7.0              # lever swing envelope (plan)
TACT = 5.1        # tact BODY footprint (xy), TS-1187A-B-I-B is 5.1 x 5.1
TACT_H = 4.5      # Lead m01949: TS-1187A-B-I-B H4.5 -> cap top z22.5, 0.5 mm proud of dial

BACK_BANDS = [
    (0.0, 0.5, "plate + speaker recess + pogo recess"),
    (0.5, 1.0, "plate + speaker recess + pogo holes"),
    (1.0, 1.5, "plate + grille holes + pogo holes"),
    (1.5, 5.6, "speaker chamber walls"),
    (5.6, 6.6, "chamber lid"),
    (6.6, 10.5, "walls + posts"),
    (10.5, 15.5, "walls + post rings"),
    (15.5, 16.0, "walls + post rings + pwr slot"),
    (16.0, 16.4, "walls + post rings + pwr + usb-c"),
    (16.4, 18.0, "pcb ledge + pwr + usb-c"),
]

FRONT_BANDS = [
    (18.0, 19.5, "deck rim + screen frame + ports"),
    (19.5, 20.5, "screen frame only"),
    (20.5, 22.0, "bezel plate + window"),
]


def pogo_ys():
    return [P["POGO_Y"] + (i - 2) * P["POGO_PITCH"] for i in range(5)]


def pogo_holes():
    return unary_union([m.circ(P["POGO_X"], y, 0.9) for y in pogo_ys()])


def pogo_recess():
    return m.rect(P["POGO_X"] - 1.6, pogo_ys()[0] - 1.0,
                  P["POGO_X"] + 1.6, pogo_ys()[-1] + 1.0)


def back_region(z):
    base = b3.outline()
    if z < 0.5:
        return m.d(m.d(base, m.circ(P["SPK_CX"], P["SPK_CY"], P["SPK_R"] + 0.2)),
                   pogo_recess())
    if z < 1.0:
        return m.d(m.d(base, m.circ(P["SPK_CX"], P["SPK_CY"], P["SPK_R"] + 0.2)),
                   pogo_holes())
    if z < 1.5:
        return m.d(m.d(base, b3.grille_holes()), pogo_holes())
    if z < 5.6:
        return m.d(base, m.rect(2.5, 2.5, 57.5, 37.5))
    if z < 6.6:
        return base
    if z < 16.4:
        if z >= 10.5:
            reg = m.u(m.d(base, b3.cavity()), b3.post_rings())
        else:
            reg = m.u(m.d(base, b3.cavity()), b3.post_circles())
        if z >= 15.5:
            reg = m.d(reg, b3.pwr_slot())
        if z >= 16.0:
            reg = m.d(reg, b3.usbc_slot())
        return reg
    reg = m.d(base, b3.pcb_footprint())
    return m.d(m.d(reg, b3.usbc_slot()), b3.pwr_slot())


def front_region(z):
    base = b3.outline()
    if z < 19.5:
        reg = m.d(m.d(m.d(base, b3.deck_open()), b3.screen_clear()),
                  b3.screw_holes())
        reg = m.d(reg, b3.usbc_slot())
        return m.d(reg, b3.pwr_slot())
    base = m.d(base, m.rect(-0.5, -0.5, 60.5, 16.5))      # deck open to the sky
    if z < 20.5:
        return m.d(m.d(base, b3.screen_clear()), b3.screw_holes())
    return m.d(m.d(base, b3.window()), b3.screw_holes())


def components():
    comp = b3.components()
    comp.pop("wheel", None)
    comp.pop("enc_body", None)
    # drop the v3.0 placeholder switches/tacts (fixed 14,7 / 46,7 / 24,12.5 / 36,12.5)
    for k in ("msw0", "msw1", "lever0", "lever1", "tact0", "tact1"):
        comp.pop(k, None)
    comp["dial"] = b3.cyl_z(P["DIAL_CX"], P["DIAL_CY"], P["DIAL_R"],
                            P["DIAL_Z0"], P["DIAL_Z1"])
    comp["enc_body"] = b3.box_center(P["DIAL_CX"], P["DIAL_CY"],
                                     (P["ENC_Z0"] + P["ENC_Z1"]) / 2,
                                     P["ENC_W"], P["ENC_H"],
                                     P["ENC_Z1"] - P["ENC_Z0"])
    for nm, x, y in SW_KEYS:
        comp["sw_" + nm] = b3.box_center(x, y, 18.0 + SW_T / 2, SW_W, SW_H, SW_T)
        comp["lever_" + nm] = b3.box_center(x, y, 18.0 + SW_T + LEV_T / 2,
                                            LEV_W, LEV_H, LEV_T)
    for nm, x, y in TACT_KEYS:
        comp["tact_" + nm] = b3.box_center(x, y, 18.0 + TACT_H / 2,
                                           TACT, TACT, TACT_H)
    return comp


def clearances():
    cx, cy = P["DIAL_CX"], P["DIAL_CY"]
    r = P["DIAL_R"]
    disc = box(cx - r, cy - r, cx + r, cy + r)
    body = box(cx - P["ENC_W"] / 2, cy - P["ENC_H"] / 2,
               cx + P["ENC_W"] / 2, cy + P["ENC_H"] / 2)
    deck = box(2.5, 2.5, 57.5, 16.5)
    out = {
        "dial_center": [cx, cy],
        "dial_disc_bbox": [round(v, 3) for v in disc.bounds],
        "dial_disc_z": [P["DIAL_Z0"], P["DIAL_Z1"]],
        "enc_body_bbox": [round(v, 3) for v in body.bounds],
        "enc_body_z": [P["ENC_Z0"], P["ENC_Z1"]],
        "disc_to_screen_frame_edge": round((16.5 - 0.0) - disc.bounds[3], 3),
        "disc_to_case_right": round(60.0 - disc.bounds[2], 3),
        "disc_to_case_left": round(disc.bounds[0] - 0.0, 3),
        "disc_overhang_bottom_rim": round(2.5 - disc.bounds[1], 3),
        "disc_overhang_right_rim": round(disc.bounds[2] - 57.5, 3),
        "disc_z_to_rim_top": round(P["DIAL_Z0"] - 19.5, 3),
        "body_to_deck_edges": [round(body.bounds[0] - deck.bounds[0], 3),
                               round(body.bounds[1] - deck.bounds[1], 3),
                               round(deck.bounds[2] - body.bounds[2], 3),
                               round(deck.bounds[3] - body.bounds[3], 3)],
        "body_on_pcb": bool(b3.P["W"] and body.bounds[0] >= 2.5 and
                            body.bounds[2] <= 57.5 and body.bounds[1] >= 2.5 and
                            body.bounds[3] <= 37.5),
    }
    # brake lever envelope vs the two tacts and the dial keep-out
    bx, by = dict((k, (x, y)) for k, x, y in SW_KEYS)["brake"]
    sweep = box(bx - SWEEP_W / 2, by - SWEEP_H / 2, bx + SWEEP_W / 2, by + SWEEP_H / 2)
    keep = Point(cx, cy).buffer(r + 0.3, quad_segs=32)
    out["brake_center"] = [bx, by]
    out["brake_lever_sweep_bbox"] = [round(v, 3) for v in sweep.bounds]
    for nm, tx, ty in TACT_KEYS:
        tact = box(tx - TACT / 2, ty - TACT / 2, tx + TACT / 2, ty + TACT / 2)
        out["brake_sweep_to_%s" % nm] = round(sweep.distance(tact), 3)
    out["brake_body_to_dial_keepout"] = round(keep.distance(
        box(bx - SW_W / 2, by - SW_H / 2, bx + SW_W / 2, by + SW_H / 2)), 3)
    out["brake_sweep_to_dial_keepout"] = round(keep.distance(sweep), 3)
    return out


def point_checks(back, front):
    cy = P["SCR_CY"]
    ys = pogo_ys()
    return [
        ("back plate solid", back, (20.0, 20.0, 0.3), True),
        ("back speaker recess open", back, (P["SPK_CX"] + 8.0, P["SPK_CY"], 0.5), False),
        ("back grille hole open", back, (P["SPK_CX"], P["SPK_CY"] + P["GRILLE_R1"], 1.25), False),
        ("back pogo hole open", back, (P["POGO_X"], ys[2], 1.25), False),
        ("back pogo wall between pins", back, (P["POGO_X"], ys[2] + 1.27, 1.25), True),
        ("back chamber empty", back, (30.0, 30.0, 3.0), False),
        ("back chamber lid solid", back, (30.0, 30.0, 6.1), True),
        ("back cavity empty", back, (20.0, 20.0, 10.0), False),
        ("back right wall solid (no dial slot)", back, (59.3, 10.0, 13.4), True),
        ("back right wall solid low", back, (59.3, 10.0, 8.0), True),
        ("back post solid", back, (P["POST_XY"][0][0] + 2.0, P["POST_XY"][0][1], 8.0), True),
        ("back post pilot open", back, (P["POST_XY"][0][0], P["POST_XY"][0][1], 14.0), False),
        ("back usb-c open", back, (0.7, 6.0, 17.0), False),
        ("back pwr slot open", back, (0.7, 14.0, 17.0), False),
        ("front rim solid", front, (1.0, 21.0, 18.5), True),
        ("front deck open", front, (20.0, 8.0, 18.5), False),
        ("front window open", front, (P["SCR_CX"], cy, 21.0), False),
        ("front bezel solid", front, (P["SCR_CX"], 38.5, 21.0), True),
        ("front bezel at old RGB spot solid", front, (4.0, 21.0, 21.7), True),
        ("front screen frame solid", front, (6.0, cy, 19.0), True),
        ("front screw hole open", front, (P["POST_XY"][0][0], P["POST_XY"][0][1], 21.0), False),
        ("front usb-c open", front, (0.7, 6.0, 19.0), False),
        ("front pwr slot open", front, (0.7, 14.0, 19.0), False),
        # v3.2-A-final: V1/V2 DNP keys removed -> their old spots must be open deck
        ("front deck open at old SW3 (30,8.5)", front, (30.0, 8.5, 18.5), False),
        ("front deck open at old SW13 (46,15)", front, (46.0, 15.0, 18.5), False),
    ]


def main():
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(PROBE, exist_ok=True)
    rep = {"version": "v3.2-A-final-H4.5",
           "note": "dial on the PCB FRONT (deck face), axis z; right-wall slot "
                   "removed; final review package (NOT printable)",
           "tact": dict(height=TACT_H, body_xy=[TACT, TACT], top_z=18.0 + TACT_H,
                        dial_top_z=P["DIAL_Z1"],
                        delta_proud=round((18.0 + TACT_H) - P["DIAL_Z1"], 3),
                        flush_with_dial=abs((18.0 + TACT_H) - P["DIAL_Z1"]) < 1e-9,
                        judgement="basically flush: cap 0.5 mm proud of dial top",
                        part="TS-1187A-B-I-B 5.1x5.1 P3.70 H4.5"),
           "dnp_removed_on_v3": ["SW2 TS-1187A", "SW3", "SW12", "SW13",
                                 "J3 TH2.54_8P",
                                 "J6/JP1/JP2 XH2.54 (flat/1.25 or DNP)",
                                 "J2 -> bare solder pads"],
           "params": dict(
               W=P["W"], H=P["H"], D=P["D"], R=P["R"], WALL=P["WALL"],
               BAT_CX=P["BAT_CX"], BAT_CY=P["BAT_CY"],
               DIAL_CX=P["DIAL_CX"], DIAL_CY=P["DIAL_CY"],
               DIAL_R=P["DIAL_R"], DIAL_Z0=P["DIAL_Z0"], DIAL_Z1=P["DIAL_Z1"],
               ENC_W=P["ENC_W"], ENC_H=P["ENC_H"],
               ENC_Z0=P["ENC_Z0"], ENC_Z1=P["ENC_Z1"],
               POGO_Y0=P["POGO_Y"] - 2 * P["POGO_PITCH"],
               POGO_Y1=P["POGO_Y"] + 2 * P["POGO_PITCH"],
               keys=dict(SW9_throttle=[14.0, 7.0], SW10_brake=[34.0, 5.9],
                         SW6_ignition=[24.0, 12.5], SW7_mode=[36.0, 12.5]),
               POST_XY=list(P["POST_XY"]),
           )}

    back = m.mesh_solid([b[0] for b in BACK_BANDS] + [18.0], back_region)
    front = m.mesh_solid([b[0] for b in FRONT_BANDS] + [22.0], front_region)

    for name, tris, fn in (("back_shell", back, "case_v3_2_back_shell.STL"),
                           ("front_shell", front, "case_v3_2_front_shell.STL")):
        path = os.path.join(OUT, fn)
        mu.write_stl(tris, path, header="car-edc v3.2-A review")
        lo, hi = mu.bbox(tris)
        st = mu.watertight_stats(tris)
        vol = mu.volume(tris)
        rep[name] = dict(path=path, n_tri=int(len(tris)),
                         size=[round(float(v), 3) for v in (hi - lo)],
                         volume_cm3=round(vol / 1000.0, 3), watertight=st)
        print("%-11s tris=%6d size=%.3f x %.3f x %.3f vol=%7.2f cm3 "
              "open=%d nonman=%d" % (name, len(tris), hi[0] - lo[0],
                                     hi[1] - lo[1], hi[2] - lo[2], vol / 1000.0,
                                     st["open_edges"], st["nonmanifold_edges"]))

    bad = 0
    checks = []
    for nm, tris, pt, want in point_checks(back, front):
        got = mu.inside_point(tris, pt)
        ok = (got == want)
        bad += 0 if ok else 1
        checks.append(dict(name=nm, point=list(pt), expect=want, got=bool(got), ok=ok))
        print("  %-42s %s %s" % (nm, "ok " if ok else "MISMATCH",
                                 tuple(round(v, 2) for v in pt)))
    rep["checks"] = checks
    rep["checks_failed"] = bad
    rep["clearances"] = clearances()
    print("clearances:", json.dumps(rep["clearances"], ensure_ascii=False))

    lo_b, hi_b = mu.bbox(back)
    lo_f, hi_f = mu.bbox(front)
    lo = np.minimum(lo_b, lo_f)
    hi = np.maximum(hi_b, hi_f)
    rep["assembly_size"] = [round(float(v), 3) for v in (hi - lo)]
    print("assembly shells size = %.3f x %.3f x %.3f" % tuple(hi - lo))

    np.savez(os.path.join(PROBE, "v3_2_components.npz"),
             **{k: v for k, v in components().items()})
    with open(os.path.join(PROBE, "build_v3_2_report.json"), "w",
              encoding="utf-8") as f:
        json.dump(rep, f, ensure_ascii=False, indent=1)
    print("report ->", os.path.join(PROBE, "build_v3_2_report.json"))
    if bad:
        raise SystemExit("FAILED %d point checks" % bad)


if __name__ == "__main__":
    main()
