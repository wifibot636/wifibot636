import csv, os, json

EXP = r"E:\6_harness\car-edc\hw\car-edc-hw-v1\exports"
src = os.path.join(EXP, "car-edc-hw-v1_layout-v0.3g-rev4.csv")
dst = os.path.join(EXP, "car-edc-hw-v1_layout-v0.3g-rev5.csv")

# J1 new footprint (TYPE-C16PIN母座 板上四脚三次molding, C9900000202)
AX, AY = -23.88, -11.95
# pads: (num, local x, local y, w, h)
pads = []
xs = [-3.35 + i * (6.7 / 15) for i in range(16)]
for i, x in enumerate(xs):
    pads.append((i + 1, x, 2.37, 0.30, 1.15))
pads += [(17, 4.33, 1.84, 1.25, 2.40), (18, -4.33, 1.84, 1.25, 2.40),
         (19, 4.33, -2.37, 1.40, 2.10), (20, -4.33, -2.37, 1.40, 2.10)]

def rot270(x, y):
    return (y, -x)

rows = []
worst = None
for num, lx, ly, w, h in pads:
    x, y = rot270(lx, ly)
    bx, by = AX + x, AY + y
    # after 270 deg rotation, pad extents swap
    ex, ey = h, w
    d = min(27.5 - abs(bx) - ex / 2, 17.5 - abs(by) - ey / 2)
    rows.append({"pad": num, "board_x": round(bx, 3), "board_y": round(by, 3),
                 "edge_dist_mm": round(d, 3)})
    if worst is None or d < worst["edge_dist_mm"]:
        worst = rows[-1]
print("J1 pad edge clearance worst:", worst)
print("all >= 0.2mm:", all(r["edge_dist_mm"] >= 0.2 for r in rows))

with open(dst, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    with open(src, encoding="utf-8-sig") as g:
        for i, line in enumerate(g):
            if i == 0:
                w.writerow(line.rstrip("\n").split(",") + ["Note_v5"])
                continue
            cells = next(csv.reader([line]))
            ref = cells[0]
            if ref == "J1":
                cells[1] = "TYPE-C16PIN母座 板上四脚三次molding"
                cells[2] = "F"
                cells[3] = "270"
                # Case/Board/EDA for anchor
                cells[5] = f"{2.5 + (27.5 + AX):.2f}"  # Case_X not used; keep placeholder replaced below
                w.writerow(cells + ["v5: J1 new footprint C9900000202; anchor board(-23.88,-11.95) rot270; front face board x=-29.02(case 0.98)"])
            else:
                w.writerow(cells + [""])

print("written", dst)

# pad table md
md = []
md.append("## J1 pad 到板框距离独立校核（rev5，footprint geometry × rot270，不含 DRC 规则）\n")
md.append("J1 = `TYPE-C16PIN母座 板上四脚三次molding` (C9900000202)，锚点 board(-23.88, -11.95) mm，rot 270°，板框 55×35 mm（x ±27.5 / y ±17.5）。\n")
md.append("| pad | board_x | board_y | 到最近板边 (mm) |")
md.append("|---|---|---|---|")
for r in rows:
    md.append("| %d | %.3f | %.3f | %.3f |" % (r["pad"], r["board_x"], r["board_y"], r["edge_dist_mm"]))
md.append("\n最小 %.3f mm（pad %d），全部 ≥ 0.20 mm；板边禁区仍按 JLC 2 层规则 0.20mm 执行。" % (worst["edge_dist_mm"], worst["pad"]))
open(os.path.join(EXP, "_j1-pad-edge-table-rev5.md"), "w", encoding="utf-8").write("\n".join(md))
print("pad table written")
