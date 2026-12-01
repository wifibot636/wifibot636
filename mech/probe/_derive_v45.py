# -*- coding: utf-8 -*-
"""_derive_v45.py - build_v4_4.py -> build_v4_5.py (foam-stack revision).

v4.5 changes (Lead m04067):
  * carrier 1.2 -> 0.9 thick (z18.20-19.10); 0.3 compressed foam on top
    (19.10-19.40) presses the panel back; carrier groove 0.3 deep
  * bezel foam groove 0.5 -> 0.2 (light-shield relief, no compression)
  * screen cavity tolerance 36.4x19.5 -> 36.6x19.7; carrier outer 36.6x19.7
  * M2x3.5 -> M2x4
"""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = os.path.join(HERE, "build_v4_4.py")
dst = os.path.join(HERE, "build_v4_5.py")
s = io.open(src, encoding="utf-8").read()


def sub(old, new, count=1):
    global s
    assert old in s, "NOT FOUND: " + old[:70]
    s = s.replace(old, new, count)


# --- docstring / outputs -----------------------------------------------------
sub("exports/_draft_v4_4/draft_case_v4_4_A_back_shell.STL",
    "exports/_draft_v4_5/draft_case_v4_5_A_back_shell.STL")
sub("exports/_draft_v4_4/draft_case_v4_4_A_front_shell.STL",
    "exports/_draft_v4_5/draft_case_v4_5_A_front_shell.STL")
sub("exports/_draft_v4_4/draft_case_v4_4_B_front_shell.STL",
    "exports/_draft_v4_5/draft_case_v4_5_B_front_shell.STL")
sub("probe/_draft/draft_build_v4_4_report.json",
    "probe/_draft/draft_build_v4_5_report.json")
sub('"draft_case_v4_4_A_back_shell.STL"', '"draft_case_v4_5_A_back_shell.STL"')
sub('"draft_case_v4_4_A_front_shell.STL"', '"draft_case_v4_5_A_front_shell.STL"')
sub('"draft_case_v4_4_B_front_shell.STL"', '"draft_case_v4_5_B_front_shell.STL"')
sub('os.path.join(HERE, "exports", "_draft_v4_4")',
    'os.path.join(HERE, "exports", "_draft_v4_5")')

# --- geometry ----------------------------------------------------------------
sub("FOAM_D = 0.5                 # foam groove depth",
    "FOAM_D = 0.2                 # bezel light-shield relief (no compression)")
sub("CAVITY_W, CAVITY_H = 36.40, 19.50   # screen cavity (panel + 0.1 dia)",
    "CAVITY_W, CAVITY_H = 36.60, 19.70   # FDM screen cavity (0.16-0.17 per side)")
sub("CARRIER_Z0, CARRIER_Z1 = 18.2, PANEL_Z0 # carrier frame 1.2 thick",
    "CARRIER_Z0, CARRIER_Z1 = 18.2, 19.10   # carrier frame 0.9 thick\n"
    "FOAM_CARRIER_Z0, FOAM_CARRIER_Z1 = 19.10, PANEL_Z0   # 0.3 compressed foam (proxy only)")
sub("CARRIER_W, CARRIER_H = 36.4, 19.5",
    "CARRIER_W, CARRIER_H = 36.6, 19.7")

# --- checks: the 0.2 groove is shallower, move the probe point --------------
sub('("front foam groove open (top)", front_A, (cx, cy + (18.6 + 1.5) / 2, FRAME_Z0 + 0.25), False),',
    '("front foam groove open (top)", front_A, (cx, cy + (18.6 + 1.5) / 2, FRAME_Z0 + 0.10), False),')
sub('("front foam groove open (left)", front_A, (cx - (34.6 + 1.5) / 2, cy, FRAME_Z0 + 0.25), False),',
    '("front foam groove open (left)", front_A, (cx - (34.6 + 1.5) / 2, cy, FRAME_Z0 + 0.10), False),')

# --- report ------------------------------------------------------------------
sub('"version": "v4.4-carrier-frame"', '"version": "v4.5-foam-stack"')
sub('"panel": {"w": PAN_W, "h": PAN_H, "thickness": GLASS_MAX, "cavity_w": CAVITY_W, "cavity_h": CAVITY_H,',
    '"panel": {"w": PAN_W, "h": PAN_H, "thickness": GLASS_MAX, "cavity_w": CAVITY_W, "cavity_h": CAVITY_H,\n'
    '                  "foam": {"compressed": 0.3, "z": [FOAM_CARRIER_Z0, FOAM_CARRIER_Z1],\n'
    '                           "note": "0.3 compressed foam ring on carrier front, presses panel back"},')
sub('"screw": "M2x3.5 self-tapping from below, head in carrier counterbore"',
    '"screw": "M2x4 self-tapping from below, head in carrier counterbore (0.9 carrier + 1.56 post = 2.46, 1.5 into pilot)"')

io.open(dst, "w", encoding="utf-8", newline="\n").write(s)
print("wrote", dst, len(s), "chars")
