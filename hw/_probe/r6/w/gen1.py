# -*- coding: utf-8 -*-
"""rev6 layout export generator: CSV (case/board/EDA) + coord-check MD + layout preview PNG."""
import sys, json, csv, math, re
sys.stdout.reconfigure(encoding='utf-8')
from PIL import Image, ImageDraw, ImageFont
import openpyxl

BASE = r'E:\6_harness\car-edc\hw\_probe\r6'
EXP  = r'E:\6_harness\car-edc\hw\car-edc-hw-v1\exports'
BOM  = r'E:\6_harness\car-edc\hw\car-edc-hw-v1\exports\car-edc-hw-v1_BOM_rev6.xlsx'

MM = 39.3701

def load_p15():
    with open(BASE + r'\p15_out.json', encoding='utf-8-sig') as f:
        raw = f.read()
    obj = json.loads(raw[raw.index('{"'):] if not raw.lstrip().startswith('{') else raw)
    v = obj['value']
    return {c['d']: c for c in v['comps']}

def load_actual():
    with open(BASE + r'\p31_out.txt', encoding='utf-8-sig') as f:
        raw = f.read()
    obj = json.loads(raw[raw.index('{"'):])
    return {c['d']: c for c in obj['value']['comps']}

def load_bom():
    wb = openpyxl.load_workbook(BOM, data_only=True)
    ws = wb.active
    m = {}
    for row in ws.iter_rows(min_row=2, values_only=True):
        if not row or row[3] is None:
            continue
        des = str(row[3])
        part = str(row[6] or '').strip()
        lcsc = str(row[8] or '').strip()
        for d in [x.strip() for x in des.split(',')]:
            m[d] = (part, lcsc)
    return m

def natkey(s):
    return [int(t) if t.isdigit() else t for t in re.split(r'(\d+)', s)]

def world_bbox(body, ax, ay, rot, layer):
    """body = local mm bbox {x0,y0,x1,y1}; returns world (x0,y0,x1,y1) board mm."""
    xs, ys = [], []
    for lx in (body['x0'], body['x1']):
        for ly in (body['y0'], body['y1']):
            ty = -ly if layer == 2 else ly
            r = math.radians(rot)
            x = ax + lx * math.cos(r) - ty * math.sin(r)
            y = ay + lx * math.sin(r) + ty * math.cos(r)
            xs.append(x); ys.append(y)
    return (min(xs), min(ys), max(xs), max(ys))

def pad_world(px, py, rot, layer, ax, ay):
    ty = -py if layer == 2 else py
    r = math.radians(rot)
    return (ax + px * math.cos(r) - ty * math.sin(r), ay + px * math.sin(r) + ty * math.cos(r))

# ---------- load ----------
p15 = load_p15()
act = load_actual()
bom = load_bom()

HEIGHTS = {  # mm, 正面器件估高（库不提供 3D）
    'C0201': 0.3, 'C0402': 0.5, 'C0603': 0.8, 'C1206': 1.1,
    'R0402': 0.35, 'R0603': 0.55,
    'SOT-23': 1.1, 'SOT-23-3': 1.1, 'SOT-25': 1.1, 'SOT-23-5': 1.1, 'SOT-23-6': 1.1,
    'QFN': 0.9, 'TQFN': 0.8, 'UFQFPN': 0.8, 'SOP': 1.5,
    'XH2.54': 7.0, 'TYPE-C': 3.3, 'WR-WTB': 2.5,
    'SW': 4.5, 'MSK12C02': 1.5, 'SIQ-02FVS3': 11.0, 'DM1-3P': 6.0,
    'FPC-SMD': 2.5, 'XTAL': 0.8,
}

