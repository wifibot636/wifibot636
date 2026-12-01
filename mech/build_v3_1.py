"""build_v3_1.py - car-edc V3.1 structure draft (review geometry, NOT printable).

Change vs v3.0 (Lead decision m01330, pending hw footprint-3D confirmation):
  * SIQ-02FVS3 dial lies FLAT under the PCB (axis = z, hw 2-D confirmed):
    dia 14.5 disc 2.0 thick at z 12.4..14.4, body 11.1 x 10 x 2.0 at
    z 14.4..16.4 -> total envelope 4.0 under the PCB (z 12.4..16.4)
  * dial rim protrudes 3 mm through a slot that only spans the dial thickness
    (slot: z 12.1..14.7, y 2.45..17.55 = dial + 0.3 clearance per side)
  * plain 55 x 35 R2 PCB (the v3.0 BOARD_A/BOARD_B edge notch is dropped)
  * + J5 SWD pogo window in the back plate (5 x dia 1.8 + 0.5 deep recess)
  * (RGB light window removed - D3/D4/D5 moved into the open deck area)
  * + J2 battery pads: no pocket needed (bare pads, wire exits sideways)
Everything else (screen / M2 / USB-C / power switch / tact / microswitch /
battery / 20 mm speaker / 22 mm stack) is unchanged from v3.0.

Frames: x 0..60 right, y 0..40 up (+y = toward the screen), z 0..22 forward.
"""
import os
import json
import math
import numpy as np
from shapely.ops import unary_union

import meshgen as m
import meshutil as mu
import build_v3 as b3

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "exports")
PROBE = os.path.join(HERE, "probe")

P = b3.P
P.update(
    BAT_CX=26.5, BAT_CY=18.0,
    DIAL_CX=55.75, DIAL_CY=10.0, DIAL_R=7.25,
    DIAL_Z0=12.4, DIAL_Z1=14.4,
    ENC_Z0=14.4, ENC_Z1=16.4, ENC_W=11.1, ENC_H=10.0,
    WHSLOT_Y0=2.45, WHSLOT_Y1=17.55,
    WHSLOT_Z0=12.1, WHSLOT_Z1=14.7,
    POGO_X=5.2, POGO_Y=20.0, POGO_PITCH=2.54,
)
W, H, CX, CY = P["W"], P["H"], b3.CX, b3.CY


# ------------------------------------------------------------- 2-D features
def wheel_slot():
    return m.rect(58.3, P["WHSLOT_Y0"], 60.3, P["WHSLOT_Y1"])


def pogo_ys():
    return [P["POGO_Y"] + (i - 2) * P["POGO_PITCH"] for i in range(5)]


def pogo_holes():
    return unary_union([m.circ(P["POGO_X"], y, 0.9) for y in pogo_ys()])


def pogo_recess():
    return m.rect(P["POGO_X"] - 1.6, pogo_ys()[0] - 1.0,
                  P["POGO_X"] + 1.6, pogo_ys()[-1] + 1.0)


def enc_outer():
    """Worst-case encoder body footprint (11.1 may lie along x)."""
    return m.rect(P["DIAL_CX"] - P["ENC_W"], P["DIAL_CY"] - P["ENC_H"] / 2,
                  P["DIAL_CX"], P["DIAL_CY"] + P["ENC_H"] / 2)


# ------------------------------------------------------------------ bands
BACK_BANDS = [
    (0.0, 0.5, "plate + speaker recess + pogo recess"),
    (0.5, 1.0, "plate + speaker recess + pogo holes"),
    (1.0, 1.5, "plate + grille holes + pogo holes"),
    (1.5, 5.6, "speaker chamber walls"),
    (5.6, 6.6, "chamber lid"),
    (6.6, 10.5, "walls + posts"),
    (10.5, 12.1, "walls + post rings"),
    (12.1, 14.7, "walls + post rings + dial slot (dial 2 mm layer)"),
    (14.7, 15.5, "walls + post rings"),
    (15.5, 16.0, "walls + post rings + pwr slot"),
    (16.0, 16.4, "walls + post rings + pwr + usb-c"),
    (16.4, 18.0, "pcb ledge + pwr + usb-c"),
]

