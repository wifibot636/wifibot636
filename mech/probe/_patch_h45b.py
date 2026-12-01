import io
import os

here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bp = os.path.join(here, "build_v3_2.py")
s = io.open(bp, encoding="utf-8").read()

subs = [
    ("TACT = 4.5        # Lead m01949: TS-1187A-B-I-B H4.5 -> cap top z22.5, 0.5 mm proud of dial",
     "TACT = 5.1        # tact BODY footprint (xy), TS-1187A-B-I-B is 5.1 x 5.1\n"
     "TACT_H = 4.5      # Lead m01949: TS-1187A-B-I-B H4.5 -> cap top z22.5, 0.5 mm proud of dial"),
    ('''    for nm, x, y in TACT_KEYS:
        comp["tact_" + nm] = b3.box_center(x, y, 18.0 + TACT / 2,
                                           TACT, TACT, TACT)''',
     '''    for nm, x, y in TACT_KEYS:
        comp["tact_" + nm] = b3.box_center(x, y, 18.0 + TACT_H / 2,
                                           TACT, TACT, TACT_H)'''),
    ('''           "tact": dict(height=TACT, body_xy=[5.1, 5.1], top_z=18.0 + TACT,
                        dial_top_z=P["DIAL_Z1"],
                        delta_proud=round((18.0 + TACT) - P["DIAL_Z1"], 3),
                        flush_with_dial=abs((18.0 + TACT) - P["DIAL_Z1"]) < 1e-9,
                        judgement="basically flush: cap 0.5 mm proud of dial top",
                        part="TS-1187A-B-I-B 5.1x5.1 P3.70 H4.5"),''',
     '''           "tact": dict(height=TACT_H, body_xy=[TACT, TACT], top_z=18.0 + TACT_H,
                        dial_top_z=P["DIAL_Z1"],
                        delta_proud=round((18.0 + TACT_H) - P["DIAL_Z1"], 3),
                        flush_with_dial=abs((18.0 + TACT_H) - P["DIAL_Z1"]) < 1e-9,
                        judgement="basically flush: cap 0.5 mm proud of dial top",
                        part="TS-1187A-B-I-B 5.1x5.1 P3.70 H4.5"),'''),
]
for old, new in subs:
    assert old in s, old[:70]
    s = s.replace(old, new)
io.open(bp, "w", encoding="utf-8", newline="\n").write(s)
print("patched build_v3_2.py for TACT_H")
