# -*- coding: utf-8 -*-
"""_fix_v33d_clear.py - v3.3d clearances: pad ring r7.8, add disc<->SW1 gap."""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(HERE, "build_v3_3d.py")
s = io.open(p, encoding="utf-8").read()

old = '''        "enc_pad_ring_radius": 7.72,
        "enc_pad_xy_case": [[25.97, py] for py in pad_y],
        "enc_pad_ring_minus_keepout": round(7.72 - (r + 0.3), 3),
        "enc_pads_to_brake_body": round(27.1 - 26.42, 3),
        "disc_to_left_wall_inner": round(disc.bounds[0] - 1.5, 3),
        "disc_to_screen_frame_bottom": round(SCREEN_FRAME_BOTTOM - disc.bounds[3], 3),
        "disc_overhang_bottom_rim": round(2.5 - disc.bounds[1], 3),
        "enc_body_to_left_wall_inner": round(body_dial.bounds[0] - 1.5, 3),
        "enc_body_to_J1_envelope": round(body_dial.bounds[0] - 8.5, 3),
        "enc_body_to_SW1_envelope": round(body_dial.bounds[0] - 6.3, 3),
    }'''
new = '''        "enc_pad_ring_radius": 7.8,          # Lead m02511 envelope radius
        "enc_pad_ring_radius_actual": 7.72,  # hw-eda v0.3g pad ring
        "enc_pad_xy_case": [[25.97, py] for py in pad_y],
        "enc_pad_ring_minus_keepout": round(7.72 - (r + 0.3), 3),
        "enc_pads_to_brake_body": round(27.1 - 26.42, 3),
        "disc_to_left_wall_inner": round(disc.bounds[0] - 1.5, 3),
        "disc_to_screen_frame_bottom": round(SCREEN_FRAME_BOTTOM - disc.bounds[3], 3),
        "disc_overhang_bottom_rim": round(2.5 - disc.bounds[1], 3),
        "disc_to_SW1_envelope": round(disc.bounds[0] - 9.2, 3),
        "enc_body_to_left_wall_inner": round(body_dial.bounds[0] - 1.5, 3),
        "enc_body_to_J1_envelope": round(body_dial.bounds[0] - 8.5, 3),
        "enc_body_to_SW1_envelope": round(body_dial.bounds[0] - 9.2, 3),
        "sw1_z_pending": True,
        "sw1_z_note": "C319013 body 12.7x6.7x6.4; 6.4 tall on PCB top z18 "
                      "would reach z24.4 > 22 - hw is confirming the mounting, "
                      "so the z envelope (18..22) is tentative",
    }'''
if old in s:
    s = s.replace(old, new)
    print("patched clearances")
else:
    print("WARN clearances block not found")

io.open(p, "w", encoding="utf-8", newline="\n").write(s)
