# -*- coding: utf-8 -*-
import json,sys
sys.stdout.reconfigure(encoding='utf-8')
v=json.load(open('p26_out.txt',encoding='utf-8-sig'))['value']
it=v['items']
print('n items',len(it))
print('sample0',json.dumps(it[0],ensure_ascii=False)[:600])
print('sample1',json.dumps(it[1],ensure_ascii=False)[:600])
