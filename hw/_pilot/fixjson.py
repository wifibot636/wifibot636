# -*- coding: utf-8 -*-
import json, re, io, sys
p = r"E:\6_harness\car-edc\hw\_pilot\HW-AUDIT-SCH-20261201.json"
t = open(p, encoding='utf-8').read()
lines = t.splitlines()
bad = [(i + 1, l) for i, l in enumerate(lines) if "。'," in l or "）。'," in l]
out = []
for n, l in bad:
    print(n, repr(l[-50:]))
# fix: replace 。', -> 。",
t2 = t.replace("。',", "。\",")
open(p, "w", encoding='utf-8', newline='\r\n').write(t2)
try:
    d = json.loads(t2)
    print("JSON OK", {k: len(v) for k, v in d.items()})
except Exception as e:
    print("ERR", e)
