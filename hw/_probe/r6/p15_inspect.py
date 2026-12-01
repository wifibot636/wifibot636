# -*- coding: utf-8 -*-
import json, sys
sys.stdout.reconfigure(encoding='utf-8')
base = r'E:\6_harness\car-edc\hw\_probe\r6'
d = json.load(open(base + r'\p15_out.json', encoding='utf-8-sig'))
v = d['value']
print('ok', d['ok'], 'keys', list(v.keys()))
print('comps', len(v['comps']))
print('padsAll', v['padsAll']['n'], 'holes', len(v['padsAll']['holes']))
for h in v['padsAll']['holes']:
    print('  hole', h)
print('polys', v['polys'])
print('rat', v['rat'])
print('pinsSample FPC1:', json.dumps(v['pinsSample'].get('FPC1'), ensure_ascii=False))
print('pinsSample Q3:', json.dumps(v['pinsSample'].get('Q3'), ensure_ascii=False))
print('pinsSample U3:', json.dumps(v['pinsSample'].get('U3'), ensure_ascii=False))
print('pinsSample JP2:', json.dumps(v['pinsSample'].get('JP2'), ensure_ascii=False))
print('ruleCfg[:300]', v['ruleCfg'][:300])
print()
print('--- layer2 parts ---')
print(sorted([c['d'] for c in v['comps'] if c['layer'] == 2]))
print('--- parts missing geo ---')
print(sorted([c['d'] for c in v['comps'] if not c['geo']]))
print('--- model heights (z1 mm) ---')
for c in v['comps']:
    g = c['geo']
    if g and g.get('model'):
        print('  %-5s %-40s z %.2f..%.2f' % (c['d'], c['fp']['name'], g['model']['z0'], g['model']['z1']))
