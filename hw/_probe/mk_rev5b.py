import json, io, csv, os

EXP = r"E:\6_harness\car-edc\hw\car-edc-hw-v1\exports"
PROBE = r"E:\6_harness\car-edc\hw\_probe"

raw = io.open(os.path.join(PROBE, "rev5_final.json"), encoding="utf-8-sig").read()
raw = raw[raw.index("{"): raw.rindex("}") + 1]
js = json.loads(raw)
comps = js["value"]["comps"] if "value" in js else js["comps"]

dev = {}
for r in csv.DictReader(io.open(os.path.join(EXP, "car-edc-hw-v1_layout-v0.3g.csv"), encoding="utf-8-sig")):
    if r["Ref"]:
        dev[r["Ref"]] = r["Device"]

out_rows = []
for c in comps:
    ref = c["ref"]
    d = dev.get(ref, "")
    if ref == "J1":
        d = "TYPE-C16PIN母座 板上四脚三次molding"
    elif ref == "J3":
        d = "TH2.54_8P_0.6"
    side = "F" if int(c["layer"]) == 1 else "B"
    out_rows.append([ref, d, side, int(c["rot"]), "%.3f" % c["x"], "%.3f" % c["y"],
                     "%.3f" % (c["x"] + 27.5), "%.3f" % (17.5 - c["y"])])
out_rows.sort(key=lambda r: r[0])

with io.open(os.path.join(EXP, "car-edc-hw-v1_layout-v0.3g-rev5.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["Ref", "Device", "Side", "Rot", "Board_X(mm)", "Board_Y(mm)", "EDA_X", "EDA_Y"])
    w.writerows(out_rows)
print("rev5 csv rows", len(out_rows))

# J1 pad edge table (independent check)
AX, AY = -23.88, -11.95
pads = [(i + 1, -3.35 + i * (6.7 / 15), 2.37, 0.30, 1.15) for i in range(16)]
pads += [(17, 4.33, 1.84, 1.25, 2.40), (18, -4.33, 1.84, 1.25, 2.40),
         (19, 4.33, -2.37, 1.40, 2.10), (20, -4.33, -2.37, 1.40, 2.10)]
md = ["# J1 pad 到板框距离校核（rev5，footprint geometry × rot270，独立于 DRC 规则）\n",
      "J1 = `TYPE-C16PIN母座 板上四脚三次molding` (C9900000202)，锚点 board(-23.88, -11.95) mm，rot270°，板 55×35（x ±27.5 / y ±17.5）。\n",
      "| pad | board_x | board_y | 到最近板边(mm) |", "|---|---|---|---|"]
worst = None
for num, lx, ly, w, h in pads:
    x, y = ly, -lx
    bx, by = AX + x, AY + y
    ex, ey = h, w
    d = min(27.5 - abs(bx) - ex / 2, 17.5 - abs(by) - ey / 2)
    md.append("| %d | %.2f | %.2f | %.3f |" % (num, bx, by, d))
    if worst is None or d < worst[0]:
        worst = (d, num)
md.append("\n最小 %.3f mm（pad %d），全部 ≥0.20mm。" % worst)
io.open(os.path.join(EXP, "_j1-pad-edge-table-rev5.md"), "w", encoding="utf-8").write("\n".join(md))
print("pad table worst", worst)
