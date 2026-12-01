# -*- coding: utf-8 -*-
"""_patch_v33d_rectpads.py - encoder pads are real rectangles 1.2 x 1.3 mm.

hw-eda m02652: A/S/C/B pads are 1.2 (x) x 1.3 (y) rectangles centred at case
x25.97, y 4.70/7.23/10.17/12.70 -> outer edge x26.57 -> 0.53 mm to the brake
body (x_min 27.1).  Also recommends r8.1 keep-out / a pad-ring allowed zone.
"""
import io
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(HERE, "build_v3_3d.py")
s = io.open(p, encoding="utf-8").read()

pairs = [
    # 1) collision envelope: 0.9 x 0.9 square -> real 1.2 x 1.3 rectangle
    ('''            bbox=(25.52, py - 0.45, 26.42, py + 0.45), z=(18.0, 18.4),
            source="SIQ-02FVS3 switch pad A/S/C/B, ring r7.72 at case "
                   "x25.97, y4.70/7.23/10.17/12.70, z18 (hw-eda v0.3g)")''',
     '''            bbox=(25.37, py - 0.65, 26.57, py + 0.65), z=(18.0, 18.4),
            source="SIQ-02FVS3 switch pad A/S/C/B, RECT 1.2(x) x 1.3(y) "
                   "centred at case x25.97, y4.70/7.23/10.17/12.70, z18 "
                   "(hw-eda m02652); outer edge x26.57")'''),
    # 2) clearances: pad outer edge 26.57
    ('''        "enc_pads_to_brake_body": round(27.1 - 26.42, 3),''',
     '''        "enc_pad_size": [1.2, 1.3],
        "enc_pad_outer_x": 26.57,
        "enc_pads_to_brake_body": round(27.1 - 26.57, 3),'''),
    # 3) envelope_update note + keepout recommendation
    ('''            "pads_to_keepout": 0.17,''',
     '''            "pads_to_keepout": 0.17,
            "pads_shape": "rect 1.2(x) x 1.3(y), outer edge case x26.57 "
                          "(hw-eda m02652)",
            "keepout_recommendation": "keep r7.55 as the component keep-out but "
                                      "allow the pad ring (case x<=26.6) inside "
                                      "it; do not treat the pads as components",
            "brake_body_clearance_actual": 0.53,'''),
]
for old, new in pairs:
    if old not in s:
        print("WARN missing:", old.splitlines()[0][:70])
    s = s.replace(old, new, 1)

io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("patched", p)
