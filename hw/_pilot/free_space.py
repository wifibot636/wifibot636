import json, re, collections
s = open(r'E:\6_harness\car-edc\hw\_pilot\geom-now.json', encoding='utf-8').read()
d = json.loads(re.search(r'\{.*\}', s, re.S).group(0)); r = d.get('result', d)
comps = r['components']; wires = r['wires']
P2 = set('U2 U3 U5 U6 Q1 Q2 D6 SW1 R3 R13 R14 R15 R19 R20 C1 C2 C3 C19 C20 C21 C22 C26 C28 J1 R4 R5 R11 R12 R17 R18 D1 D2 C27 J2 R1 R2 C6'.split())
pin_ids = collections.defaultdict(set)
for w in wires:
    for (x,y) in ((w['x0'],w['y0']),(w['x1'],w['y1'])):
        for c in comps:
            for p in c['pins']:
                if abs(p['x']-x)<0.6 and abs(p['y']-y)<0.6:
                    pin_ids[c['designator']].add(w['primitiveId'])

def footprint(refs):
    ids=set()
    for ref in refs: ids |= pin_ids[ref]
    pts=[]
    for c in comps:
        if c['designator'] in refs:
            b=c['bbox']; pts += [(b['minX'],b['minY']),(b['maxX'],b['maxY'])]
    for w in wires:
        if w['primitiveId'] in ids: pts += [(w['x0'],w['y0']),(w['x1'],w['y1'])]
    xs=[p[0] for p in pts]; ys=[p[1] for p in pts]
    return min(xs),min(ys),max(xs),max(ys)

# mark occupancy by P1 footprints
grid = 10
W,H = 1170,825
occ = [[False]*(W//grid+1) for _ in range(H//grid+1)]
P1 = [c['designator'] for c in comps if c['designator'] not in P2]
for ref in P1:
    x0,y0,x1,y1 = footprint([ref])
    for gy in range(max(0,int(y0//grid)-3), min(len(occ), int(y1//grid)+4)):
        for gx in range(max(0,int(x0//grid)-3), min(len(occ[0]), int(x1//grid)+4)):
            occ[gy][gx]=True
# exclude title block
for gy in range(0, 21):
    for gx in range(46, 118):
        if gy<len(occ) and gx<len(occ[0]): occ[gy][gx]=True

def largest_free():
    best=(0,0,0,0)
    rows=len(occ); cols=len(occ[0])
    heights=[0]*cols
    for y in range(rows):
        for x in range(cols):
            heights[x] = heights[x]+1 if not occ[y][x] else 0
        stack=[]
        for x in range(cols+1):
            h = heights[x] if x<cols else 0
            start=x
            while stack and stack[-1][1] >= h:
                sx,sh = stack.pop()
                area = sh*(x-sx)
                if area> best[0]*best[1]*grid*grid or (best[3]-best[1])*0+area > (best[2]-best[0])*(best[3]-best[1]):
                    if area > (best[2]-best[0])*(best[3]-best[1]):
                        best=(sx*grid, (y-sh+1)*grid, x*grid, (y+1)*grid)
                start=sx
            stack.append((start,h))
    return best
bx0,by0,bx1,by1 = largest_free()
print(f'largest free rect: ({bx0},{by0})-({bx1},{by1}) = {bx1-bx0}x{by1-by0}')
free_cells = sum(1 for row in occ for c in row if not c)
print('free cells', free_cells, 'area', free_cells*grid*grid)
for name, refs in [('POWER',sorted(set('U2 U3 U5 U6 Q1 Q2 D6 SW1 R3 R13 R14 R15 R19 R20 C1 C2 C3 C19 C20 C21 C22 C26 C28'.split()))),
                   ('USB',sorted(set('J1 R4 R5 R11 R12 R17 R18 D1 D2 C27'.split()))),
                   ('BATT',sorted(set('J2 R1 R2 C6'.split())))]:
    x0,y0,x1,y1=footprint(refs); print(name,'current footprint',x1-x0,'x',y1-y0)
