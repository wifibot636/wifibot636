import json,re
D=json.load(open("rebuild-data.json",encoding="utf-8"))
plan=json.load(open("relocate-plan.json",encoding="utf-8"))
exp_pos={t:(x,y) for z,t,x,y in plan}
fix={"C4":(300,780),"C5":(300,735),"C9":(300,690),"C10":(300,645),"C11":(360,780),"C12":(360,735),"C7":(360,690),"R6":(360,645),"R21":(395,45)}
for r,(x,y) in fix.items(): exp_pos[r]=(round(x/5)*5,round(y/5)*5)
d=json.loads(re.search(r"\{.*\}",open("conn-p14d.json",encoding="utf-8-sig").read(),re.S).group(0)); r=d.get("result",d)
ref={c["id"]:c["ref"] for c in r["components"]}
geom=json.loads(re.search(r"\{.*\}",open("p14-geom4.json",encoding="utf-8-sig").read(),re.S).group(0)); geom=geom.get("result",geom)
# positions from connectivity components? not available; use list pins file
L=json.loads(re.search(r"\{.*\}",open("p14-pins7.json",encoding="utf-8-sig").read(),re.S).group(0)); L=L.get("result",L)
act=[]
for c in L["components"]:
    if c.get("componentType")!="part": continue
    ps=c.get("pins") or []
    xs=[p["x"] for p in ps]; ys=[p["y"] for p in ps]
    if not ps: continue
    act.append((c.get("designator"),(min(xs)+max(xs))/2,(min(ys)+max(ys))/2,len(ps)))
pairs=sorted([(abs(exp_pos[t][0]-cx)+abs(exp_pos[t][1]-cy), 0 if len(D["parts"][t]["pins"])==np else 1, ad, t)
              for ad,cx,cy,np in act for t in exp_pos])
ua=set(); ut=set(); cur2tgt={}
for dist,pen,ad,t in pairs:
    if ad in ua or t in ut: continue
    ua.add(ad); ut.add(t); cur2tgt[ad]=t
netname={n["id"]:n["name"] for n in r["nets"]}
got={}
for c in r["connections"]:
    ref_d=ref.get(c["componentId"]); 
    if ref_d not in cur2tgt: continue
    got[(cur2tgt[ref_d],str(c["pinNumber"]))]=netname.get(c["netId"],"?")
exp={}
for t,v in D["parts"].items():
    for pin,net in v["pins"]: exp[(t,str(pin))]=net
bad=[(k,exp[k],got.get(k)) for k in exp if got.get(k)!=exp[k]]
print("expected pins",len(exp),"matched",len(exp)-len(bad),"mismatch/missing",len(bad))
for b in bad[:20]: print("  ",b)
print("extra",[(k,v) for k,v in got.items() if k not in exp][:5])
json.dump({"mismatch":[{"key":k,"want":w,"got":g} for k,w,g in bad]},open("diff-final.json","w"),ensure_ascii=False,indent=1)
