"""build_v3_3.py - car-edc V3.3 ("left dial + vertical pedals") review geometry.

Layout decision (Lead m02017):
  * steering dial moved to the LEFT: disc centre case (9.0, 8.7), dia 14.5,
    disc x 1.75..16.25 / y 1.45..15.95, left wall clearance 0.25, screen frame
    clearance 0.55 (unchanged z: body z18..20, disc z20..22)
  * long-lever micro switches ROTATED 90 deg (body 5.8 x 12.8) and moved up in
    y; the printed lever arm points UP (+y, towards the screen) like an
    accelerator pedal.  Right-hand area order: brake inner (x 26), throttle
    outer (x 46).  Body centre y = 9.0 so the body stays on the PCB
    (y >= 2.5) and the lever tip stays 1.5+ mm below the screen frame edge.
  * tacts: ignition SW6 (36, 12.0), mode SW7 (53, 5.5)
  * shell geometry is IDENTICAL to v3.2-A (no shell openings depend on deck
    controls) - re-validated and re-exported under the v3.3 name.
"""
import os
import json
import numpy as np
from shapely.geometry import box, Point

import meshgen as m
import meshutil as mu
import build_v3 as b3
import build_v3_2 as b32

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "exports")
PROBE = os.path.join(HERE, "probe")
HERE = os.path.dirname(os.path.abspath(__file__))

P = b32.P
P.update(DIAL_CX=9.0, DIAL_CY=8.7)

# deck controls, v3.3 layout
SW_KEYS = [("brake", 26.0, 9.0), ("throttle", 46.0, 9.0)]
TACT_KEYS = [("ignition", 36.0, 12.0), ("mode", 53.0, 5.5)]
SW_X, SW_Y = 5.8, 12.8              # body extents after 90 deg rotation
SW_T = 7.3
LEVER_W = 4.0                        # printed lever arm width (x)
LEVER_Y0 = 9.0                       # arm starts at the body centre
LEVER_Y1 = 14.9                      # tip: 1.6 mm below the screen frame (16.5)
LEVER_T = 6.0                        # printed lever height above the switch
SWEEP_PAD = 0.5                      # press swing envelope padding
TACT = 5.1
TACT_H = 4.5                         # TS-1187A-B-I-B H4.5

SCREEN_FRAME_BOTTOM = 16.5           # front bezel lower edge (deck opening top)
PCB_Y0, PCB_Y1 = 2.5, 37.5


def lever_sweep(cx):
    return box(cx - LEVER_W / 2 - SWEEP_PAD, LEVER_Y0 - SWEEP_PAD,
               cx + LEVER_W / 2 + SWEEP_PAD, LEVER_Y1 + SWEEP_PAD)


def sw_body(cx, cy):
    return box(cx - SW_X / 2, cy - SW_Y / 2, cx + SW_X / 2, cy + SW_Y / 2)


def tact_body(cx, cy):
    return box(cx - TACT / 2, cy - TACT / 2, cx + TACT / 2, cy + TACT / 2)


def components():
    comp = b3.components()
    for k in ("wheel", "enc_body", "msw0", "msw1", "lever0", "lever1",
              "tact0", "tact1"):
        comp.pop(k, None)
    comp["dial"] = b3.cyl_z(P["DIAL_CX"], P["DIAL_CY"], P["DIAL_R"],
                            P["DIAL_Z0"], P["DIAL_Z1"])
    comp["enc_body"] = b3.box_center(P["DIAL_CX"], P["DIAL_CY"],
                                     (P["ENC_Z0"] + P["ENC_Z1"]) / 2,
                                     P["ENC_W"], P["ENC_H"],
                                     P["ENC_Z1"] - P["ENC_Z0"])
    for nm, x, y in SW_KEYS:
        comp["sw_" + nm] = b3.box_center(x, y, 18.0 + SW_T / 2, SW_X, SW_Y, SW_T)
        comp["lever_" + nm] = b3.box_center(
            x, (LEVER_Y0 + LEVER_Y1) / 2, 18.0 + SW_T + LEVER_T / 2,
            LEVER_W, LEVER_Y1 - LEVER_Y0, LEVER_T)
    for nm, x, y in TACT_KEYS:
        comp["tact_" + nm] = b3.box_center(x, y, 18.0 + TACT_H / 2,
                                          TACT, TACT, TACT_H)
    return comp


