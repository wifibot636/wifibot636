# -*- coding: utf-8 -*-
"""_patch_v33d_switch2a.py - record the 2a switch decision (K3-1203S-E1 + P-MOS).

Adds to the v3.3d report:
  * power_switch_2a  : part, body size, envelope (z18.0..18.7 tentative),
                       opening PENDING 6.0 x 3.5, slider-cap spec
  * slider_cap       : new printed part (separate STL later)
  * deck_front_check : placeholder for Q2/R20 front-side parts near SYS/VSYS
No shell STL is re-cut.
"""
import io
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(HERE, "build_v3_3d.py")
s = io.open(p, encoding="utf-8").read()

anchor = '''        "power_switch_opening": {'''
block = '''        "power_switch_2a": {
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
        "power_switch_opening": {'''
if anchor not in s:
    print("WARN anchor missing")
    sys.exit(1)
s = s.replace(anchor, block, 1)

# mark the old A/B variants superseded by 2a (kept for traceability)
s = s.replace('"note": "prepare both variants, cut only one after hw fixes the SW1 z"',
              '"note": "SUPERSEDED by power_switch_2a (Lead m02663) - kept for '
              'traceability; do not cut"')
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("patched", p)
