import json, csv

src = r"E:\6_harness\car-edc\hw\_probe\rev6_fix.json"
with open(src, encoding="utf-8-sig") as f:
    raw = f.read()
obj = json.loads(raw[raw.index("{"):])
items = obj["value"]["items"]
out = r"E:\6_harness\car-edc\hw\car-edc-hw-v1\exports\car-edc-hw-v1_layout-v0.3g-rev6.csv"
with open(out, "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f)
    w.writerow(["Ref", "Board_X(mm)", "Board_Y(mm)", "Layer", "Note"])
    for it in sorted(items, key=lambda x: x["ref"]):
        note = "FPC connector rev6" if it["ref"] == "FPC1" else ("DNP removed (JP1/JP2)" if it["ref"] in ("JP1", "JP2") else "")
        w.writerow([it["ref"], it["x"], it["y"], it["layer"], note])
print("wrote", out, "rows", len(items))
# quick report of new parts
for it in items:
    if it["ref"] in ("FPC1", "Q3", "R21", "C29", "C30", "C31", "U3", "C14", "C19", "C12", "C21", "Q1"):
        print(it)
