# -*- coding: utf-8 -*-
"""交叉核对：我的 IR 重建 vs Lead 的 PM-BASELINE-SCH.json"""
import json, re, sys, io, collections
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
P = r"E:\6_harness\car-edc\hw\_pilot"
sc = json.load(open(r"E:\6_harness\_tools\easyeda-build\sch-now.json", encoding='utf-8'))
ref = {c['id']: c['ref'] for c in sc['components']}
netname = {n['id']: n['name'] for n in sc['nets']}
mine = collections.defaultdict(set)
for cn in sc['connections']:
    mine[netname[cn['netId']]].add(cn['componentId'] + '.' + cn['pinNumber'])

base = json.load(open(P + r"\PM-BASELINE-SCH.json", encoding='utf-8'))
bn = {}
for net, arr in base['nets'].items():
    s = set()
    for item in arr:
        m = re.match(r"([A-Za-z0-9_]+)\.(\S+?)(\(.*\))?$", item)
        s.add(m.group(1) + '.' + m.group(2))
    bn[net] = s

print("mine nets", len(mine), "base nets", len(bn))
print("mine conns", sum(len(v) for v in mine.values()), "base conns", sum(len(v) for v in bn.values()))
print("nets diff:", set(mine) ^ set(bn))
bad = 0
for n in sorted(set(mine) & set(bn)):
    if mine[n] != bn[n]:
        bad += 1
        print("DIFF", n, "mine-only", sorted(mine[n] - bn[n]), "base-only", sorted(bn[n] - mine[n]))
print("nets with pin-set difference:", bad)
print("base extra keys:", [k for k in base if k not in ('components', 'nets')])
for k in base:
    if k not in ('components', 'nets'):
        v = base[k]
        print(k, type(v).__name__, (len(v) if hasattr(v, '__len__') else v))
