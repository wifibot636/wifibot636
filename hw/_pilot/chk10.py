# -*- coding: utf-8 -*-
import json, collections, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
P = r"E:\6_harness\car-edc\hw\_pilot"
d = json.load(open(P + r"\check-now.json", encoding='utf-8-sig'))
r = d['result']
fs = r['findings']
print("summary:", json.dumps(r['summary'], ensure_ascii=False)[:600])
print("sample:", json.dumps(fs[0], ensure_ascii=False)[:700])
for f in fs:
    if f.get('kind') in ('titleblock-overlap', 'out-of-sheet', 'missing-deliverable') or True:
        pass
kinds = collections.Counter(f.get('kind') or f.get('code') or f.get('rule') for f in fs)
print(kinds)
for f in fs:
    s = json.dumps(f, ensure_ascii=False)
    if 'titleblock' in s or 'deliverable' in s or 'out-of-sheet' in s:
        print(s[:400])
