import sys,json
sys.stdout.reconfigure(encoding='utf-8')
raw=open(r'E:\6_harness\car-edc\hw\_probe\r6\p15_out.json',encoding='utf-8-sig').read()
v=json.loads(raw[raw.index('{"'):])['value']
f={c['d']:c for c in v['comps']}['FPC1']
print('fp',f['fp']['name'],'x',f['x'],'y',f['y'],'rot',f['rot'],'layer',f['layer'])
for p in f['geo']['pads']:
    print(p)
