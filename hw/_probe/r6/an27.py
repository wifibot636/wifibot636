# -*- coding: utf-8 -*-
import json,sys
from collections import Counter
sys.stdout.reconfigure(encoding='utf-8')
v=json.load(open('p27_out.txt',encoding='utf-8-sig'))['value']
print('total',v['total'],v['errors'])
c=Counter((i['type'],i['objType']) for i in v['items'])
for k,n in c.most_common(): print(n,k)
print()
for i in v['items']:
    if i['type']!='Connection Error':
        print(i['type'],'|',i['objType'],'|',i['o1'],'x',i['o2'],'|',i['layer'],'|',i['min'],i['should'])
cn=Counter(i['o1'] for i in v['items'] if i['type']=='Connection Error')
print('\nconnection nets:',dict(cn))
