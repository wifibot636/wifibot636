import json,re
D=json.load(open("rebuild-data.json",encoding="utf-8"))
M=json.load(open("designator-map.json",encoding="utf-8"))
cur2tgt={k:v["target"] for k,v in M.items()}
d=json.loads(re.search(r"\{.*\}",open("p14-pins4.json",encoding="utf-8-sig").read(),re.S).group(0)); r=d.get("result",d)
got={}
for c in r.get("components",[]):
    cur=c.get("designator")
    if cur not in cur2tgt: continue
    for p in (c.get("pins") or []):
        if p.get("net"): got[(cur2tgt[cur],str(p["pinNumber"]))]=p["net"]
missing=[(cur,t,pin,net) for cur,t in cur2tgt.items() for pin,net in D["parts"][t]["pins"] if (t,str(pin)) not in got]
print("connected",len(got),"missing",len(missing))
for m in missing: print("  MISS",m)
json.dump(missing,open("missing.json","w"))
