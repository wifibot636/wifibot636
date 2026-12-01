# -*- coding: utf-8 -*-
"""_patch_v33d_variants.py - record both left-wall switch opening variants.

Inserts `power_switch_opening_variants` (A front-mount / B back-mount) plus
geometry checks into the v3.3d report dict.  No shell STL is re-cut.
"""
import io
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(HERE, "build_v3_3d.py")
s = io.open(p, encoding="utf-8").read()

anchor = '''        "power_switch_opening": {'''
block = '''        "power_switch_opening_variants": {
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
            "note": "prepare both variants, cut only one after hw fixes the SW1 z",
        },
        "power_switch_opening": {'''
if anchor not in s:
    print("WARN anchor missing")
    sys.exit(1)
s = s.replace(anchor, block, 1)
old_status = '"status": "RECORDED ONLY - shell STL not re-cut yet, because the "'
new_status = '"status": "RECORDED ONLY (variant A) - shell STL not re-cut yet, because the "'
s = s.replace(old_status, new_status)
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("patched", p)
