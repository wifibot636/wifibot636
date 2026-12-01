"""_patch_v3_1_final.py - apply the v3.1 final-review parameter set to build_v3_1.py.

Changes (Lead m01499 + m01510, hw-eda encoder 2D):
  * dial per datasheet: dia14.5 x 2.0 thick at z 12.4..14.4, body 11.1x10x2.0 at
    z 14.4..16.4 (total envelope 4.0 under the PCB)
  * right-wall dial slot only over the dial thickness: z 12.1..14.7 (+0.3/side)
  * battery moved to centre (26.5, 18.0)  -> x6.5..46.5, y3..33
  * RGB light window removed (D3/D4/D5 now inside the open deck area)
  * report: curated v3.1 params (no WHL_*/ENC_BOX) + clearances block
"""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
path = os.path.join(HERE, "build_v3_1.py")
s = io.open(path, encoding="utf-8").read()


def sub(old, new):
    global s
    assert old in s, "NOT FOUND:\n" + old[:160]
    assert s.count(old) == 1, "AMBIGUOUS:\n" + old[:160]
    s = s.replace(old, new)


sub('''  * SIQ-02FVS3 dial lies FLAT under the PCB: dia 14.5 disc, 4 mm high,
    z 12.4 .. 16.4 (dial plane parallel to the PCB, axis = z)
  * dial rim protrudes 3 mm through a 4 mm-high slot in the RIGHT wall
    (slot: z 12.4..16.4, y 2.45..17.55 = dial width + 0.3 per side)''',
    '''  * SIQ-02FVS3 dial lies FLAT under the PCB (axis = z, hw 2-D confirmed):
    dia 14.5 disc 2.0 thick at z 12.4..14.4, body 11.1 x 10 x 2.0 at
    z 14.4..16.4 -> total envelope 4.0 under the PCB (z 12.4..16.4)
  * dial rim protrudes 3 mm through a slot that only spans the dial thickness
    (slot: z 12.1..14.7, y 2.45..17.55 = dial + 0.3 clearance per side)''')

sub('''  * + RGB light window in the bezel for D3/D4/D5 (3 x dia 1.8 + 0.6 recess)''',
    '''  * (RGB light window removed - D3/D4/D5 moved into the open deck area)''')

sub('''P.update(
    DIAL_CX=55.75, DIAL_CY=10.0, DIAL_R=7.25,
    DIAL_Z0=12.4, DIAL_Z1=16.4,
    WHSLOT_Y0=2.45, WHSLOT_Y1=17.55,
    POGO_X=5.2, POGO_Y=20.0, POGO_PITCH=2.54,
    RGB_X=4.0, RGB_YS=(19.0, 21.0, 23.0),
)''',
    '''P.update(
    BAT_CX=26.5, BAT_CY=18.0,
    DIAL_CX=55.75, DIAL_CY=10.0, DIAL_R=7.25,
    DIAL_Z0=12.4, DIAL_Z1=14.4,
    ENC_Z0=14.4, ENC_Z1=16.4, ENC_W=11.1, ENC_H=10.0,
    WHSLOT_Y0=2.45, WHSLOT_Y1=17.55,
    WHSLOT_Z0=12.1, WHSLOT_Z1=14.7,
    POGO_X=5.2, POGO_Y=20.0, POGO_PITCH=2.54,
)''')

sub('''def rgb_holes():
    return unary_union([m.circ(P["RGB_X"], y, 0.9) for y in P["RGB_YS"]])


def rgb_recess():
    ys = P["RGB_YS"]
    return m.rect(P["RGB_X"] - 1.5, ys[0] - 1.1,
                  P["RGB_X"] + 1.5, ys[-1] + 1.1)''',
    '''def enc_outer():
    """Worst-case encoder body footprint (11.1 may lie along x)."""
    return m.rect(P["DIAL_CX"] - P["ENC_W"], P["DIAL_CY"] - P["ENC_H"] / 2,
                  P["DIAL_CX"], P["DIAL_CY"] + P["ENC_H"] / 2)''')

