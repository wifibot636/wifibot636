import json, io

def L(p):
    t = io.open(p, 'r', encoding='utf-8-sig', errors='replace').read()
    i = t.find('{')
    d = json.loads(t[i:])
    return d.get('result', d)

a = L('layout-before.json')
b = L('tidy-conn-b.json')

def pinsets(r):
    nets = {}
    for n in r['nets']:
        name = n.get('name') or n.get('net') or n.get('netName')
        nets[name] = set()
    for c in r['connections']:
        # figure out shape
        pass
    return nets

print('keys conn obj:', json.dumps(a['connections'][0], ensure_ascii=False))
print('keys net obj :', json.dumps(a['nets'][0], ensure_ascii=False))
print('conns', len(a['connections']), len(b['connections']))
