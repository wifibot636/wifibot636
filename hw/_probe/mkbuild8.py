# -*- coding: utf-8 -*-
"""Generate build8.js = build7.js + v0.2 electrical fixes:
   1) R3 -> 2.4k (RMC04022.4K1%N / C325545)
   2) TP4056 TEMP(U2:1) -> GND
   3) VBUS/USB auto-power: D6 VBUS->VSYS, D7 battery->VSYS (schottky OR), LDO/MAX on VSYS
   4) PA4/PA5 -> J6 test-pad header (DNP)
"""
import os, io
os.chdir(r'E:\6_harness\car-edc\hw\_probe')
src = open('build7.js', encoding='utf-8').read()

# --- 1) device table: fix 2.4k part, add schottky ---
old = "  R10K: '0402WGF1002TCE', R100K: '0402WGF1003TCE', R1K: '0402WGF1001TCE', R330: '0402WGF3300TCE', R51K: '0402WGF5101TCE', R24K: 'RMC040232.4K1%N',"
new = "  R10K: '0402WGF1002TCE', R100K: '0402WGF1003TCE', R1K: '0402WGF1001TCE', R330: '0402WGF3300TCE', R51K: '0402WGF5101TCE', R24K: 'RMC04022.4K1%N',\n  SCH: 'B5819W',"
assert old in src
src = src.replace(old, new)

# --- 2) REF_DEV: add D6/D7 schottky + J6 test pads ---
old = "  D1: D.LEDR, D2: D.LEDG, D3: D.LEDR, D4: D.LEDG, D5: D.LEDB,"
new = "  D1: D.LEDR, D2: D.LEDG, D3: D.LEDR, D4: D.LEDG, D5: D.LEDB,\n  D6: D.SCH, D7: D.SCH, J6: D.HDR2,"
assert old in src
src = src.replace(old, new)

# --- 3) DNP: J6 pads not populated ---
old = "const DNP = { SW7: 1, SW8: 1 };"
new = "const DNP = { SW7: 1, SW8: 1, J6: 1 };"
assert old in src
src = src.replace(old, new)

# --- 4) nets: VBUS auto-power path, VSYS node, battery sense on BAT_RAW, PA4/PA5 pads ---
old = """  VBUS_5V: ['J1:A4', 'J1:A9', 'J1:B4', 'J1:B9', 'U2:4', 'U2:8', 'C1:1', 'R4:1', 'R5:1'],
  BAT_RAW: ['J2:1', 'U2:5', 'SW1:3', 'C2:1'],
  VBAT: ['SW1:1', 'U3:1', 'U3:3', 'C3:1', 'U4:7', 'U4:8', 'C19:1', 'C20:1', 'R1:1'],"""
new = """  VBUS_5V: ['J1:A4', 'J1:A9', 'J1:B4', 'J1:B9', 'U2:4', 'U2:8', 'C1:1', 'R4:1', 'R5:1', 'D6:A'],
  BAT_RAW: ['J2:1', 'U2:5', 'SW1:3', 'C2:1', 'R1:1'],
  VBAT: ['SW1:1', 'D7:A'],
  VSYS: ['U3:1', 'U3:3', 'C3:1', 'U4:7', 'U4:8', 'C19:1', 'C20:1', 'D6:K', 'D7:K'],
  HALL_PA4: ['U1:14', 'J6:1'], HALL_PA5: ['U1:15', 'J6:2'],"""
assert old in src
src = src.replace(old, new)

# --- 5) TEMP pin grounded ---
old = "const GNDPINS = ['J1:A1', 'J1:A12', 'J1:B1', 'J1:B12', 'J1:17', 'J1:18', 'J1:19', 'J1:20', 'U2:3', 'U2:9',"
new = "const GNDPINS = ['J1:A1', 'J1:A12', 'J1:B1', 'J1:B12', 'J1:17', 'J1:18', 'J1:19', 'J1:20', 'U2:1', 'U2:3', 'U2:9',"
assert old in src
src = src.replace(old, new)

# --- 6) export file names -> v0.2 ---
for a, b in [("car-edc-hw-v1_sch'", "car-edc-hw-v1_sch_v0.2'"),
             ("car-edc-hw-v1_sch.png'", "car-edc-hw-v1_sch_v0.2.png'"),
             ("car-edc-hw-v1_sch.pdf'", "car-edc-hw-v1_sch_v0.2.pdf'"),
             ("car-edc-hw-v1_netlist'", "car-edc-hw-v1_netlist_v0.2'"),
             ("car-edc-hw-v1_netlist.txt'", "car-edc-hw-v1_netlist_v0.2.txt'"),
             ("car-edc-hw-v1_BOM_sch'", "car-edc-hw-v1_BOM_v0.2'"),
             ("car-edc-hw-v1_BOM_sch.xlsx'", "car-edc-hw-v1_BOM_v0.2.xlsx'")]:
    src = src.replace(a, b)

open('build8.js', 'w', encoding='utf-8', newline='\n').write(src)
print('build8 written', len(src))
