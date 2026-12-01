import json, sys

def load(p):
    b = open(p, 'rb').read()
    if b[:2] in (b'\xff\xfe', b'\xfe\xff'):
        return json.loads(b.decode('utf-16'))
    return json.loads(b.decode('utf-8-sig'))

conn = load(sys.argv[1])
r = conn.get('result', conn)
comps = {c['id']: c for c in r['components']}
nets = {n['id']: n for n in r['nets']}
print("nets:", len(nets), "components:", len(comps), "conns:", len(r['connections']))
for n in r['nets']:
    if n['name'] in ('ENC_A','ENC_B','ENC_SW','3V3','GAIN','GND'):
        pins = [(comps[c['componentId']]['ref'], c['pinNumber'], c['kind']) for c in r['connections'] if c['netId'] == n['id']]
        print(f"\nNET {n['name']} id={n['id']} scope={n.get('scope')} role={n.get('role')} pins={len(pins)}")
        for p in pins[:40]:
            print("   ", p)
print("\n--- components of interest ---")
for c in r['components']:
    if c['ref'] in ('R6','R7','R8','R22','R23','R24','SW8','JP2','U6','U1','U4'):
        print(c['ref'], c['device'], c['footprint'], c['placement'], 'pins=', len(c['pins']))
print("\n--- all refs ---")
print(' '.join(sorted(c['ref'] for c in r['components'])))
print("\n--- issues ---")
for i in r['issues']:
    print(i.get('severity'), i.get('code'), i.get('componentId'), i.get('pinNumber'), (i.get('message') or '')[:120])
