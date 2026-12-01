import json
from jload import L

a = L('layout-before.json')
b = L('tidy-conn-b.json')


def pinmap(r):
    names = {n['id']: n['name'] for n in r['nets']}
    m = {}
    for c in r['connections']:
        nm = names.get(c.get('netId'), c.get('netId'))
        m.setdefault(nm, set()).add((c['componentId'], c['pinNumber']))
    return m


pa, pb = pinmap(a), pinmap(b)
tot = 0
print('nets only in before:', sorted(set(pa) - set(pb)))
print('nets only in after :', sorted(set(pb) - set(pa)))
for n in sorted(set(pa) | set(pb)):
    x, y = pa.get(n, set()), pb.get(n, set())
    if x != y:
        tot += len(x ^ y)
        print('NET %-16s lost=%s added=%s' % (n, sorted(x - y), sorted(y - x)))
print('symdiff total', tot)
print('before conns', sum(len(v) for v in pa.values()), 'after', sum(len(v) for v in pb.values()))
