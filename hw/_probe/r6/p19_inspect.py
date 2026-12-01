# -*- coding: utf-8 -*-
import json, sys
from collections import Counter
sys.stdout.reconfigure(encoding='utf-8')
base = r'E:\6_harness\car-edc\hw\_probe\r6'
d = json.load(open(base + r'\p19_out.json', encoding='utf-8-sig'))
r = json.loads(d['value']['drc'])
print('groups', len(r))
for g in r:
    print('== group', g.get('name'), 'count', g.get('count'), 'keys', list(g.keys()))
    lst = g.get('list') or []
    if lst:
        print('   item keys', list(lst[0].keys()))
        print('   item0', json.dumps(lst[0], ensure_ascii=False)[:600])
        print('   item1', json.dumps(lst[1], ensure_ascii=False)[:600])
