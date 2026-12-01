# -*- coding: utf-8 -*-
import json, sys
sys.stdout.reconfigure(encoding='utf-8')
base = r'E:\6_harness\car-edc\hw\_probe\r6'
def load(n):
    return json.load(open(base + '\\' + n, encoding='utf-8-sig'))
p8 = load('p8_out.json')['value']
print('geomsProj keys:', list(p8['geomsProj'].keys()))
for k, g in p8['geomsProj'].items():
    if not isinstance(g, dict):
        print(k, '->', g)
        continue
    print('==', k, 'body', g['body'], 'full', g.get('full'))
    for p in g['pads']:
        print('   pad', p['n'], 'x', p['x'], 'y', p['y'], 'w', p['w'], 'h', p['h'], 'ly', p['ly'], 'type', p['t'])
p7 = load('p7_out.json')['value']
print('p7 absPads keys:', list(p7['absPads'].keys()))
print('p7 geoms keys:', list(p7['geoms'].keys()))
