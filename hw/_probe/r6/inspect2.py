# -*- coding: utf-8 -*-
import json, sys
sys.stdout.reconfigure(encoding='utf-8')
base = r'E:\6_harness\car-edc\hw\_probe\r6'
def load(n):
    return json.load(open(base + '\\' + n, encoding='utf-8-sig'))
d = load('p7_out.json')
print('p7 value keys:', list(d['value'].keys()))
for k, v in d['value'].items():
    print(' ', k, type(v).__name__, (len(v) if hasattr(v, '__len__') else ''))
    print('  sample:', json.dumps(v if not isinstance(v, list) else v[:2], ensure_ascii=False)[:1200])
print()
d = load('p8_out.json')
print('p8 value keys:', list(d['value'].keys()))
for k, v in d['value'].items():
    print(' ', k, type(v).__name__, (len(v) if hasattr(v, '__len__') else ''))
    s = json.dumps(v, ensure_ascii=False)
    print('  sample:', s[:1200])
