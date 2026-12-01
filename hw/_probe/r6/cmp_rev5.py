# -*- coding: utf-8 -*-
import json, csv, sys, io
sys.stdout.reconfigure(encoding='utf-8')
base = r'E:\6_harness\car-edc\hw\_probe\r6'
csvp = r'E:\6_harness\car-edc\hw\car-edc-hw-v1\exports\car-edc-hw-v1_layout-v0.3g-rev5.csv'
raw = open(csvp, encoding='utf-8-sig').read()
rows = list(csv.DictReader(io.StringIO(raw)))
print('csv rows', len(rows), 'fields', rows[0].keys())
rev5 = {r['Ref'].strip(): r for r in rows}
j = json.load(open(base + r'\p14_out.json', encoding='utf-8-sig'))
after = {p['r']: p for p in j['value']['after']}
print('after', len(after))
print('missing from pcb:', sorted(set(rev5) - set(after)))
print('extra on pcb   :', sorted(set(after) - set(rev5)))
print('--- moved parts (delta > 0.01 mm or rot/layer change) ---')
for d in sorted(set(rev5) & set(after)):
    r = rev5[d]; a = after[d]
    try:
        x1 = float(r['Board_X(mm)']); y1 = float(r['Board_Y(mm)']); rot1 = int(float(r['Rot'])); side = r['Side']
    except Exception as e:
        print('csvparse', d, e); continue
    dx = a['x'] - x1; dy = a['y'] - y1
    lay = 1 if side.upper().startswith('F') else 2
    if abs(dx) > 0.011 or abs(dy) > 0.011 or a['rot'] % 360 != rot1 % 360 or a['layer'] != lay:
        print('%-5s csv(%8.3f,%8.3f) rot%3d L%d  ->  now(%8.3f,%8.3f) rot%3d L%d   d=(%+.2f,%+.2f)' % (
            d, x1, y1, rot1, lay, a['x'], a['y'], a['rot'], a['layer'], dx, dy))
print()
print('--- new parts (not in rev5 csv) ---')
for d in sorted(set(after) - set(rev5)):
    a = after[d]; print('%-5s (%8.3f,%8.3f) rot%3d L%d %s' % (d, a['x'], a['y'], a['rot'], a['layer'], a['fp']))

