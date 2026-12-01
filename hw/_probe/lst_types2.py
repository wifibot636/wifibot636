import json
p=r"E:\6_harness\car-edc\hw\_probe\doc-api-all.json"
d=json.load(open(p,encoding="utf-8-sig"))
ts=d["value"]["types"]
names=[t.get("name","") for t in ts]
print("total types",len(names))
for n in names:
    if n.startswith("LIB") and any(k in n for k in ("Model","Footprint","Symbol")): print(n)
print("--- methods of LIB_3DModel / lib_3DModel if exist ---")
for t in ts:
    n=t.get("name","")
    if n in ("LIB_3DModel","lib_3DModel","LIB_Footprint","lib_Footprint"):
        print(n, "->", [m if isinstance(m,str) else m.get("name") for m in (t.get("methods") or [])][:40])