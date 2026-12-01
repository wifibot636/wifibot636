import json, sys

def load(p):
    b = open(p, 'rb').read()
    if b[:2] in (b'\xff\xfe', b'\xfe\xff'):
        return json.loads(b.decode('utf-16'))
    return json.loads(b.decode('utf-8-sig'))

g = load(sys.argv[1])
r = g.get('result', g)
for c in r['components']:
    if c.get('ref') in ('SW8','JP2','R6','R7','R8','U1','U6','U4'):
        print(json.dumps(c, ensure_ascii=False)[:1500])
        print()
