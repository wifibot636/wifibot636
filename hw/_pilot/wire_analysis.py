import json, re, collections

s = open(r'E:\6_harness\car-edc\hw\_pilot\geom-now.json', encoding='utf-8').read()
d = json.loads(re.search(r'\{.*\}', s, re.S).group(0))
r = d.get('result', d)
comps = r['components']; wires = r['wires']

P2 = set('U2 U3 U5 U6 Q1 Q2 D6 SW1 R3 R13 R14 R15 R19 R20 C1 C2 C3 C19 C20 C21 C22 C26 C28 J1 R4 R5 R11 R12 R17 R18 D1 D2 C27 J2 R1 R2 C6'.split())
blocks = {
 'POWER': 'U2 U3 U5 U6 Q1 Q2 D6 SW1 R3 R13 R14 R15 R19 R20 C1 C2 C3 C19 C20 C21 C22 C26 C28'.split(),
 'USB':   'J1 R4 R5 R11 R12 R17 R18 D1 D2 C27'.split(),
 'BATT':  'J2 R1 R2 C6'.split(),
}
byref = {c['designator']: c for c in comps}
print('comps', len(comps), 'wires', len(wires), 'wiresAvailable', r.get('wiresAvailable'), 'scope', r.get('scope'))

# pin point -> designator
pin_at = collections.defaultdict(list)
for c in comps:
    for p in c['pins']:
        pin_at[(p['x'], p['y'])].append((c['designator'], p['pinNumber'], p.get('net')))

def bbox_of(refs):
    xs=[];ys=[]
    for ref in refs:
        b=byref[ref]['bbox']; xs+= [b['minX'],b['maxX']]; ys+=[b['minY'],b['maxY']]
    return min(xs),min(ys),max(xs),max(ys)

# wire attachment analysis
both_pins=0; one_pin=0; none=0
wire_parts=collections.defaultdict(set)
for w in wires:
    a=pin_at.get((w['x0'],w['y0']),[]); b=pin_at.get((w['x1'],w['y1']),[])
    n=(1 if a else 0)+(1 if b else 0)
    if n==2: both_pins+=1
    elif n==1: one_pin+=1
    else: none+=1
    for lst in (a,b):
        for ref,_,_ in lst: wire_parts[ref].add(w['primitiveId'])
print(f'wires: both-endpoints-on-pins={both_pins} one-endpoint={one_pin} no-pin={none}')
print('parts with no wire attached:', [c["designator"] for c in comps if c["designator"] not in wire_parts])

for name, refs in blocks.items():
    x0,y0,x1,y1=bbox_of(refs)
    # footprint incl. wires touching these parts
    ids=set()
    for ref in refs: ids |= wire_parts[ref]
    wx=[];wy=[]
    for w in wires:
        if w['primitiveId'] in ids:
            wx+=[w['x0'],w['x1']]; wy+=[w['y0'],w['y1']]
    fx0,fy0 = min([x0]+wx), min([y0]+wy); fx1,fy1=max([x1]+wx), max([y1]+wy)
    print(f'{name}: n={len(refs)} parts_bbox=({x0},{y0})-({x1},{y1}) {x1-x0}x{y1-y0} | footprint=({fx0},{fy0})-({fx1},{fy1}) {fx1-fx0}x{fy1-fy0} wires={len(ids)}')
    # how many of its wires connect to a pin of another part?
    ext=0
    for w in wires:
        if w['primitiveId'] not in ids: continue
        pts=pin_at.get((w['x0'],w['y0']),[])+pin_at.get((w['x1'],w['y1']),[])
        if any(ref2 not in refs for ref2,_,_ in pts): ext+=1
    print(f'   wires whose far endpoint is a pin of ANOTHER part (inter-part): {ext}')
    # flags? count wire ends not on pins
print('\nP2 parts:', len(P2), 'P1 parts:', len(comps)-len(P2))
