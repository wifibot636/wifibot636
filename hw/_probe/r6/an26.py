# -*- coding: utf-8 -*-
import json,sys
from collections import Counter
sys.stdout.reconfigure(encoding='utf-8')
d=json.load(open('p26_out.txt',encoding='utf-8-sig'))['value']
print('total',d['total'],'errors',d['errors'])
c=Counter((i['type'],i['objType']) for i in d['items'])
for k,v in c.most_common(): print(v,k)
print()
for i in d['items']:
    if i['type']!='Connection Error':
        print(i['type'],'|',i['objType'],'|',i['o1'],'x',i['o2'],'|',i['layer'],'| min',i['min'],'should',i['should'])