def clearances():
    cx, cy, r = P["DIAL_CX"], P["DIAL_CY"], P["DIAL_R"]
    disc = box(cx - r, cy - r, cx + r, cy + r)
    keep = Point(cx, cy).buffer(r + 0.3, quad_segs=32)
    body_dial = box(cx - P["ENC_W"] / 2, cy - P["ENC_H"] / 2,
                    cx + P["ENC_W"] / 2, cy + P["ENC_H"] / 2)
    out = {
        "dial_center": [cx, cy],
        "dial_disc_bbox": [round(v, 3) for v in disc.bounds],
        "dial_disc_z": [P["DIAL_Z0"], P["DIAL_Z1"]],
        "dial_keepout_radius": round(r + 0.3, 3),
        "enc_body_bbox": [round(v, 3) for v in body_dial.bounds],
        "enc_body_z": [P["ENC_Z0"], P["ENC_Z1"]],
        "disc_to_left_wall_inner": round(disc.bounds[0] - 1.5, 3),
        "disc_to_screen_frame_bottom": round(SCREEN_FRAME_BOTTOM - disc.bounds[3], 3),
        "disc_overhang_bottom_rim": round(2.5 - disc.bounds[1], 3),
        "disc_z_to_rim_top": round(P["DIAL_Z0"] - 19.5, 3),
    }
    for nm, x, y in SW_KEYS:
        body = sw_body(x, y)
        sw = lever_sweep(x)
        out["%s_center" % nm] = [x, y]
        out["%s_body_bbox" % nm] = [round(v, 3) for v in body.bounds]
        out["%s_lever_arm_bbox" % nm] = [round(v, 3) for v in sw.bounds]
        out["%s_body_on_pcb" % nm] = bool(PCB_Y0 - 1e-9 <= body.bounds[1] and
                                          body.bounds[3] <= PCB_Y1)
        out["%s_lever_tip_to_screen_frame_bottom" % nm] = round(
            SCREEN_FRAME_BOTTOM - LEVER_Y1, 3)
        out["%s_body_to_deck_bottom" % nm] = round(body.bounds[1] - 2.5, 3)
        out["%s_body_to_dial_keepout" % nm] = round(keep.distance(body), 3)
        out["%s_lever_sweep_to_dial_keepout" % nm] = round(keep.distance(sw), 3)
    brake = sw_body(26.0, 9.0)
    brake_sw = lever_sweep(26.0)
    throttle = sw_body(46.0, 9.0)
    for nm, x, y in TACT_KEYS:
        tb = tact_body(x, y)
        out["%s_center" % nm] = [x, y]
        out["%s_bbox" % nm] = [round(v, 3) for v in tb.bounds]
        out["%s_to_brake_body" % nm] = round(tb.distance(brake), 3)
        out["%s_to_throttle_body" % nm] = round(tb.distance(throttle), 3)
        out["%s_to_brake_lever_sweep" % nm] = round(tb.distance(brake_sw), 3)
        out["%s_to_case_right_inner" % nm] = round(58.5 - tb.bounds[2], 3)
        out["%s_to_case_bottom_inner" % nm] = round(tb.bounds[1] - 1.5, 3)
    out["brake_to_throttle_body_gap"] = round(throttle.bounds[0] - brake.bounds[2], 3)
    out["pedal_order"] = "brake inner (x26, left) / throttle outer (x46, right)"
    out["lever_arm"] = dict(width=LEVER_W, y0=LEVER_Y0, y1=LEVER_Y1,
                            direction="+y (towards the screen), like a pedal",
                            sweep_pad=SWEEP_PAD)
    out["tact_height"] = dict(part="TS-1187A-B-I-B 5.1x5.1 P3.70 H4.5",
                              height=TACT_H, cap_top_z=18.0 + TACT_H,
                              dial_top_z=P["DIAL_Z1"],
                              delta_proud=round((18.0 + TACT_H) - P["DIAL_Z1"], 3))
    return out


def point_checks(back, front):
    checks = b32.point_checks(back, front)
    checks += [
        ("front deck open at v3.3 brake lever sweep", front, (26.0, 13.0, 18.5), False),
        ("front deck open at v3.3 throttle lever sweep", front, (46.0, 13.0, 18.5), False),
        ("front deck open at v3.3 mode tact (53,5.5)", front, (53.0, 5.5, 18.5), False),
        ("front deck open at v3.3 ignition (36,12)", front, (36.0, 12.0, 18.5), False),
        ("front bezel right of screen frame solid", front, (56.0, 27.25, 21.0), True),
    ]
    return checks


