import json,sys
sys.stdout.reconfigure(encoding='utf-8')
d=json.load(open('p15_out.json',encoding='utf-8-sig'))
print('top keys',list(d.keys()))
v=d['value']
print('value type',type(v), list(v.keys())[:10] if isinstance(v,dict) else len(v))
comps = v['comps'] if isinstance(v,dict) and 'comps' in v else v
print('ncomps',len(comps))
print('comp keys',list(comps[0].keys()))
f=[c for c in comps if c['d']=='FPC1'][0]
print('FPC1',json.dumps({k:f[k] for k in f if k!='geo'},ensure_ascii=False))
print('FPC1 body',f['geo'].get('body'))
for p in f['geo']['pads']:
    print('  pad',p)
