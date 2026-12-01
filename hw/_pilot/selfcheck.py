# -*- coding: utf-8 -*-
"""交付物自检：JSON 字段完整性 + MD 表格行数 + 关键锚点存在性。"""
import json, io, sys
P = r"E:\6_harness\car-edc\hw\_pilot"
d = json.load(open(P + r"\HW-AUDIT-SCH-20261201.json", encoding='utf-8'))
print("counts:", {k: len(v) for k, v in d.items()})
req = ["id", "ref", "net", "pin", "problem", "evidence", "fix"]
for k, arr in d.items():
    for e in arr:
        miss = [f for f in req if not e.get(f)]
        if miss:
            print("MISSING", k, e.get("id"), miss)
        if len(e["evidence"]) < 40:
            print("SHORT-EVIDENCE", e["id"], len(e["evidence"]))
        if len(e["fix"]) < 20:
            print("SHORT-FIX", e["id"], len(e["fix"]))
ids = [e["id"] for k in d for e in d[k]]
print("ids dup:", len(ids) != len(set(ids)), "total", len(ids))
print("order:", ids)

md = open(P + r"\HW-AUDIT-SCH-20261201.md", encoding='utf-8').read()
import re
secs = re.findall(r"^## (.+)$", md, re.M)
print("sections:", len(secs))
for s in secs:
    print("  -", s)
print("md chars:", len(md), "lines:", md.count("\n") + 1)
# 引用一致性：正文出现的编号是否都在结论表里
for pat in ["B-1", "W-1", "W-8", "N-17", "D-6"]:
    print(pat, "in md:", md.count(pat), "| in json:", sum(1 for k in d for e in d[k] if e["id"] == pat))
print("code fences:", md.count("```"))
