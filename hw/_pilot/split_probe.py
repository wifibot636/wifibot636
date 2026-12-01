import json, re, collections

d = json.load(open(r'E:\6_harness\car-edc\hw\_pilot\tidy-conn-final.json', encoding='utf-8-sig'))
g = {
    'POWER': "U2 U3 U5 U6 Q1 Q2 D6 SW1 R3 R13 R14 R15 R19 R20 C1 C2 C3 C19 C20 C21 C22 C26 C28".split(),
    'USB': "J1 R4 R5 R11 R12 R17 R18 D1 D2 C27".split(),
    'BATT': "J2 R1 R2 C6".split(),
}
by = {c['ref']: c for c in d['components']}
for k, refs in g.items():
    xs = []; ys = []; xe = []; ye = []
    for r in refs:
        b = by[r]['placement']['bbox']
        xs.append(b['minX']); ys.append(b['minY']); xe.append(b['maxX']); ye.append(b['maxY'])
    print(k, len(refs), 'bbox', round(min(xs)), round(min(ys)), '->', round(max(xe)), round(max(ye)))
    print('   parts:', {r: (round(by[r]['placement']['x']), round(by[r]['placement']['y'])) for r in refs})

p2 = set(sum(g.values(), []))
xs = []; ys = []; xe = []; ye = []
for c in d['components']:
    if c['ref'] in p2:
        continue
    b = c['placement']['bbox']
    xs.append(b['minX']); ys.append(b['minY']); xe.append(b['maxX']); ye.append(b['maxY'])
print('P1 union', round(min(xs)), round(min(ys)), '->', round(max(xe)), round(max(ye)), 'parts', len([c for c in d['components'] if c['ref'] not in p2]))
print('nets', len(d['nets']), 'conns', len(d['connections']), 'components', len(d['components']))

s = open(r'E:\6_harness\car-edc\hw\_pilot\precheck.json', encoding='utf-8').read()
m = re.search(r'\{.*\}', s, re.S)
try:
    pc = json.loads(m.group(0))
    print('precheck top keys', list(pc.keys()), list(pc.get('result', {}).keys())[:20])
    res = pc.get('result', pc)
    for k, v in res.items():
        if isinstance(v, list):
            print(' list field', k, len(v), json.dumps(v[0], ensure_ascii=False)[:300] if v else '')
except Exception as e:
    print('parse fail', e)