def height_of(fp):
    f = fp.upper()
    if 'FPC-SMD' in f: return 2.5
    if 'TYPE-C' in f: return 3.3
    if 'XH2.54' in f or 'WT125' in f: return 7.0
    if 'SIQ-02' in f: return 11.0
    if 'DM1' in f: return 6.0
    if 'MSK12' in f: return 1.5
    if 'TS-1187' in f: return 4.5
    if 'UFQFPN' in f: return 0.8
    if 'TQFN' in f: return 0.8
    if 'QFN' in f: return 0.9
    if 'SOT' in f: return 1.1
    if 'NX5032' in f or 'XTAL' in f or 'GA' in f: return 0.8
    if 'C1206' in f: return 1.1
    if 'C0603' in f: return 0.8
    if 'C0402' in f: return 0.5
    if 'R0603' in f: return 0.55
    if 'R0402' in f: return 0.35
    if 'L0' in f or 'IND' in f: return 1.0
    return 1.0

rows = []
for d, a in act.items():
    src = p15[d]
    fp = src['fp']['name']
    geo = src['geo']
    body = geo['body']
    x, y, rot, layer = a['x'], a['y'], int(round(a['rot'])) % 360, a['layer']
    bb = world_bbox(body, x, y, rot, layer)
    part, lcsc = bom.get(d, ('', ''))
    rows.append(dict(ref=d, fp=fp, part=part, lcsc=lcsc, x=x, y=y, rot=rot, layer=layer,
                     bb=bb, h=height_of(fp), geo=geo))
rows.sort(key=lambda r: natkey(r['ref']))
N = len(rows)
print('rows', N, 'top', sum(1 for r in rows if r['layer'] == 1), 'bottom', sum(1 for r in rows if r['layer'] == 2))

fpc = [r for r in rows if r['ref'] == 'FPC1'][0]
print('FPC1 bbox', [round(v, 3) for v in fpc['bb']], 'x', round(fpc['x'], 3), 'y', round(fpc['y'], 3), 'rot', fpc['rot'], 'layer', fpc['layer'])

# ---------- rev5 baseline ----------
rev5 = {}
with open(EXP + r'\car-edc-hw-v1_layout-v0.3g-rev5.csv', encoding='utf-8-sig') as f:
    for r in csv.DictReader(f):
        rev5[r['Ref']] = (float(r['Board_X(mm)']), float(r['Board_Y(mm)']), int(r['Rot']), 1 if r['Side'] == 'F' else 2)

def fmt(v, n=3):
    return ('%.' + str(n) + 'f') % v

# ---------- CSV ----------
csv_path = EXP + r'\car-edc-hw-v1_layout-v0.3g-rev6.csv'
with open(csv_path, 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f)
    w.writerow(['Ref', 'Device', 'LCSC', 'Side(F/B)', 'Rot(deg)', 'Case_X(mm)', 'Case_Y(mm)',
                'Board_X(mm)', 'Board_Y(mm)', 'EDA_X(mm)', 'EDA_Y(mm)', 'Note'])
    for r in rows:
        note = []
        if r['ref'] in ('JP1', 'JP2'):
            note.append('DNP（本轮不贴；XH2.54 直插高 7mm，本体侵入 FPC 弯折带，不贴故可接受。Lead m00474 决定）')
        if r['ref'] == 'FPC1':
            note.append('rev6 新增 LCD FPC 座 HC-FPC-0.5-8P-FH20，rot90 使插入口朝 −x')
        elif r['ref'] in ('Q3', 'R21', 'C29', 'C30', 'C31'):
            note.append('rev6 新增（背面就近 FPC 座）')
        if r['ref'] in rev5:
            ox, oy, orot, olayer = rev5[r['ref']]
            dxy = math.hypot(r['x'] - ox, r['y'] - oy)
            if dxy > 0.005 or orot != r['rot'] or olayer != r['layer']:
                note.append('rev6 迁位：rev5 board(%s,%s) → (%s,%s)，Δ=%.2fmm' % (fmt(ox, 2), fmt(oy, 2), fmt(r['x'], 2), fmt(r['y'], 2), dxy))
        if r['ref'] == 'C12':
            note[-1] = note[-1] + '（微移，消 FPC1 pad8 焊盘净距 0.19→0.49mm）'
        w.writerow([r['ref'], r['part'] or r['fp'], r['lcsc'], 'F' if r['layer'] == 1 else 'B', r['rot'],
                    fmt(r['x'] + 30), fmt(r['y'] + 20), fmt(r['x']), fmt(r['y']),
                    fmt(r['x'] + 27.5), fmt(17.5 - r['y']), '；'.join(note)])
