import json, re
D=json.load(open("rebuild-data.json",encoding="utf-8"))
plan=json.load(open("relocate-plan.json",encoding="utf-8"))
exp={r:{"x":x,"y":y,"npin":len(v["pins"])} for r,v in D["parts"].items() for (z,rr,x,y) in plan if rr==r}
fix={"C4":(205,780),"C5":(205,735),"C9":(205,690),"C10":(205,645),"C11":(265,780),"C12":(265,735),"C7":(265,690),"R6":(265,645),"R21":(395,45)}
for r,(x,y) in fix.items(): exp[r]["x"],exp[r]["y"]=x,y
G=json.loads(re.search(r"\{.*\}", open("p14-geom4.json",encoding="utf-8-sig").read(), re.S).group(0)); G=G.get("result",G)
acts=[]
for c in G["components"]:
    if c.get("componentType")!="part": continue
    b=c["bbox"]; acts.append({"d":c["designator"],"cx":(b["minX"]+b["maxX"])/2,"cy":(b["minY"]+b["maxY"])/2,
        "np":len(c.get("pins",[])),"pid":c["primitiveId"]})
pairs=[]
for a in acts:
    for r,ex in exp.items():
        dist=abs(ex["x"]-a["cx"])+abs(ex["y"]-a["cy"])
        pairs.append((dist, 0 if ex["npin"]==a["np"] else 1, a["d"], r))
pairs.sort()
used_a=set(); used_r=set(); mapping={}
for dist,pen,ad,rt in pairs:
    if ad in used_a or rt in used_r: continue
    used_a.add(ad); used_r.add(rt); mapping[ad]={"target":rt,"dist":round(dist,1),"pid":[a["pid"] for a in acts if a["d"]==ad][0]}
print("mapped",len(mapping),"maxdist",max(v["dist"] for v in mapping.values()))
for k,v in sorted(mapping.items(),key=lambda kv:-kv[1]["dist"])[:6]: print("  far:",k,"->",v["target"],v["dist"])
json.dump(mapping,open("designator-map.json","w"),ensure_ascii=False,indent=1)
