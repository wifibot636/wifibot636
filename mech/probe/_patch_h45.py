import io
import json
import os

here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bp = os.path.join(here, "build_v3_2.py")
s = io.open(bp, encoding="utf-8").read()

subs = [
    ("TACT = 4.0        # Lead m01821: 4.0 mm tall tact -> cap top z22.0, flush with dial top",
     "TACT = 4.5        # Lead m01949: TS-1187A-B-I-B H4.5 -> cap top z22.5, 0.5 mm proud of dial"),
    ('    rep = {"version": "v3.2-A-final",',
     '    rep = {"version": "v3.2-A-final-H4.5",'),
    ('''           "tact": dict(height=TACT, body_xy=[5.1, 5.1], top_z=18.0 + TACT,
                        dial_top_z=P["DIAL_Z1"],
                        flush_with_dial=abs((18.0 + TACT) - P["DIAL_Z1"]) < 1e-9,
                        alternative_5p1_top_z=18.0 + 5.1),''',
     '''           "tact": dict(height=TACT, body_xy=[5.1, 5.1], top_z=18.0 + TACT,
                        dial_top_z=P["DIAL_Z1"],
                        delta_proud=round((18.0 + TACT) - P["DIAL_Z1"], 3),
                        flush_with_dial=abs((18.0 + TACT) - P["DIAL_Z1"]) < 1e-9,
                        judgement="basically flush: cap 0.5 mm proud of dial top",
                        part="TS-1187A-B-I-B 5.1x5.1 P3.70 H4.5"),'''),
]
for old, new in subs:
    assert old in s, old[:60]
    s = s.replace(old, new)
io.open(bp, "w", encoding="utf-8", newline="\n").write(s)
print("patched build script")

# patch the existing report JSON without re-running the mesher (geometry unchanged)
rp = os.path.join(here, "probe", "build_v3_2_report.json")
r = json.load(io.open(rp, encoding="utf-8"))
r["version"] = "v3.2-A-final-H4.5"
r["note"] = ("dial on the PCB FRONT (deck face), axis z; right-wall slot removed; "
             "final review package (NOT printable); tact = TS-1187A-B-I-B H4.5")
r["tact"] = dict(height=4.5, body_xy=[5.1, 5.1], top_z=22.5, dial_top_z=22.0,
                 delta_proud=0.5, flush_with_dial=False,
                 judgement="basically flush: cap 0.5 mm proud of dial top",
                 part="TS-1187A-B-I-B 5.1x5.1 P3.70 H4.5")
json.dump(r, io.open(rp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("patched report:", r["version"], r["tact"])