FRONT_BANDS = [
    (18.0, 19.5, "deck rim + screen frame + ports"),
    (19.5, 20.5, "screen frame only"),
    (20.5, 22.0, "bezel plate + window"),
]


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
        reg = m.u(m.d(base, b3.cavity()), b3.post_circles())
        if z >= 10.5:
            reg = m.u(m.d(base, b3.cavity()), b3.post_rings())
        if P["WHSLOT_Z0"] <= z < P["WHSLOT_Z1"]:
            reg = m.d(reg, wheel_slot())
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
    base = m.d(base, m.rect(-0.5, -0.5, 60.5, 16.5))   # open deck above the rim
    if z < 20.5:
        return m.d(m.d(base, b3.screen_clear()), b3.screw_holes())
    return m.d(m.d(base, b3.window()), b3.screw_holes())


# ------------------------------------------------------------- proxies
def components():
    comp = b3.components()
    comp.pop("wheel", None)
    comp.pop("enc_body", None)
    comp["dial"] = b3.cyl_z(P["DIAL_CX"], P["DIAL_CY"], P["DIAL_R"],
                            P["DIAL_Z0"], P["DIAL_Z1"])
    comp["enc_body"] = b3.box_center(P["DIAL_CX"] - P["ENC_W"] / 2,
                                     P["DIAL_CY"],
                                     (P["ENC_Z0"] + P["ENC_Z1"]) / 2,
                                     P["ENC_W"], P["ENC_H"],
                                     P["ENC_Z1"] - P["ENC_Z0"])
    return comp


# ------------------------------------------------------------- checks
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
        ("back dial slot open", back, (59.3, P["DIAL_CY"], 13.4), False),
        ("back right wall solid below dial", back, (59.3, P["DIAL_CY"], 8.0), True),
        ("back right wall solid above dial", back, (59.3, P["DIAL_CY"], 15.6), True),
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
        ("front deck rim above slot solid", front, (59.3, P["DIAL_CY"], 18.75), True),
        ("front usb-c open", front, (0.7, 6.0, 19.0), False),
        ("front pwr slot open", front, (0.7, 14.0, 19.0), False),
    ]


def clearances():
    """Plan-view clearances (mm) for the review report."""
    from shapely.geometry import box, Point
    bat = box(P["BAT_CX"] - P["BAT_W"] / 2, P["BAT_CY"] - P["BAT_H"] / 2,
              P["BAT_CX"] + P["BAT_W"] / 2, P["BAT_CY"] + P["BAT_H"] / 2)
    post_l = Point(P["POST_XY"][0]) 
    post_r = Point(P["POST_XY"][1])
    dial = Point(P["DIAL_CX"], P["DIAL_CY"])
    enc = enc_outer()
    cav = b3.cavity()
    minx, miny, maxx, maxy = cav.bounds
    return {
        "battery_rect": [round(v, 3) for v in bat.bounds],
        "dial_rim_to_battery": round(
            dial.distance(bat) - P["DIAL_R"], 3),
        "enc_body_centered_to_battery": round(
            (P["BAT_CX"] + P["BAT_W"] / 2) - (P["DIAL_CX"] - P["ENC_W"] / 2), 3),
        "enc_body_worstcase_to_battery": round(
            (P["BAT_CX"] + P["BAT_W"] / 2) - 47.4, 3),
        "post_topleft_center": list(P["POST_XY"][0]),
        "post_topleft_r": 3.0,
        "post_topleft_to_battery": round(post_l.distance(bat) - 3.0, 3),
        "post_topright_center": list(P["POST_XY"][1]),
        "post_topright_to_battery": round(post_r.distance(bat) - 3.0, 3),
        "battery_to_inner_wall_left": round(bat.bounds[0] - minx, 3),
        "battery_to_inner_wall_bottom": round(bat.bounds[1] - miny, 3),
        "battery_to_inner_wall_top": round(maxy - bat.bounds[3], 3),
        "battery_top_to_pcb_bottom": round(P["Z_PCB_BOT"] - (16.1), 3),
        "usbc_note": "USB-C body sits on the PCB front layer (z >= 16.4); "
                     "battery top is z 16.1 -> 0.3 mm z gap, no plan-view clash",
        "pwr_switch_note": "power-switch opening z 15.5..19.5 is in the left "
                           "wall (x 0..1.5); battery starts at x 6.5",
        "slot_to_dial_y": round(P["WHSLOT_Y0"] - (P["DIAL_CY"] - P["DIAL_R"]), 3),
        "slot_to_dial_z_lo": round(P["DIAL_Z0"] - P["WHSLOT_Z0"], 3),
        "slot_to_dial_z_hi": round(P["WHSLOT_Z1"] - P["DIAL_Z1"], 3),
        "post_l_ok": bool(post_l.distance(bat) - 3.0 > 0),
        "dial_ok": bool(dial.distance(bat) - P["DIAL_R"] > 0),
        "enc_worstcase_ok": bool((P["BAT_CX"] + P["BAT_W"] / 2) < 47.4),
    }


