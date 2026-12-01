# -*- coding: utf-8 -*-
import json,sys
sys.stdout.reconfigure(encoding='utf-8')
v=json.load(open('p27_out.txt',encoding='utf-8-sig'))['value']
for i in v['items']:
    if i['type']=='Connection Error' and (i['objType'] or '')=='':
        print(json.dumps(i,ensure_ascii=False))
