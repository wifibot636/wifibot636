import json, re
L=json.loads(re.search(r"\{.*\}", open("p13-list.json",encoding="utf-8-sig").read(), re.S).group(0)); L=L.get("result",L)
C=json.loads(re.search(r"\{.*\}", open("p13-conn.json",encoding="utf-8-sig").read(), re.S).group(0)); C=C.get("result",C)
G=json.loads(re.search(r"\{.*\}", open("geom-z.json",encoding="utf-8-sig").read(), re.S).group(0)); G=G.get("result",G)
parts={c["designator"]:c for c in L["components"] if c.get("componentType")=="part"}
nets={n["id"]:n["name"] for n in C["nets"]}
refs={c["id"]:c["ref"] for c in C["components"]}
pinmap={}
for x in C["connections"]:
    pinmap.setdefault(refs[x["componentId"]],[]).append((str(x["pinNumber"]), nets[x["netId"]]))
geo={c["designator"]:c["bbox"] for c in G["components"]}
missing=[]; data={}
for r,p in parts.items():
    dev=p.get("device") or {}
    lib=p.get("component",{}).get("libraryUuid")
    duuid=dev.get("uuid")
    if not (lib and duuid and re.fullmatch(r"[0-9a-f]{32}", duuid or "")): missing.append((r,lib,duuid,dev.get("name")))
    data[r]={"lib":lib,"device":duuid,"deviceName":dev.get("name"),"footprint":(p.get("footprint") or {}).get("name"),
             "otherProperty":p.get("otherProperty") or {},"pins":sorted(pinmap.get(r,[])),"bbox":geo.get(r)}
json.dump({"parts":data,"counts":{"parts":len(parts),"nets":len(C["nets"]),"conns":len(C["connections"])},"missing":missing},
          open("rebuild-data.json","w",encoding="utf-8"), ensure_ascii=False, indent=1)
print("parts",len(parts),"pins",sum(len(v["pins"]) for v in data.values()),"nets",len(C["nets"]),"conns",len(C["connections"]))
print("missing identity:",missing)
print("sample:",json.dumps({k:data[k] for k in list(data)[:2]},ensure_ascii=False)[:400])
