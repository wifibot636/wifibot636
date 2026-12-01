import sys, json
sys.stdout.reconfigure(encoding='utf-8')
import openpyxl
wb=openpyxl.load_workbook(r'E:\6_harness\car-edc\hw\car-edc-hw-v1\exports\car-edc-hw-v1_BOM_rev6.xlsx', data_only=True)
ws=wb.active
print('sheet',ws.title, ws.max_row, ws.max_column)
for r in ws.iter_rows(min_row=1,max_row=6,values_only=True):
    print(r)
