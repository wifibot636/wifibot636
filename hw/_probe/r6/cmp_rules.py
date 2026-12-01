# -*- coding: utf-8 -*-
import json, sys, hashlib
sys.stdout.reconfigure(encoding='utf-8')
base = r'E:\6_harness\car-edc\hw\_probe\r6'
p6 = json.load(open(base + r'\p6_out.json', encoding='utf-8-sig'))['value']
print('p6 value keys', list(p6.keys()))
old = p6.get('_rulesJson')
print('old rules type', type(old), len(old) if old else None)
cur = json.load(open(base + r'\p17_out.json', encoding='utf-8-sig'))['value']['rules']
print('same rules?', old == cur if old else 'n/a')
if old and old != cur:
    a = json.loads(old); b = json.loads(cur)
    print('old name', a.get('name'), 'cur name', b.get('name'))
    # deep diff summary
    def walk(x, y, path=''):
        if type(x) != type(y):
            print('TYPE DIFF', path, type(x), type(y)); return
        if isinstance(x, dict):
            for k in set(x) | set(y):
                if k not in x: print('ONLY NEW', path + '/' + str(k))
                elif k not in y: print('ONLY OLD', path + '/' + str(k))
                else: walk(x[k], y[k], path + '/' + str(k))
        elif isinstance(x, list):
            if len(x) != len(y): print('LEN DIFF', path, len(x), len(y))
            else:
                for i, (p, q) in enumerate(zip(x, y)): walk(p, q, path + '/%d' % i)
        else:
            if x != y: print('VAL DIFF', path, repr(x), '->', repr(y))
    walk(a, b)
print()
d = json.load(open(base + r'\p16_out.json', encoding='utf-8-sig'))['value']
flat = []
def walk(a):
    if not a: return
    if isinstance(a, list):
        for x in a: walk(x)
    elif isinstance(a, dict): flat.append(a)
walk(d['drcRaw'] if isinstance(d.get('drcRaw'), list) else json.loads(d['drcRaw']))
print('p16 flat groups', len(flat))
for g in flat:
    print({k: g[k] for k in g if k not in ('violations',)})
    vs = g.get('violations') or []
    print('  violations', len(vs))
    from collections import Counter
    c = Counter()
    for v in vs:
        c[(v.get('ruleName'), v.get('errorType'), v.get('obj1Type'), v.get('obj2Type'))] += 1
    for k, n in c.most_common(20): print('   ', k, n)
