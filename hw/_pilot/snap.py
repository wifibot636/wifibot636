import json, sys

def load(p):
    b = open(p, 'rb').read()
    if b[:2] in (b'\xff\xfe', b'\xfe\xff'):
        return json.loads(b.decode('utf-16'))
    return json.loads(b.decode('utf-8-sig'))

p = sys.argv[1]
d = load(p)
r = d.get('result', d)
print("keys:", list(r.keys()))
for k, v in r.items():
    if isinstance(v, list):
        print(f"  {k}: list len={len(v)}")
        if v and isinstance(v[0], dict):
            print("   item keys:", list(v[0].keys()))
    elif isinstance(v, dict):
        print(f"  {k}: dict keys={list(v.keys())[:15]}")
