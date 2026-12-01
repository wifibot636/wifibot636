import csv, json, io, os
EXP = r"E:\6_harness\car-edc\hw\car-edc-hw-v1\exports"
pos = json.load(io.open(os.path.join(EXP, "pos_final.json"), encoding="utf-8"))
base = list(csv.DictReader(io.open(os.path.join(EXP, "car-edc-hw-v1_layout-v0.3g.csv"), encoding="utf-8-sig")))
dev = {}
for r in base:
    ref = (r.get("Ref") or "").strip()
    if ref:
        dev[ref] = (r.get("Device") or "").strip()
rows = []
for p in sorted(pos, key=lambda q: q["ref"]):
    ref = p["ref"]
    b = next((x for x in base if (x.get("Ref") or "").strip() == ref), None)
    bx = float(b["Board_X"]) if b else None
    by = float(b["Board_Y"]) if b else None
    dx = round(p["x"] - bx, 2) if bx is not None else ""
    dy = round(p["y"] - by, 2) if by is not None else ""
    rows.append({
        "Ref": ref, "Device": dev.get(ref, ""),
        "Side": "B" if p["layer"] == 2 else "F",
        "Rot": p["rot"], "Board_X": p["x"], "Board_Y": p["y"],
        "EDA_X": round(p["x"] + 27.5, 2), "EDA_Y": round(17.5 - p["y"], 2),
        "dX_vs_v0.3g": dx, "dY_vs_v0.3g": dy,
        "Note": "ENC_AB_SWAPPED" if ref == "SW8" else "",
    })
out = os.path.join(EXP, "car-edc-hw-v1_layout-v0.3g-rev4.csv")
cols = ["Ref", "Device", "Side", "Rot", "Board_X", "Board_Y", "EDA_X", "EDA_Y", "dX_vs_v0.3g", "dY_vs_v0.3g", "Note"]
with io.open(out, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=cols)
    w.writeheader(); w.writerows(rows)
moved = [r for r in rows if r["dX_vs_v0.3g"] not in ("", 0.0) or r["dY_vs_v0.3g"] not in ("", 0.0)]
print("rows", len(rows), "moved", len(moved))
print(out)
