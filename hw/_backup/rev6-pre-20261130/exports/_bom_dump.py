import openpyxl
p = r"E:\6_harness\car-edc\hw\car-edc-hw-v1\exports\car-edc-hw-v1_BOM_v0.3.xlsx"
wb = openpyxl.load_workbook(p, data_only=True)
for ws in wb.worksheets:
    print("SHEET", ws.title, ws.max_row, ws.max_column)
    for r in ws.iter_rows(min_row=1, max_row=min(ws.max_row, 8), values_only=True):
        print([str(c)[:30] if c is not None else "" for c in r][:9])