def main():
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(PROBE, exist_ok=True)
    rep = {
        "version": "v3.3-left-dial-vertical-pedals",
        "note": "dial mirrored to the LEFT, pedals rotated 90 deg with the printed "
                "lever arm pointing +y (up, towards the screen); shell geometry "
                "identical to v3.2-A - review package, NOT printable",
        "shell_same_as": "v3.2-A-final-H4.5",
        "params": dict(
            W=P["W"], H=P["H"], D=P["D"], R=P["R"], WALL=P["WALL"],
            BAT_CX=P["BAT_CX"], BAT_CY=P["BAT_CY"],
            DIAL_CX=P["DIAL_CX"], DIAL_CY=P["DIAL_CY"], DIAL_R=P["DIAL_R"],
            DIAL_Z0=P["DIAL_Z0"], DIAL_Z1=P["DIAL_Z1"],
            ENC_W=P["ENC_W"], ENC_H=P["ENC_H"], ENC_Z0=P["ENC_Z0"],
            ENC_Z1=P["ENC_Z1"],
            keys=dict(SW10_brake=[26.0, 9.0], SW9_throttle=[46.0, 9.0],
                      SW6_ignition=[36.0, 12.0], SW7_mode=[53.0, 5.5]),
            sw_body_xy=[SW_X, SW_Y], sw_body_z=[18.0, 18.0 + SW_T],
            lever_arm_xy=[LEVER_W, LEVER_Y1 - LEVER_Y0],
            lever_y=[LEVER_Y0, LEVER_Y1], lever_z=[18.0 + SW_T, 18.0 + SW_T + LEVER_T],
            tact_xy=[TACT, TACT], tact_h=TACT_H,
            POST_XY=list(P["POST_XY"]),
        ),
    }

    back = m.mesh_solid([b[0] for b in b32.BACK_BANDS] + [18.0], b32.back_region)
    front = m.mesh_solid([b[0] for b in b32.FRONT_BANDS] + [22.0], b32.front_region)

    for name, tris, fn in (("back_shell", back, "case_v3_3_back_shell.STL"),
                           ("front_shell", front, "case_v3_3_front_shell.STL")):
        path = os.path.join(OUT, fn)
        mu.write_stl(tris, path, header="car-edc v3.3 review (left dial)")
        lo, hi = mu.bbox(tris)
        st = mu.watertight_stats(tris)
        vol = mu.volume(tris)
        rep[name] = dict(path=path, n_tri=int(len(tris)),
                         size=[round(float(v), 3) for v in (hi - lo)],
                         volume_cm3=round(vol / 1000.0, 3), watertight=st)
        print("%-11s tris=%6d size=%.3f x %.3f x %.3f vol=%7.2f cm3 open=%d nonman=%d"
              % (name, len(tris), hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2],
                 vol / 1000.0, st["open_edges"], st["nonmanifold_edges"]))

    bad = 0
    checks = []
    for nm, tris, pt, want in point_checks(back, front):
        got = mu.inside_point(tris, pt)
        ok = (got == want)
        bad += 0 if ok else 1
        checks.append(dict(name=nm, point=list(pt), expect=want, got=bool(got), ok=ok))
        print("  %-52s %s %s" % (nm, "ok " if ok else "MISMATCH",
                                 tuple(round(v, 2) for v in pt)))
    rep["checks"] = checks
    rep["checks_failed"] = bad

    cl = clearances()
    rep["clearances"] = cl
    print("clearances:", json.dumps(cl, ensure_ascii=False, indent=1))

    lo_b, hi_b = mu.bbox(back)
    lo_f, hi_f = mu.bbox(front)
    lo = np.minimum(lo_b, lo_f)
    hi = np.maximum(hi_b, hi_f)
    rep["assembly_size"] = [round(float(v), 3) for v in (hi - lo)]
    print("assembly = %.3f x %.3f x %.3f" % tuple(hi - lo))

    np.savez(os.path.join(PROBE, "v3_3_components.npz"), **components())
    with open(os.path.join(PROBE, "build_v3_3_report.json"), "w",
              encoding="utf-8") as f:
        json.dump(rep, f, ensure_ascii=False, indent=1)
    print("report ->", os.path.join(PROBE, "build_v3_3_report.json"))
    if bad:
        raise SystemExit("FAILED %d point checks" % bad)


if __name__ == "__main__":
    main()
