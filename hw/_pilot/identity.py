import json,re
D=json.load(open("rebuild-data.json",encoding="utf-8"))
L=json.loads(re.search(r"\{.*\}",open("p14-pins7.json",encoding="utf-8-sig").read(),re.S).group(0)); L=L.get("result",L)
cur={}
for c in L["components"]:
    if c.get("componentType")!="part": continue
    nets={p.get("net") for p in (c.get("pins") or []) if p.get("net")}
    cur[c["designator"]]={"fp":(c.get("footprint") or {}).get("name",""),"np":len(c.get("pins") or []),"nets":nets,
                          "pid":c["primitiveId"],"lcsc":c.get("supplierId","")}
tgt={r:{"fp":v.get("footprint",""),"np":len(v["pins"]),"nets":{n for _,n in v["pins"]},"lcsc":v.get("otherProperty",{}).get("Supplier Part","")} for r,v in D["parts"].items()}
def jac(a,b):
    if not a and not b: return 1.0
    return len(a&b)/max(1,len(a|b))
pairs=[]
for cd,cv in cur.items():
    for td,tv in tgt.items():
        fp_eq = cv["fp"].lower()==tv["fp"].lower()
        score = (0.45 if fp_eq else 0.0) + (0.15 if cv["np"]==tv["np"] else 0.0) + 0.40*jac(cv["nets"],tv["nets"])
        if cv["lcsc"] and tv["lcsc"] and cv["lcsc"]==tv["lcsc"]: score += 0.15
        pairs.append((round(score,3), cd, td, fp_eq))
pairs.sort(reverse=True)
uc=set(); ut=set(); imap={}
for s,cd,td,fp_eq in pairs:
    if cd in uc or td in ut: continue
    uc.add(cd); ut.add(td); imap[cd]={"target":td,"sim":s,"fp_eq":fp_eq}
low=[(k,v["target"],v["sim"]) for k,v in imap.items() if v["sim"]<0.35]
hi=[k for k,v in imap.items() if v["sim"]>=0.35]
print("matched",len(imap),"sim>=0.35:",len(hi),"low:",len(low))
for x in sorted(low,key=lambda x:x[2])[:12]: print("  LOW",x)
json.dump(imap,open("identity-map.json","w"),ensure_ascii=False,indent=1)
