# -*- coding: utf-8 -*-
import sys, openpyxl
sys.stdout.reconfigure(encoding='utf-8')
wb = openpyxl.load_workbook(r'E:\6_harness\car-edc\hw\car-edc-hw-v1\exports\car-edc-hw-v1_BOM_rev6.xlsx', data_only=True)
for ws in wb.worksheets:
    print('==', ws.title, ws.max_row, 'x', ws.max_column)
    for i, r in enumerate(ws.iter_rows(values_only=True), 1):
        s = ' | '.join('' if v is None else str(v) for v in r)
        print(i, s[:300])
