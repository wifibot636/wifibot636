import json
p=r"E:\6_harness\car-edc\hw\_probe\doc-api-all.json"
d=json.load(open(p,encoding="utf-8"))
ts=d["value"]["types"]
names=[t.get("name","") for t in ts]
hit=[n for n in names if "3D" in n or "Model" in n or "Footprint" in n or "lib_" in n.lower()]
print("total types",len(names))
for n in hit: print(n)
print("---- LIB classes ----")
for n in names:
    if n.startswith("LIB") or n.startswith("lib"): print(n)