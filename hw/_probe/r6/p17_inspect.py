# -*- coding: utf-8 -*-
import json, sys
sys.stdout.reconfigure(encoding='utf-8')
base = r'E:\6_harness\car-edc\hw\_probe\r6'
cur = json.load(open(base + r'\p17_out.json', encoding='utf-8-sig'))['value']
print('keys', list(cur.keys()))
print('drcCounts', cur.get('drcCounts'))
rules = json.loads(cur['rules'])
print('rules top keys', list(rules.keys()))
cfg = rules.get('config', {})
print('config keys', list(cfg.keys()))
sp = cfg.get('Spacing', {})
print('Spacing keys', list(sp.keys()))
ss = sp.get('Safe Spacing', {})
print('Safe Spacing keys', list(ss.keys())[:20])
import io
def dump(depth=0, prefix=''):
    pass
# print copperThickness1oz table
for k, v in ss.items():
    print('== rule', k, 'keys', list(v.keys()) if isinstance(v, dict) else type(v))
    if isinstance(v, dict):
        print(json.dumps(v, ensure_ascii=False)[:3000])
