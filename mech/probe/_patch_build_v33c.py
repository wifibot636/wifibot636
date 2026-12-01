"""_patch_build_v33c.py - derive build_v3_3c.py from build_v3_3b.py.

v3.3c = v3.3b geometry (shell + deck positions unchanged) with the collision
envelopes corrected per hw-eda v0.3g:
  * encoder body is rot90 -> 10 (x) x 11.1 (y), bbox case x13.25..23.25 /
    y3.15..14.25 (z18..20); the A/S/C/B pads sit on a ring r7.72 around the
    dial centre at case x25.97, y 4.70 / 7.23 / 10.17 / 12.70 (z18), i.e.
    OUTSIDE the body bbox but still on the board and outside the r7.55
    keep-out.  So the encoder envelope = body rect + 4 pad squares, and an
    r7.80 circle is recorded as a superset reference only.
  * SW1 SS12D00G3 real body is 8.8 x 3.8 (not 13 x 6).  Two mounting variants:
      A (13 along y): inward reach 3.8 -> x<=6.3, body y9.6..18.4
      B (13 along x): inward reach 8.8 -> x<=11.3 -> hits the disc by 0.3 mm
    hw is replacing SW1 with a 1 A part, so the envelope stays "pending".
"""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(HERE, "build_v3_3b.py")
DST = os.path.join(HERE, "build_v3_3c.py")

s = io.open(SRC, encoding="utf-8").read()
subs = []


def sub(old, new):
    subs.append((old, new))


sub('''HW_ENV = {
    "J1_USB_C16P": dict(bbox=(1.5, 4.75, 8.5, 8.25), z=(18.0, 21.5),
                        source="hw-eda v0.3d: case(2.5,6.5) opening 9x3.5, "
                               "body inward to x=8.5, z18..21.5"),
    "SW1_power_slide": dict(bbox=(1.5, 11.0, 10.5, 17.0), z=(18.0, 23.0),
                            source="hw-eda: case(2.5,14.0) 13x6, body inward "
                                   "to x=10.5, z18..23; y range taken as the "
                                   "6 mm opening footprint y11..17 - the "
                                   "switch 13 mm axis orientation (inward "
                                   "depth vs along-wall) needs hw confirmation"),
}''',
    '''HW_ENV = {
    "J1_USB_C16P": dict(bbox=(1.5, 2.75, 8.5, 10.65), z=(18.0, 21.5),
                        source="hw-eda v0.3g: case(2.5,6.5) opening 9x3.5, "
                               "receptacle body inward to x=8.5 and up to "
                               "y=10.65, z18..21.5"),
    # SW1 real part is SS12D00G3_C50377147: body 8.8 x 3.8 (NOT 13 x 6);
    # hw is switching to a 1 A part -> envelope is provisional.
    "SW1_power_slide_A": dict(bbox=(1.5, 9.6, 6.3, 18.4), z=(18.0, 23.0),
                              source="hw-eda v0.3g variant A: 13 mm along y, "
                                     "body inward only 3.8 -> x<=6.3, body "
                                     "8.8 spans y9.6..18.4, z18..23 (1 A "
                                     "replacement pending)"),
}''')

# encoder envelopes: body rect + pad squares + superset circle
sub('''    env = {
        "SW8_dial_disc": dict(bbox=(cx - r, cy - r, cx + r, cy + r),
                              z=(P["DIAL_Z0"], P["DIAL_Z1"]),
                              source="disc Ø14.5, z20..22"),
        "SW8_encoder_body": dict(
            bbox=(cx - P["ENC_W"] / 2, cy - P["ENC_H"] / 2,
                  cx + P["ENC_W"] / 2, cy + P["ENC_H"] / 2),
            z=(P["ENC_Z0"], P["ENC_Z1"]),
            source="SIQ-02FVS3 body 11.1x10, z18..20"),
    }''',
    '''    # hw-eda v0.3g: rot90 body = 10 (x) x 11.1 (y); pads on a r7.72 ring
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
            bbox=(25.52, py - 0.45, 26.42, py + 0.45), z=(18.0, 18.4),
            source="SIQ-02FVS3 switch pad A/S/C/B, ring r7.72 at case "
                   "x25.97, y4.70/7.23/10.17/12.70, z18 (hw-eda v0.3g)")''')

# version / output names
sub('"version": "v3.3b-left-dial-clear-left-connectors"',
    '"version": "v3.3c-envelope-update-pads-ring"')
sub('''        "note": "dial shifted right to clear the left-wall connector bodies "
                "(J1 USB-C, SW1 power switch); pedals / tacts re-spaced; shell "
                "geometry identical to v3.2-A - review package, NOT printable",''',
    '''        "note": "v3.3b deck layout with corrected hw envelopes: encoder "
                "body is rot90 (10x11.1) and the A/S/C/B pads sit on a r7.72 "
                "ring OUTSIDE the body bbox (on board, outside the r7.55 "
                "keep-out); SW1 is the real 8.8x3.8 SS12D00G3 (1 A "
                "replacement pending).  Shell geometry unchanged, review only",''')
sub('''        "deviation_from_lead": {''',
    '''        "envelope_update": {
            "encoder_body": "rot90 bbox case x13.25..23.25 / y3.15..14.25",
            "encoder_pads": "ring r7.72, case x25.97, y4.70/7.23/10.17/12.70",
            "pads_to_keepout": 0.17,
            "note": "pads may be outside the body bbox but must stay on the "
                    "board, outside keep-out r7.55 and clear of parts",
            "sw1": "SS12D00G3 body 8.8x3.8; 1 A replacement pending, envelope "
                   "provisional (variant A: inward 3.8 -> x<=6.3)",
        },
        "deviation_from_lead": {''')
sub('case_v3_3b_back_shell.STL', 'case_v3_3c_back_shell.STL')
sub('case_v3_3b_front_shell.STL', 'case_v3_3c_front_shell.STL')
sub('v3_3b_components.npz', 'v3_3c_components.npz')
sub('build_v3_3b_report.json', 'build_v3_3c_report.json')
sub('car-edc v3.3b review (left dial)', 'car-edc v3.3c review (left dial)')
sub('''        ("front deck open under dial (18.25,8.7)", front, (18.25, 8.7, 18.5), False),''',
    '''        ("front deck open under dial (18.25,8.7)", front, (18.25, 8.7, 18.5), False),
        ("front deck open at pad A (25.97,4.70)", front, (25.97, 4.70, 18.2), False),
        ("front deck open at pad B (25.97,12.70)", front, (25.97, 12.70, 18.2), False),''')

# components(): encoder body proxy must be rot90 too (10 x 11.1)
sub('''    comp["enc_body"] = b3.box_center(P["DIAL_CX"], P["DIAL_CY"],
                                     (P["ENC_Z0"] + P["ENC_Z1"]) / 2,
                                     P["ENC_W"], P["ENC_H"],
                                     P["ENC_Z1"] - P["ENC_Z0"])''',
    '''    comp["enc_body"] = b3.box_center(18.25, 8.7,
                                     (P["ENC_Z0"] + P["ENC_Z1"]) / 2,
                                     10.0, 11.1, P["ENC_Z1"] - P["ENC_Z0"])''')

for old, new in subs:
    assert old in s, "pattern not found: %r" % old[:70]
    s = s.replace(old, new)

s = s.replace("build_v3_3b.py - car-edc V3.3b", "build_v3_3c.py - car-edc V3.3c", 1)
io.open(DST, "w", encoding="utf-8", newline="\n").write(s)
print("written", DST, len(s), "chars")
