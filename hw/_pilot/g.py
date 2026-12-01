import json, sys

def load(p):
    b = open(p, 'rb').read()
    if b[:2] in (b'\xff\xfe', b'\xfe\xff'):
        return json.loads(b.decode('utf-16'))
    return json.loads(b.decode('utf-8-sig'))

g = load(sys.argv[1])
r = g.get('result', g)
print("keys:", list(r.keys()))
for k, v in r.items():
    print(k, type(v).__name__, len(v) if hasattr(v, '__len__') else v)
