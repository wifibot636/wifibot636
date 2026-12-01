import json

d = json.load(open(r'E:\6_harness\car-edc\hw\_pilot\tidy-conn-final.json', encoding='utf-8-sig'))
p2 = set("U2 U3 U5 U6 Q1 Q2 D6 SW1 R3 R13 R14 R15 R19 R20 C1 C2 C3 C19 C20 C21 C22 C26 C28 J1 R4 R5 R11 R12 R17 R18 D1 D2 C27 J2 R1 R2 C6".split())
by = {c['ref']: c for c in d['components']}
p2ids = {by[r]['id'] for r in p2}
conns = d['connections']
c2 = [c for c in conns if c['componentId'] in p2ids]
print('p2 parts', len(p2), 'p2 connections', len(c2), 'p1 connections', len(conns) - len(c2))
nets = {n['id']: n['name'] for n in d['nets']}
cross = {}
for c in conns:
    cross.setdefault(c['netId'], set()).add(c['componentId'] in p2ids)
mixed = [nets[k] for k, v in cross.items() if len(v) > 1]
print('nets spanning both pages:', len(mixed), mixed)
# NC pins
nc = []
for c in d['components']:
    if c['ref'] in p2:
        for p in c.get('pins', []):
            if p.get('noConnected'):
                nc.append((c['ref'], p['number']))
print('NC pins on p2 parts:', nc)
# nets per part count
print('sample conn', json.dumps(c2[0], ensure_ascii=False))
