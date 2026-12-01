import json, io, sys

def loadjson(path):
    txt = io.open(path, 'r', encoding='utf-8-sig', errors='replace').read()
    i = txt.find('{')
    d = json.loads(txt[i:])
    return d.get('result', d)

r = loadjson('destagger-apply.json')
print(json.dumps({k: r.get(k) for k in ('applied', 'rounds', 'overlapsBefore', 'overlapsAfter', 'converged', 'rolledBack')}, ensure_ascii=False))
print('plan moves:', len((r.get('plan') or {}).get('moves') or []))
for m in ((r.get('plan') or {}).get('moves') or []):
    print(' ', m.get('flagId'), m.get('net'), m.get('fromDir'), m.get('fromOffset'), '->', m.get('toDir'), m.get('toOffset'))
print('after:', json.dumps(r.get('after'), ensure_ascii=False))
