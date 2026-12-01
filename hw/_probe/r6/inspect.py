# -*- coding: utf-8 -*-
import json, sys
sys.stdout.reconfigure(encoding='utf-8')
base = r'E:\6_harness\car-edc\hw\_probe\r6'
def load(n):
    return json.load(open(base + '\\' + n, encoding='utf-8-sig'))
for n in ['p7_out.json', 'p8_out.json', 'p12_rows.json', 'p13_pads.json', 'p5_out.json']:
    d = load(n)
    print('####', n, 'type', type(d).__name__)
    if isinstance(d, dict):
        print('  keys:', list(d.keys())[:20])
        for k in list(d.keys())[:3]:
            v = d[k]
            print('  ', k, type(v).__name__, (len(v) if hasattr(v, '__len__') else ''))
    elif isinstance(d, list):
        print('  len', len(d))
        print('  first:', json.dumps(d[0], ensure_ascii=False)[:800])
