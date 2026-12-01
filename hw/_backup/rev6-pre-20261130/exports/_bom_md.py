import openpyxl

p = r"E:\6_harness\car-edc\hw\car-edc-hw-v1\exports\car-edc-hw-v1_BOM_v0.3.xlsx"
out = r"E:\6_harness\car-edc\hw\car-edc-hw-v1\exports\BOM_v0.3-可读版.md"
wb = openpyxl.load_workbook(p, data_only=True)
ws = wb.worksheets[0]
rows = [[("" if c is None else str(c)) for c in r] for r in ws.iter_rows(values_only=True)]
hdr = rows[0]
with open(out, "w", encoding="utf-8") as f:
    f.write("| " + " | ".join(hdr) + " |\n")
    f.write("|" + "---|" * len(hdr) + "\n")
    for r in rows[1:]:
        f.write("| " + " | ".join(r) + " |\n")
print("rows", len(rows) - 1, "->", out)
for r in rows[1:]:
    print(" | ".join(r[:8]))