print('csv', csv_path)

# ---------- keepout self-check ----------
def inter(b1, b2):
    return not (b1[2] <= b2[0] or b2[2] <= b1[0] or b1[3] <= b2[1] or b2[3] <= b1[1])

KEEPOUT_BODY = (20.0, 2.5, 26.4, 11.9)     # FPC 座本体 keepout (board)
BEND_BAND    = (14.5, 2.0, 20.0, 12.0)     # FPC 插入/弯折净空带（正面只禁 ≥3.0mm 高件）
BATT_BACK    = (-22.0, -15.0, 18.0, 15.0)  # 电池在背面的投影（背面 Z 净空仅 0.3mm，禁放件）
LCD_REGION   = (-17.25, 1.5, 17.25, 17.5)  # 屏窗投影（正面只放 ≤1.6mm 矮件）
BOARD        = (-27.5, -17.5, 27.5, 17.5)

fpc_body_region_hits = [r for r in rows if r['ref'] != 'FPC1' and r['layer'] == 1 and inter(r['bb'], KEEPOUT_BODY)]
bend_high = [r for r in rows if r['layer'] == 1 and inter(r['bb'], BEND_BAND) and r['h'] >= 3.0]
batt_high = [r for r in rows if r['layer'] == 2 and inter(r['bb'], BATT_BACK)]
lcd_high  = [r for r in rows if r['layer'] == 1 and inter(r['bb'], LCD_REGION) and r['h'] > 1.6]
out_body  = [r for r in rows if not (r['bb'][0] >= BOARD[0] and r['bb'][2] <= BOARD[2] and r['bb'][1] >= BOARD[1] and r['bb'][3] <= BOARD[3])]

print('FPC body region hits:', [(r['ref'], r['h']) for r in fpc_body_region_hits])
print('bend band >=3mm:', [(r['ref'], r['h']) for r in bend_high])
print('back parts in battery projection:', [(r['ref'], r['h']) for r in batt_high])
print('LCD region >1.6mm:', [(r['ref'], r['h']) for r in lcd_high])
print('body outside board:', [r['ref'] for r in out_body])

# ---------- FPC pad table ----------
fpgeo = p15['FPC1']['geo']
fpads = []
for p in fpgeo['pads']:
    wx, wy = pad_world(p['x'], p['y'], fpc['rot'], fpc['layer'], fpc['x'], fpc['y'])
    fpads.append(dict(n=str(p['n']), x=wx, y=wy, w=p['w'], h=p['h'], r=rot_after if False else p.get('r', 0)))
fpads.sort(key=lambda p: (len(p['n']), p['n']))
FPC_NETS = {'1': 'LCD_LEDP', '2': 'GND', '3': 'LCD_RST', '4': 'LCD_DC', '5': 'LCD_MOSI',
            '6': 'LCD_SCK', '7': '3V3', '8': 'LCD_CS', '9': 'GND(机械屏蔽)', '10': 'GND(机械屏蔽)'}

json.dump(dict(rows=rows[:0]), open(BASE + r'\w\_tmp.json', 'w'))
print('fpc pads:')
for p in fpads:
    print(' ', p['n'], round(p['x'], 3), round(p['y'], 3), p['w'], p['h'])

open(BASE + r'\w\gen_state.json', 'w', encoding='utf-8').write(json.dumps(
    dict(rows=[{k: (v if k != 'geo' else None) for k, v in r.items()} for r in rows],
         fpads=fpads,
         checks=dict(fpc_body=[r['ref'] for r in fpc_body_region_hits], bend=[r['ref'] for r in bend_high],
                     batt=[r['ref'] for r in batt_high], lcd=[r['ref'] for r in lcd_high],
                     out=[r['ref'] for r in out_body])), ensure_ascii=False, indent=1))
print('state saved')

