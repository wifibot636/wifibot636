# -*- coding: utf-8 -*-
"""_patch_v42_slot.py - refine the fpc_slot block of the v4.2 report."""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(HERE, "build_v4_2.py")
s = io.open(p, encoding="utf-8").read()

old = '''        "fpc_slot": {"slot_x": [SLOT_X0, SLOT_X1], "slot_width": round(SLOT_X1 - SLOT_X0, 3),
                     "net_opening_x": [SLOT_X0, CONN_X0 + RIB_W + 0.0],
                     "net_width": 2.0,
                     "note": "48.4-50.4 net (slot + relief merge); lid area 50.7-56.4 x 23.2-31.1 stays z18-21"},'''
new = '''        "fpc_slot": {
            "panel_edge_x": PANEL_EDGE_X,
            "slot_x": [SLOT_X0, SLOT_X1],
            "slot_width": round(SLOT_X1 - SLOT_X0, 3),
            "channel_x": [SLOT_X0, 50.4],
            "channel_width": 2.0,
            "relief_x": [CONN_X0, CONN_X1],
            "merged_void_at_z18_20.44": [SLOT_X0, CONN_X1],
            "lid_open_area_x": [CONN_X0 + RIB_W, CONN_X1],
            "lid_open_area_y": [CONN_Y0 + RIB_W, CONN_Y1 - RIB_W],
            "lid_open_area_z": [CONN_Z0, RELIEF_A_Z1],
            "note": "net FPC channel 48.4-50.4 (2.0): 48.4-50.0 was already open from the old "
                    "40x22 module clearance, 49.9+ is the connector relief pocket",
        },
        "bbox": {k: [list(v["bbox"][0]), list(v["bbox"][3])] if False else v["bbox"]
                 for k, v in reps.items()},'''
assert old in s, "slot block not found"
s = s.replace(old, new, 1)
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("patched")
