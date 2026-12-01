import json, io
p = r'E:\6_harness\car-edc\hw\car-edc-hw-v1\exports\car-edc-hw-v1_netlist_v0.3.txt'
d = json.loads(io.open(p, encoding='utf-8').read())
comps = d['components']
print('component count:', len(comps))
by = {}
for k, c in comps.items():
    pr = c.get('props') or {}
    by[pr.get('Designator')] = (k, c, pr)
for ref in ('SW1', 'Q2', 'R20'):
    if ref not in by:
        print(ref, 'MISSING'); continue
    k, c, pr = by[ref]
    print('==', ref, pr.get('LCSC Part Name'), pr.get('Supplier Part'), 'footprint=', pr.get('Footprint'))
    print('   keys:', [x for x in c.keys() if x != 'props'])
    pim = c.get('pinInfoMap')
    if pim:
        print('   pinInfoMap:', pim)
# nets containing refs
nets = {}
for ref, (k, c, pr) in by.items():
    for pin, net in ((c.get('pinInfoMap') or {})).items():
        nets.setdefault(str(net), []).append(f'{ref}:{pin}')
for n in ('VSYS', 'SYS', 'GATE', '3V3', 'GND'):
    print('NET', n, sorted(nets.get(n, [])))
empt = nets.get('', [])
print('EMPTY-NET pins:', sorted(empt))
