import json
from jload import L

a = L('layout-before.json')
b = L('tidy-conn-b.json')
print('keys conn:', json.dumps(a['connections'][0], ensure_ascii=False))
print('keys net :', json.dumps(a['nets'][0], ensure_ascii=False))
print('conns', len(a['connections']), len(b['connections']), 'nets', len(a['nets']), len(b['nets']))


def pinmap(r):
    """net -> set of (designator, pinNumber) built from connections"""
    m = {}
    for c in r['connections']:
        m.setdefault(c['net'], set()).add((c['designator'], c['pin']))
    return m


pa, pb = pinmap(a), pinmap(b)
print('\nnets only in before:', sorted(set(pa) - set(pb)))
print('nets only in after :', sorted(set(pb) - set(pa)))
for n in sorted(set(pa) | set(pb)):
    x, y = pa.get(n, set()), pb.get(n, set())
    if x != y:
        print('\nNET', n)
        print('  lost:', sorted(x - y))
        print('  added:', sorted(y - x))
