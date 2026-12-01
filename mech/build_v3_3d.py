"""build_v3_3d.py - car-edc V3.3d review geometry (dial shifted right off the
left-wall connectors; pedals / tacts re-spaced).

Change vs v3.3 (Lead m02195 collision review):
  * the SIQ-02FVS3 body bbox (11.1 x 10, z18..20) previously overlapped the
    inward envelopes of the two left-wall parts:
      - J1 USB-C16P : case (2.5, 6.5), opening 9.0 x 3.5, body reaches x<=8.5,
        z 18..21.5
      - SW1 power slide switch : case (2.5, 14.0), 13 x 6, body reaches
        x<=10.5, z 18..23
    -> the encoder body x_min must be >= 11.0 (0.5 mm clear of SW1's x=10.5).
       The **disc** is wider than the body (r7.25 vs 5.55), so the binding
       constraint is the disc: disc x_min >= 11.0 -> dial centre
       x >= 11.0 + 7.25 = 18.25.  (Lead's first suggestion 16.5 gives
       disc x_min 9.25, which would still hit SW1's body up to z23.)
       We use 18.25.
  * pedals moved right to keep clearance: brake x=30, throttle x=50, pitch 20
  * tacts both live in the middle corridor: ignition (36.5, 12.5),
    mode (41.5, 5.5)
  * shell geometry untouched (same as v3.2-A); only deck control positions
    and the report change.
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

P = b32.P
P.update(DIAL_CX=18.25, DIAL_CY=8.7)

# deck controls, v3.3b layout
SW_KEYS = [("brake", 30.0, 9.0), ("throttle", 50.0, 9.0)]
TACT_KEYS = [("ignition", 36.5, 12.5), ("mode", 41.5, 5.5)]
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
CASE_X0, CASE_X1 = 1.5, 58.5         # inner side walls

# --- hardware envelopes of the parts that share the deck / left wall ----------
# source: hw-eda v0.3d message + Lead m02195 (body inward reach), mm, case frame
HW_ENV = {
    "J1_USB_C16P": dict(bbox=(1.5, 2.75, 8.5, 10.65), z=(18.0, 21.5),
                        source="hw-eda v0.3g: case(2.5,6.5) opening 9x3.5, "
                               "receptacle body inward to x=8.5 and up to "
                               "y=10.65, z18..21.5"),
    # Lead m02479/m02468: SW1 = C319013 SS-12D10L3 (SPDT 3 A, body
    # 12.7 x 6.7 x 6.4, lever 3 mm, THT 3 pins).  Body inward reach x<=9.2;
    # body spans y11.15..23.85 (12.7 along y, travel along y ~2 mm).
    # z is TENTATIVE: a 6.4 mm tall body on the PCB top plane (z18) would
    # reach z24.4 > 22, so hw is checking back-mounting / a lower part.
    "SW1_power_slide_C319013": dict(
        bbox=(2.5, 11.15, 9.2, 23.85), z=(18.0, 22.0),
        source="Lead m02479: C319013 SS-12D10L3 body 12.7(y) x 6.7(x) x 6.4(z), "
               "inward x<=9.2, body y11.15..23.85; z18..22 is a TENTATIVE "
               "envelope (z placement pending hw answer, see risk note)"),
    "SW1_body_z_pending": dict(
        bbox=(2.5, 11.15, 9.2, 23.85), z=(0.0, 0.0),
        source="marker entry: SW1 z placement NOT confirmed (6.4 mm body on "
               "PCB top z18 -> z24.4 > 22 total thickness)"),
}


def lever_sweep(cx):
    return box(cx - LEVER_W / 2 - SWEEP_PAD, LEVER_Y0 - SWEEP_PAD,
               cx + LEVER_W / 2 + SWEEP_PAD, LEVER_Y1 + SWEEP_PAD)


def sw_body(cx, cy):
    return box(cx - SW_X / 2, cy - SW_Y / 2, cx + SW_X / 2, cy + SW_Y / 2)


def tact_body(cx, cy):
    return box(cx - TACT / 2, cy - TACT / 2, cx + TACT / 2, cy + TACT / 2)


def deck_envelopes():
    """All deck control envelopes (case frame, mm) with z ranges."""
    cx, cy, r = P["DIAL_CX"], P["DIAL_CY"], P["DIAL_R"]
    # hw-eda v0.3g: rot90 body = 10 (x) x 11.1 (y); pads on a r7.72 ring
    # (A/S/C/B at case y 4.70 / 7.23 / 10.17 / 12.70, x 25.97), i.e. outside
    # the body bbox - they are on the board and outside the r7.55 keep-out.
    env = {
        "SW8_dial_disc": dict(bbox=(cx - r, cy - r, cx + r, cy + r),
                              z=(P["DIAL_Z0"], P["DIAL_Z1"]),
                              source="disc Ø14.5, z20..22"),
        "SW8_encoder_body": dict(
            bbox=(23.25 - 10.0, 3.15, 23.25, 14.25),
            z=(P["ENC_Z0"], P["ENC_Z1"]),
            source="SIQ-02FVS3 rot90 body 10x11.1, case x13.25..23.25 / "
                   "y3.15..14.25, z18..20 (hw-eda v0.3g)"),
    }
    pad_y = (4.70, 7.23, 10.17, 12.70)
    for i, py in enumerate(pad_y):
        env["SW8_pad_%s" % "ABCS"[i]] = dict(
            bbox=(25.37, py - 0.65, 26.57, py + 0.65), z=(18.0, 18.4),
            source="SIQ-02FVS3 switch pad A/S/C/B, RECT 1.2(x) x 1.3(y) "
                   "centred at case x25.97, y4.70/7.23/10.17/12.70, z18 "
                   "(hw-eda m02652); outer edge x26.57")
    for nm, x, y in SW_KEYS:
        env["SW_%s_body" % nm] = dict(
            bbox=sw_body(x, y).bounds, z=(18.0, 18.0 + SW_T),
            source="12.8x5.8x7.3 micro switch, rotated 90deg")
        env["SW_%s_lever_sweep" % nm] = dict(
            bbox=lever_sweep(x).bounds,
            z=(18.0 + SW_T, 18.0 + SW_T + LEVER_T),
            source="printed lever arm 4x10 + 0.5 sweep pad, pointing +y")
    for nm, x, y in TACT_KEYS:
        env["SW_%s_tact" % nm] = dict(
            bbox=tact_body(x, y).bounds, z=(18.0, 18.0 + TACT_H),
            source="TS-1187A-B-I-B 5.1x5.1 H4.5")
    for nm, d in HW_ENV.items():
        env[nm] = dict(bbox=d["bbox"], z=d["z"], source=d["source"])
    return env


def collision_check():
    """Pairwise min XY gap between every pair of envelopes whose z ranges
    overlap; also report z overlap so the caller can see why a pair matters."""
    env = deck_envelopes()
    names = list(env)
    pairs = []
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            za, zb = env[a]["z"], env[b]["z"]
            z_ov = min(za[1], zb[1]) - max(za[0], zb[0])
            if z_ov <= 0:
                continue
            ga = box(*env[a]["bbox"])
            gb = box(*env[b]["bbox"])
            gap = round(ga.distance(gb), 3)
            pairs.append(dict(a=a, b=b, xy_gap=gap,
                              z_overlap=round(z_ov, 3),
                              ok=bool(gap > 0.0),
                              target_ok=bool(gap >= 0.5),
                              hw_internal=bool(a in HW_ENV and b in HW_ENV)))
    worst = sorted(pairs, key=lambda p: p["xy_gap"])[:8]
    mech = [p for p in pairs if not p["hw_internal"]]
    return dict(
        note="pairwise minimum XY gap between envelopes with overlapping z; "
             "target >= 0.5 mm between independent parts (0 allowed where a "
             "part is designed to be pressed).  Pairs where BOTH sides are "
             "hw-eda parts on the left wall (J1/SW1) are reported as "
             "hw_internal and are not mech violations.",
        envelopes={k: dict(bbox=[round(v, 3) for v in d["bbox"]],
                           z=list(d["z"]), source=d["source"])
                   for k, d in env.items()},
        pairs=pairs,
        tightest=worst,
        violations=[p for p in mech if not p["ok"]],
        below_target=[p for p in mech if p["ok"] and not p["target_ok"]],
        hw_internal_pairs=[p for p in pairs if p["hw_internal"]],
        mech_pairs_n=len(mech),
    )


def components():
    comp = b3.components()
    for k in ("wheel", "enc_body", "msw0", "msw1", "lever0", "lever1",
              "tact0", "tact1"):
        comp.pop(k, None)
    comp["dial"] = b3.cyl_z(P["DIAL_CX"], P["DIAL_CY"], P["DIAL_R"],
                            P["DIAL_Z0"], P["DIAL_Z1"])
    comp["enc_body"] = b3.box_center(18.25, 8.7,
                                     (P["ENC_Z0"] + P["ENC_Z1"]) / 2,
                                     10.0, 11.1, P["ENC_Z1"] - P["ENC_Z0"])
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
    body_dial = box(18.25 - 10.0 / 2, 8.7 - 11.1 / 2,
                    18.25 + 10.0 / 2, 8.7 + 11.1 / 2)   # rot90 body, hw v0.3g
    pad_y = (4.70, 7.23, 10.17, 12.70)
    pad_r = ((25.97 - cx) ** 2 + (pad_y[0] - cy) ** 2) ** 0.5
    out = {
        "dial_center": [cx, cy],
        "dial_disc_bbox": [round(v, 3) for v in disc.bounds],
        "dial_disc_z": [P["DIAL_Z0"], P["DIAL_Z1"]],
        "dial_keepout_radius": round(r + 0.3, 3),
        "enc_body_bbox": [round(v, 3) for v in body_dial.bounds],
        "enc_body_z": [P["ENC_Z0"], P["ENC_Z1"]],
        "enc_pad_ring_radius": 7.8,          # Lead m02511 envelope radius
        "enc_pad_ring_radius_actual": 7.72,  # hw-eda v0.3g pad ring
        "enc_pad_xy_case": [[25.97, py] for py in pad_y],
        "enc_pad_ring_minus_keepout": round(7.72 - (r + 0.3), 3),
        "enc_pad_size": [1.2, 1.3],
        "enc_pad_outer_x": 26.57,
        "enc_pads_to_brake_body": round(27.1 - 26.57, 3),
        "disc_to_left_wall_inner": round(disc.bounds[0] - 1.5, 3),
        "disc_to_screen_frame_bottom": round(SCREEN_FRAME_BOTTOM - disc.bounds[3], 3),
        "disc_overhang_bottom_rim": round(2.5 - disc.bounds[1], 3),
        "disc_to_SW1_envelope": round(disc.bounds[0] - 9.2, 3),
        "disc_z_to_rim_top": round(P["DIAL_Z0"] - 19.5, 3),
        "enc_body_to_left_wall_inner": round(body_dial.bounds[0] - 1.5, 3),
        "enc_body_to_J1_envelope": round(body_dial.bounds[0] - 8.5, 3),
        "enc_body_to_SW1_envelope": round(body_dial.bounds[0] - 9.2, 3),
        "sw1_z_pending": True,
        "sw1_z_note": "C319013 body 12.7x6.7x6.4; 6.4 tall on the PCB top plane "
                      "z18 would reach z24.4 > 22 total thickness - hw is "
                      "confirming the mounting, so the z envelope (18..22) is "
                      "tentative",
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
    brake = sw_body(SW_KEYS[0][1], SW_KEYS[0][2])
    brake_sw = lever_sweep(SW_KEYS[0][1])
    throttle = sw_body(SW_KEYS[1][1], SW_KEYS[1][2])
    for nm, x, y in TACT_KEYS:
        tb = tact_body(x, y)
        out["%s_center" % nm] = [x, y]
        out["%s_bbox" % nm] = [round(v, 3) for v in tb.bounds]
        out["%s_to_brake_body" % nm] = round(tb.distance(brake), 3)
        out["%s_to_throttle_body" % nm] = round(tb.distance(throttle), 3)
        out["%s_to_brake_lever_sweep" % nm] = round(tb.distance(brake_sw), 3)
        out["%s_to_case_right_inner" % nm] = round(58.5 - tb.bounds[2], 3)
        out["%s_to_case_bottom_inner" % nm] = round(tb.bounds[1] - 1.5, 3)
    out["brake_to_throttle_body_gap"] = round(
        throttle.bounds[0] - brake.bounds[2], 3)
    out["disc_to_brake_body"] = round(brake.bounds[0] - disc.bounds[2], 3)
    out["tact_pair_gap"] = round(
        tact_body(*TACT_KEYS[0][1:]).distance(tact_body(*TACT_KEYS[1][1:])), 3)
    out["pedal_order"] = ("brake inner (x30) / throttle outer (x50); "
                          "two centres 20 mm apart")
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
        ("front deck open at v3.3b brake lever sweep", front, (30.0, 13.0, 18.5), False),
        ("front deck open at v3.3b throttle lever sweep", front, (50.0, 13.0, 18.5), False),
        ("front deck open at v3.3b mode tact (41.5,5.5)", front, (41.5, 5.5, 18.5), False),
        ("front deck open at v3.3b ignition (36.5,12.5)", front, (36.5, 12.5, 18.5), False),
        ("front deck open under dial (18.25,8.7)", front, (18.25, 8.7, 18.5), False),
        ("front deck open at pad A (25.97,4.70)", front, (25.97, 4.70, 18.2), False),
        ("front deck open at pad B (25.97,12.70)", front, (25.97, 12.70, 18.2), False),
        ("front bezel right of screen frame solid", front, (56.0, 27.25, 21.0), True),
    ]
    return checks


def main():
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(PROBE, exist_ok=True)
    col = collision_check()
    rep = {
        "version": "v3.3d-sw1-2a-K3-1203S-E1",
        "note": "v3.3b deck layout with corrected hw envelopes: encoder "
                "body is rot90 (10x11.1) and the A/S/C/B pads sit on a r7.72 "
                "ring OUTSIDE the body bbox (on board, outside the r7.55 "
                "keep-out); SW1 is the real 8.8x3.8 SS12D00G3 (1 A "
                "replacement pending).  Shell geometry unchanged, review only",
        "shell_same_as": "v3.2-A-final-H4.5",
        "power_switch_opening_variants": {
            "A_low_profile_front_mount": {
                "assumption": "hw picks a 1 A slide switch with body height "
                              "<= 4.0 mm so it fits in front of the PCB",
                "opening": {"y": [11.0, 24.0], "z": [15.0, 21.5],
                            "y_size": 13.0, "z_size": 6.5},
                "status": "recorded only - not cut",
            },
            "B_back_mount_SS-12D10L3": {
                "assumption": "SS-12D10L3 mounted from the back side, body "
                              "z10.0..16.4, lever centre z13.2 (all numerics "
                              "pending hw)",
                "opening": {"y": [11.0, 24.0], "z": [10.5, 13.5],
                            "y_size": 13.0, "z_size": 3.0},
                "status": "recorded only - not cut",
            },
            "checks": {
                "J1_usb_c_opening": {"y": [4.75, 8.25], "z": [16.0, 19.5]},
                "A_to_J1_gap_y": round(11.0 - 8.25, 3),
                "A_to_J1_gap_z": round(21.5 - 16.0, 3),
                "B_to_J1_gap_y": round(11.0 - 8.25, 3),
                "B_to_J1_gap_z": round(16.0 - 13.5, 3),
                "grip_zone_y": [0.0, 10.0],
                "A_outside_grip_zone": True,
                "B_outside_grip_zone": True,
                "B_body_x_span": [2.5, 9.2],
                "battery_x_span": [8.0, 48.0],
                "B_body_battery_overlap_x": 1.2,
                "B_body_battery_overlap_z": 6.1,
                "B_verdict": "battery interference 1.2 mm in x (switch body "
                             "x8.0..9.2 vs battery x_min 8.0) --> needs the "
                             "battery shifted right by >= 1.4 mm, or a switch "
                             "body that stays at x <= 8.0 (not possible when "
                             "the body is pressed against the inner wall) - "
                             "pending hw",
            },
            "note": "SUPERSEDED by power_switch_2a (Lead m02663) - kept for traceability; do not cut",
        },
        "power_switch_2a": {
            "decision": "Lead m02663 - option 2a: low-profile SMD switch "
                        "K3-1203S-E1 (H0.7) + P-MOS AO3401A carries the 1 A "
                        "load; the switch only drives the gate",
            "part": "K3-1203S-E1 (C92661), body 7.89 x 5.04 x 0.7",
            "pmos": "AO3401A (C15127, SOT-23) + 100k",
            "opening": {"status": "PENDING", "y_size": 6.0, "z_size": 3.5,
                        "center_y": 14.0, "center_z_tentative": 18.35,
                        "note": "final y/z/wall-side numbers wait for hw lever "
                                "z / direction / travel"},
            "envelope": {"body_z": [18.0, 18.7],
                         "note": "body sits on the PCB front face z18; inward x "
                                 "extent to be finalised by hw placement"},
            "status": "recorded only - shell STL not re-cut",
        },
        "slider_cap": {
            "purpose": "printed cap clipped over the 2.5 x 1.0 lever so a "
                       "fingernail can push it through the wall opening",
            "size": [4.0, 3.0, 2.5],
            "protrude_outside_wall": 1.0,
            "lever_travel": "~2 mm along y",
            "corners": "rounded",
            "status": "to be modelled as a separate STL once hw confirms the "
                      "lever geometry",
        },
        "deck_front_check": {
            "question": "Q2 / R20 are planned on the PCB front side near "
                        "SYS/VSYS - need their case coordinates to confirm they "
                        "do not sit under the front shell / screen module",
            "rule": "front-side parts must stay inside the open deck "
                    "(case y 2.5..16.5) or outside the screen-module footprint "
                    "(case x10..50 / y16.25..38.25)",
            "status": "pending hw coordinates",
        },
        "power_switch_opening": {
            "spec": "13.0 (along y) x 6.5 (along z) at case y11.0..24.0, "
                    "z15.0..21.5 (Lead m02511)",
            "status": "RECORDED ONLY (variant A) - shell STL not re-cut yet, because the "
                      "switch z placement is pending hw confirmation",
            "old_spec": "13 x 6 at case y11..17 (model had a 4x4 cut at "
                        "y12..16 / z15.5..19.5)",
        },
        "envelope_update": {
            "encoder_body": "rot90 bbox case x13.25..23.25 / y3.15..14.25",
            "encoder_pads": "ring r7.8 (hw pad ring 7.72), case x25.97, "
                             "y4.70/7.23/10.17/12.70",
            "pads_to_keepout": 0.17,
            "pads_shape": "rect 1.2(x) x 1.3(y), outer edge case x26.57 "
                          "(hw-eda m02652)",
            "keepout_recommendation": "keep r7.55 as the component keep-out but "
                                      "allow the pad ring (case x<=26.6) inside "
                                      "it; do not treat the pads as components",
            "brake_body_clearance_actual": 0.53,
            "note": "pads may be outside the body bbox but must stay on the "
                    "board, outside keep-out r7.55 and clear of parts",
            "sw1": "C319013 SS-12D10L3 12.7x6.7x6.4, inward x<=9.2, "
                   "body y11.15..23.85; z18..22 TENTATIVE - z placement "
                   "pending hw confirmation",
        },
        "deviation_from_lead": {
            "dial_center_x": dict(
                lead=16.5, used=18.25,
                why="the disc (r7.25) is wider than the encoder body (half "
                    "width 5.55): at x=16.5 the disc reaches x=9.25 and still "
                    "hits the SW1 power-slide body (inward to x=10.5, up to "
                    "z23, disc bottom z20).  Disc x_min must be >= 11.0 -> "
                    "centre >= 18.25, which also keeps 0.55 to the screen "
                    "frame and leaves 1.60 to the brake body."),
        },
        "params": dict(
            W=P["W"], H=P["H"], D=P["D"], R=P["R"], WALL=P["WALL"],
            BAT_CX=P["BAT_CX"], BAT_CY=P["BAT_CY"],
            DIAL_CX=P["DIAL_CX"], DIAL_CY=P["DIAL_CY"], DIAL_R=P["DIAL_R"],
            DIAL_Z0=P["DIAL_Z0"], DIAL_Z1=P["DIAL_Z1"],
            ENC_W=P["ENC_W"], ENC_H=P["ENC_H"], ENC_Z0=P["ENC_Z0"],
            ENC_Z1=P["ENC_Z1"],
            keys={nm: [x, y] for nm, x, y in SW_KEYS + TACT_KEYS},
            sw_body_xy=[SW_X, SW_Y], sw_body_z=[18.0, 18.0 + SW_T],
            lever_arm_xy=[LEVER_W, LEVER_Y1 - LEVER_Y0],
            lever_y=[LEVER_Y0, LEVER_Y1], lever_z=[18.0 + SW_T, 18.0 + SW_T + LEVER_T],
            tact_xy=[TACT, TACT], tact_h=TACT_H,
            POST_XY=list(P["POST_XY"]),
        ),
    }

    back = m.mesh_solid([b[0] for b in b32.BACK_BANDS] + [18.0], b32.back_region)
    front = m.mesh_solid([b[0] for b in b32.FRONT_BANDS] + [22.0], b32.front_region)

    for name, tris, fn in (("back_shell", back, "case_v3_3d_back_shell.STL"),
                           ("front_shell", front, "case_v3_3d_front_shell.STL")):
        path = os.path.join(OUT, fn)
        mu.write_stl(tris, path, header="car-edc v3.3d review (left dial)")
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
    rep["collision_check"] = col
    print("clearances:", json.dumps(cl, ensure_ascii=False, indent=1))
    print("collision tightest:", json.dumps(col["tightest"], ensure_ascii=False, indent=1))
    print("collision violations:", len(col["violations"]),
          "below_target:", len(col["below_target"]))

    lo_b, hi_b = mu.bbox(back)
    lo_f, hi_f = mu.bbox(front)
    lo = np.minimum(lo_b, lo_f)
    hi = np.maximum(hi_b, hi_f)
    rep["assembly_size"] = [round(float(v), 3) for v in (hi - lo)]
    print("assembly = %.3f x %.3f x %.3f" % tuple(hi - lo))

    np.savez(os.path.join(PROBE, "v3_3d_components.npz"), **components())
    with open(os.path.join(PROBE, "build_v3_3d_report.json"), "w",
              encoding="utf-8") as f:
        json.dump(rep, f, ensure_ascii=False, indent=1)
    print("report ->", os.path.join(PROBE, "build_v3_3d_report.json"))
    if bad:
        raise SystemExit("FAILED %d point checks" % bad)
    if col["violations"]:
        raise SystemExit("FAILED %d collision violations" % len(col["violations"]))


if __name__ == "__main__":
    main()
