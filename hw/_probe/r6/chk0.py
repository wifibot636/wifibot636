import json,io,sys
sys.stdout.reconfigure(encoding='utf-8')
d=json.load(open('p15_out.json',encoding='utf-8'))
v=d.get('value',d)
if isinstance(v,dict) and 'value' in v: v=v['value']
comps=v if isinstance(v,list) else v.get('comps') or v.get('items')
print('type',type(v), 'keys' if isinstance(v,dict) else '', list(v.keys())[:20] if isinstance(v,dict) else len(v))
if isinstance(v,dict):
    for k in v: print(' key',k, type(v[k]))
