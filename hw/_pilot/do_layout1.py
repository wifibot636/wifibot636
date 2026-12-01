import json, re, subprocess, os, sys
PROJ = ['--project', 'car-edc-hw-v1']
PILOT = r'E:\6_harness\car-edc\hw\_pilot'

def run(args):
    p = subprocess.run(['easyeda'] + PROJ + args, capture_output=True, text=True,
                       encoding='utf-8', errors='replace')
    return p.returncode, (p.stdout or '') + (p.stderr or '')

# current top-left bbox (minX, minY) from geom2.json -> target (left, bottom?) we move by bbox min
g = json.loads(re.search(r'\{.*\}', open(os.path.join(PILOT, 'geom2.json'), encoding='utf-8').read(), re.S).group(0))
g = g.get('result', g)
cur = {c['designator']: (c['bbox']['minX'], c['bbox']['minY']) for c in g['components']}

# target bbox minX/minY
T = {
 'J1': (60, 700), 'R17': (160, 770), 'R18': (160, 740), 'C27': (160, 710), 'J3': (240, 740),
 'U1': (520, 330), 'C10': (450, 620), 'C11': (450, 570), 'C12': (450, 520),
 'C4': (700, 620), 'C5': (700, 570), 'C9': (700, 520), 'C7': (450, 450),
 'Y1': (470, 280), 'C15': (520, 250), 'C16': (570, 250), 'JP1': (630, 280), 'R7': (690, 250),
}
fails = []
for ref, (tx, ty) in T.items():
    cx, cy = cur[ref]
    dx, dy = round(tx - cx), round(ty - cy)
    if dx == 0 and dy == 0: continue
    rc, out = run(['--doc','P13','sch','group','create','--members',ref,'--name','m_'+ref,'--if-absent'])
    if '"ok": true' not in out and 'created' not in out.lower():
        print(f'  group {ref} warn: {out[:120]}', flush=True)
    rc, out = run(['--doc','P13','sch','group-move','--group','m_'+ref,'--dx',str(dx),'--dy',str(dy)])
    ok = '"ok": true' in out
    print(f'{ref:5s} d=({dx:+5d},{dy:+5d}) ok={ok}', flush=True)
    if not ok:
        fails.append((ref, out[:300]))
print('FAILS:', len(fails), flush=True)
for f in fails: print(f[0], f[1], flush=True)
rc, out = run(['--doc','P13','sch','save']); print('save:', 'saved' in out, flush=True)
rc, out = run(['doc','reload','--doc','P13']); print('reload:', 'reloaded' in out, flush=True)
rc, out = run(['--doc','P13','sch','connectivity'])
d = json.loads(re.search(r'\{.*\}', out, re.S).group(0)); r = d.get('result', d)
print('CONN', len(r['components']), len(r['nets']), len(r['connections']), flush=True)
