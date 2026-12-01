import json, sys

def load(p):
    b = open(p, 'rb').read()
    if b[:2] in (b'\xff\xfe', b'\xfe\xff'):
        return json.loads(b.decode('utf-16'))
    return json.loads(b.decode('utf-8-sig'))

g = load('geom-before.json'); r = g.get('result', g)
obs = []
for c in r['components']:
    b = c['bbox']; obs.append((b['minX'], b['minY'], b['maxX'], b['maxY'], c['designator']))
for w in r['wires']:
    obs.append((min(w['x0'], w['x1']), min(w['y0'], w['y1']), max(w['x0'], w['x1']), max(w['y0'], w['y1']), 'wire'))

def free(x0, y0, x1, y1, pad):
    for a, b, c, d, n in obs:
        if a - pad < x1 and c + pad > x0 and b - pad < y1 and d + pad > y0:
            return False
    return True

# candidate rows: 3 slots of 60 wide each at same y, spaced 65; total width 60+65*2+? 
best = []
for y in range(210, 760, 5):
    for x in range(20, 900, 5):
        ok = True
        for i in range(3):
            sx = x + i * 70
            if not free(sx, y - 8, sx + 50, y + 8, 6):
                ok = False; break
        if ok:
            cx = x + 70 + 25
            dist = ((cx - 130) ** 2 + (y - 275) ** 2) ** 0.5
            best.append((dist, x, y))
best.sort()
for d, x, y in best[:12]:
    print(f"dist={d:.0f} x={x} y={y} slots={[x, x+70, x+140]}")
