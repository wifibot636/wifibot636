import json, re, subprocess, sys, os

PROJ = ['--project', 'car-edc-hw-v1']
PILOT = r'E:\6_harness\car-edc\hw\_pilot'

def run(args, expect_json=True):
    p = subprocess.run(['easyeda'] + PROJ + args, capture_output=True, text=True,
                       encoding='utf-8', errors='replace')
    out = (p.stdout or '') + '\n' + (p.stderr or '')
    return p.returncode, out

def conn(doc='P13'):
    rc, out = run(['--doc', doc, 'sch', 'connectivity'])
    m = re.search(r'\{.*\}', out, re.S)
    if not m:
        return None, out
    d = json.loads(m.group(0)); r = d.get('result', d)
    return (len(r['components']), len(r['nets']), len(r['connections'])), out

g = json.loads(re.search(r'\{.*\}', open(os.path.join(PILOT, 'geom-now.json'), encoding='utf-8').read(), re.S).group(0))
g = g.get('result', g)
pid = {c['designator']: c['primitiveId'] for c in g['components']}

BATCHES = [
    ['U2', 'U3', 'U5', 'Q1', 'Q2', 'D6', 'SW1', 'J2'],
    ['R1', 'R2', 'R3', 'R13', 'R14', 'R15', 'R19', 'R20'],
    ['C1', 'C2', 'C3', 'C6', 'C19', 'C20', 'C21', 'C22'],
    ['C26', 'C28', 'C13', 'C14', 'C17', 'C18', 'C29', 'C30'],
]
missing = [x for b in BATCHES for x in b if x not in pid]
print('missing prim ids:', missing, flush=True)
if missing: sys.exit(1)

for i, b in enumerate(BATCHES, 1):
    ids = ','.join(pid[x] for x in b)
    rc, out = run(['--doc', 'P13', 'sch', 'prim-delete', '--ids', ids])
    ok = '"ok": true' in out or '"deleted"' in out
    print(f'--- batch {i} {b} rc={rc} ok={ok}', flush=True)
    if rc != 0 or not ok:
        print(out[:1500]); sys.exit(2)
    rc2, out2 = run(['--doc', 'P13', 'sch', 'save'])
    print('   save:', 'saved' in out2, flush=True)
    rc3, out3 = run(['doc', 'reload', '--doc', 'P13'])
    print('   reload rc', rc3, out3.strip().splitlines()[-1][:120] if out3.strip() else '', flush=True)
    c, _ = conn()
    print('   connectivity', c, flush=True)
