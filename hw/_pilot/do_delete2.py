import json, re, subprocess, os, sys
PROJ = ['--project', 'car-edc-hw-v1']
PILOT = r'E:\6_harness\car-edc\hw\_pilot'

def run(args):
    p = subprocess.run(['easyeda'] + PROJ + args, capture_output=True, text=True,
                       encoding='utf-8', errors='replace')
    return p.returncode, (p.stdout or '') + (p.stderr or '')

def conn():
    rc, out = run(['--doc', 'P13', 'sch', 'connectivity'])
    m = re.search(r'\{.*\}', out, re.S)
    if not m: return None, out
    d = json.loads(m.group(0)); r = d.get('result', d)
    return (len(r['components']), len(r['nets']), len(r['connections'])), out

g = json.loads(re.search(r'\{.*\}', open(os.path.join(PILOT, 'geom-now.json'), encoding='utf-8').read(), re.S).group(0))
g = g.get('result', g)
pid = {c['designator']: c['primitiveId'] for c in g['components']}

for batch in (['U6', 'D1', 'D2'], ['R4', 'R5']):
    ids = ','.join(pid[x] for x in batch)
    rc, out = run(['--doc', 'P13', 'sch', 'prim-delete', '--ids', ids])
    print(f'delete {batch} rc={rc} ok={"\"ok\": true" in out}', flush=True)
    if rc != 0 or '"ok": true' not in out:
        print(out[:800]); sys.exit(2)
    rc, out = run(['--doc', 'P13', 'sch', 'save'])
    pr = 'saved' in out
    rc, out2 = run(['doc', 'reload', '--doc', 'P13'])
    c, raw = conn()
    print(f'   save={pr} reload_ok={"reloaded" in out2} conn={c}', flush=True)
