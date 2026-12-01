import json, re, collections
s = open(r'E:\6_harness\car-edc\hw\_pilot\before-cut.json', encoding='utf-8').read()
d = json.loads(re.search(r'\{.*\}', s, re.S).group(0)); r = d.get('result', d)
comps = r['components']; conns = r['connections']; nets = {n['id']: n['name'] for n in r['nets']}
DEL = set('U2 U3 U5 Q1 Q2 D6 SW1 J2 R1 R2 R3 R13 R14 R15 R19 R20 C1 C2 C3 C6 C19 C20 C21 C22 C26 C28 C13 C14 C17 C18 C29 C30'.split())
ref_of = {c['id']: c['ref'] for c in comps}
idmap = {c['ref']: c['id'] for c in comps}
print('missing:', [x for x in DEL if x not in idmap], 'del count', len(DEL))
netmap = collections.defaultdict(list)
for cn in conns:
    netmap[nets[cn['netId']]].append((ref_of[cn['componentId']], cn['pinNumber']))
print('\n=== nets losing pins ===')
for net in sorted(netmap):
    before = netmap[net]
    after = [(dd,p) for dd,p in before if dd not in DEL]
    if not after:
        print(f'  VANISH {net}: {sorted(before)}')
    elif len(after) < len(before):
        tag = '   <== 1 pin left' if len(after)==1 else ''
        print(f'  shrink {net}: {sorted(before)} -> {sorted(after)}{tag}')
print('\n=== key nets after delete ===')
for n in ['3V3','GND','VBUS_5V','VBUS_DET','USB_DP','USB_DM','VSYS','SYS','BAT_RAW','LCD_PWR','CE_N','GATE','PROT_VDD','BAT_SENSE']:
    if n in netmap:
        print(f'  {n}: {sorted({dd for dd,_ in netmap[n] if dd not in DEL})}')
partnets = collections.defaultdict(set)
for net, ps in netmap.items():
    for dd,_ in ps:
        if dd not in DEL: partnets[dd].add(net)
print('\n=== survivors with <=2 nets ===')
for dd in sorted(partnets):
    if len(partnets[dd]) <= 2: print(f'  {dd}: {sorted(partnets[dd])}')
print('\nremaining parts', len([c for c in comps if c['ref'] not in DEL]))
json.dump({k:idmap[k] for k in idmap if k in DEL}, open(r'E:\6_harness\car-edc\hw\_pilot\del-ids.json','w'), indent=1)