sub('''BACK_BANDS = [
    (0.0, 0.5, "plate + speaker recess + pogo recess"),
    (0.5, 1.0, "plate + speaker recess + pogo holes"),
    (1.0, 1.5, "plate + grille holes + pogo holes"),
    (1.5, 5.6, "speaker chamber walls"),
    (5.6, 6.6, "chamber lid"),
    (6.6, 10.5, "walls + posts"),
    (10.5, 12.4, "walls + post rings"),
    (12.4, 15.5, "walls + post rings + dial slot"),
    (15.5, 16.0, "walls + post rings + dial slot + pwr slot"),
    (16.0, 16.4, "walls + post rings + dial slot + pwr + usb-c"),
    (16.4, 18.0, "pcb ledge + pwr + usb-c"),
]

FRONT_BANDS = [
    (18.0, 19.5, "deck rim + screen frame + ports"),
    (19.5, 20.5, "screen frame only"),
    (20.5, 21.4, "bezel plate + window + rgb holes"),
    (21.4, 22.0, "bezel plate + window + rgb holes + rgb recess"),
]''',
    '''BACK_BANDS = [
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
]''')

sub('''        if P["DIAL_Z0"] <= z < P["DIAL_Z1"]:
            reg = m.d(reg, wheel_slot())''',
    '''        if P["WHSLOT_Z0"] <= z < P["WHSLOT_Z1"]:
            reg = m.d(reg, wheel_slot())''')

sub('''    reg = m.d(m.d(base, b3.window()), b3.screw_holes())
    reg = m.d(reg, rgb_holes())
    if z >= 21.4:
        reg = m.d(reg, rgb_recess())
    return reg''',
    '''    return m.d(m.d(base, b3.window()), b3.screw_holes())''')

sub('''    comp["dial"] = b3.cyl_z(P["DIAL_CX"], P["DIAL_CY"], P["DIAL_R"],
                            P["DIAL_Z0"], P["DIAL_Z1"])
    comp["enc_body"] = b3.box_center(P["DIAL_CX"], P["DIAL_CY"],
                                     (P["DIAL_Z0"] + P["DIAL_Z1"]) / 2,
                                     11.1, 10.0, P["DIAL_Z1"] - P["DIAL_Z0"])''',
    '''    comp["dial"] = b3.cyl_z(P["DIAL_CX"], P["DIAL_CY"], P["DIAL_R"],
                            P["DIAL_Z0"], P["DIAL_Z1"])
    comp["enc_body"] = b3.box_center(P["DIAL_CX"] - P["ENC_W"] / 2,
                                     P["DIAL_CY"],
                                     (P["ENC_Z0"] + P["ENC_Z1"]) / 2,
                                     P["ENC_W"], P["ENC_H"],
                                     P["ENC_Z1"] - P["ENC_Z0"])''')

sub('''        ("back dial slot open", back, (59.3, P["DIAL_CY"], 14.0), False),
        ("back right wall solid below dial", back, (59.3, P["DIAL_CY"], 8.0), True),''',
    '''        ("back dial slot open", back, (59.3, P["DIAL_CY"], 13.4), False),
        ("back right wall solid below dial", back, (59.3, P["DIAL_CY"], 8.0), True),
        ("back right wall solid above dial", back, (59.3, P["DIAL_CY"], 15.6), True),''')

sub('''        ("front rgb hole open", front, (P["RGB_X"], P["RGB_YS"][1], 21.7), False),
        ("front rgb window rim solid", front, (P["RGB_X"], P["RGB_YS"][-1] + 3.5, 21.7), True),
''', '''        ("front bezel at old RGB spot solid", front, (4.0, 21.0, 21.7), True),
''')

sub('''    rep = {"version": "v3.1-draft", "note": "dial flat under PCB; pending hw "
           "footprint 3-D confirmation", "params": {k: v for k, v in P.items()
                                                    if k != "POST_XY"}}''',
    '''    rep = {"version": "v3.1-review",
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
           )}''')

sub('''    back = m.mesh_solid([b[0] for b in BACK_BANDS] + [18.0], back_region)''',
    '''    rep["clearances"] = clearances()
    back = m.mesh_solid([b[0] for b in BACK_BANDS] + [18.0], back_region)''')

sub('''def main():''',
    '''def clearances():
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


def main():''')

io.open(path, "w", encoding="utf-8", newline="\n").write(s)
print("patched", path)
