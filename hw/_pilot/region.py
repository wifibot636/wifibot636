import json, sys

def load(p):
    b = open(p, 'rb').read()
    if b[:2] in (b'\xff\xfe', b'\xfe\xff'):
        return json.loads(b.decode('utf-16'))
    return json.loads(b.decode('utf-8-sig'))

g = load(sys.argv[1])
r = g.get('result', g)
x0,x1,y0,y1 = [float(v) for v in sys.argv[2:6]]
print("--- parts in window ---")
for c in r['components']:
    b = c['bbox']
    if b['maxX'] >= x0 and b['minX'] <= x1 and b['maxY'] >= y0 and b['minY'] <= y1:
        print(f"{c['designator']:5s} bbox=({b['minX']},{b['minY']})-({b['maxX']},{b['maxY']})")
print("--- wires in window ---")
for w in r['wires']:
    pts = w.get('points') or w.get('path') or []
    if not pts: 
        print('wire keys', list(w.keys())); break
    xs=[p[0] for p in pts]; ys=[p[1] for p in pts]
    if max(xs)>=x0 and min(xs)<=x1 and max(ys)>=y0 and min(ys)<=y1:
        print(w.get('id'), pts, 'net=', w.get('net'))
print("--- SW8 pins ---")
for c in r['components']:
    if c['designator'] in ('SW8','JP2','R6'):
        for p in c['pins']:
            print(c['designator'], p['pinNumber'], p['pinName'], p['x'], p['y'], 'rot', p['rotation'])