def main():
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(PROBE, exist_ok=True)
    rep = {"version": "v3.1-review",
           "note": "dial axis = z (flat under PCB), hw 2-D confirmed; RGB "
                   "window dropped; right-wall slot only over dial thickness; "
                   "review only, NOT printable",
           "params": dict(
               W=P["W"], H=P["H"], D=P["D"], R=P["R"], WALL=P["WALL"],
               BAT_CX=P["BAT_CX"], BAT_CY=P["BAT_CY"], BAT_W=P["BAT_W"],
               BAT_H=P["BAT_H"], BAT_T=P["BAT_T"],
               BAT_X0=P["BAT_CX"] - P["BAT_W"] / 2,
               BAT_X1=P["BAT_CX"] + P["BAT_W"] / 2,
               BAT_Y0=P["BAT_CY"] - P["BAT_H"] / 2,
               BAT_Y1=P["BAT_CY"] + P["BAT_H"] / 2,
               DIAL_CX=P["DIAL_CX"], DIAL_CY=P["DIAL_CY"],
               DIAL_R=P["DIAL_R"], DIAL_Z0=P["DIAL_Z0"],
               DIAL_Z1=P["DIAL_Z1"],
               ENC_BODY_W=P["ENC_W"], ENC_BODY_H=P["ENC_H"],
               ENC_Z0=P["ENC_Z0"], ENC_Z1=P["ENC_Z1"],
               WHSLOT_Y0=P["WHSLOT_Y0"], WHSLOT_Y1=P["WHSLOT_Y1"],
               WHSLOT_Z0=P["WHSLOT_Z0"], WHSLOT_Z1=P["WHSLOT_Z1"],
               POGO_X=P["POGO_X"], POGO_Y=P["POGO_Y"],
               POGO_PITCH=P["POGO_PITCH"],
               POST_XY=list(P["POST_XY"]),
           )}
    rep["clearances"] = clearances()
    back = m.mesh_solid([b[0] for b in BACK_BANDS] + [18.0], back_region)
    front = m.mesh_solid([b[0] for b in FRONT_BANDS] + [22.0], front_region)

    for name, tris, fn in (("back_shell", back, "case_v3_1_back_shell.STL"),
                           ("front_shell", front, "case_v3_1_front_shell.STL")):
        path = os.path.join(OUT, fn)
        mu.write_stl(tris, path, header="car-edc v3.1 review")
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
        checks.append(dict(name=nm, point=pt, expect=want, got=bool(got), ok=ok))
        print("  %-40s %s %s" % (nm, "ok " if ok else "MISMATCH", pt))
    rep["checks"] = checks
    rep["checks_failed"] = bad

    lo_b, hi_b = mu.bbox(back)
    lo_f, hi_f = mu.bbox(front)
    lo = np.minimum(lo_b, lo_f)
    hi = np.maximum(hi_b, hi_f)
    rep["assembly_size"] = [round(float(v), 3) for v in (hi - lo)]
    print("assembly shells size = %.3f x %.3f x %.3f" % tuple(hi - lo))

    np.savez(os.path.join(PROBE, "v3_1_components.npz"),
             **{k: v for k, v in components().items()})
    with open(os.path.join(PROBE, "build_v3_1_report.json"), "w",
              encoding="utf-8") as f:
        json.dump(rep, f, ensure_ascii=False, indent=1)
    print("report ->", os.path.join(PROBE, "build_v3_1_report.json"))
    if bad:
        raise SystemExit("FAILED %d point checks" % bad)


if __name__ == "__main__":
    main()
