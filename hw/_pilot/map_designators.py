import json, re
D=json.load(open("rebuild-data.json",encoding="utf-8"))
plan=json.load(open("relocate-plan.json",encoding="utf-8"))
exp={r:{"x":x,"y":y,"pins":set(str(p) for p,_ in v["pins"])} for r,v in D["parts"].items() for (z,rr,x,y) in plan if rr==r}
fix={"C4":(205,780),"C5":(205,735),"C9":(205,690),"C10":(205,645),"C11":(265,780),"C12":(265,735),"C7":(265,690),"R6":(265,645),"R21":(395,45)}
for r,(x,y) in fix.items(): exp[r]["x"],exp[r]["y"]=x,y
G=json.loads(re.search(r"\{.*\}", open("p14-geom4.json",encoding="utf-8-sig").read(), re.S).group(0)); G=G.get("result",G)
used=set(); mapping={}
for c in G["components"]:
    if c.get("componentType")!="part": continue
    b=c["bbox"]; cx=(b["minX"]+b["maxX"])/2; cy=(b["minY"]+b["maxY"])/2
    ps=set(str(p["pinNumber"]) for p in c.get("pins",[]))
    cand=[(abs(ex["x"]-cx)+abs(ex["y"]-cy), r) for r,ex in exp.items() if r not in used and (ex["pins"]==ps or len(ex["pins"])==len(ps))]
    if not cand: cand=[(abs(ex["x"]-cx)+abs(ex["y"]-cy), r) for r,ex in exp.items() if r not in used]
    cand.sort(); d,r=cand[0]
    used.add(r); mapping[c["designator"]]={"target":r,"dist":round(d,1),"primitiveId":c["primitiveId"],"pins_ok":exp[r]["pins"]==ps}
bad=[(k,v) for k,v in mapping.items() if k!=v["target"]]
print("components",len(mapping),"renamed",len(bad),"unmatched",len(exp)-len(used))
for k,v in bad[:10]: print(f'  {k} -> {v["target"]} dist={v["dist"]} pins_ok={v["pins_ok"]}')
json.dump(mapping,open("designator-map.json","w"),ensure_ascii=False,indent=1)
