import json, subprocess, re, os, time
D=json.load(open("rebuild-data.json",encoding="utf-8"))
plan=json.load(open("relocate-plan.json",encoding="utf-8"))
exp={t:(x,y) for z,t,x,y in plan}
fix={"C4":(300,780),"C5":(300,735),"C9":(300,690),"C10":(300,645),"C11":(360,780),"C12":(360,735),"C7":(360,690),"R6":(360,645),"R21":(395,45)}
for r,(x,y) in fix.items(): exp[r]=(round(x/5)*5,round(y/5)*5)
def run(a):
    p=subprocess.run(["easyeda","--project","car-edc-hw-v1","--doc","P14"]+a,capture_output=True,text=True,encoding="utf-8",errors="replace",env=os.environ)
    return (p.stdout or "")
def J(t):
    m=re.search(r"\{.*\}",t,re.S)
    return json.loads(m.group(0)).get("result",{}) if m else {}
geom=J(run(["sch","geometry"]))
acts=[]
for c in geom.get("components",[]):
    if c.get("componentType")!="part": continue
    b=c["bbox"]; cx=(b["minX"]+b["maxX"])/2; cy=(b["minY"]+b["maxY"])/2
    acts.append((c["designator"],cx,cy,len(c.get("pins",[]))))
pairs=sorted([(abs(exp[t][0]-cx)+abs(exp[t][1]-cy), 0 if len(D["parts"][t]["pins"])==np else 1, ad, t)
              for ad,cx,cy,np in acts for t in exp])
ua=set(); ut=set(); cur={}
for dist,pen,ad,t in pairs:
    if ad in ua or t in ut: continue
    ua.add(ad); ut.add(t); cur[t]=ad
print("mapped",len(cur),flush=True)
lst=J(run(["sch","list","--include-pins"]))
have={}
for c in lst.get("components",[]):
    ad=c.get("designator")
    for p in (c.get("pins") or []):
        if p.get("net"): have[(ad,str(p["pinNumber"]))]=p["net"]
PW={"3V3":"power","VBUS_5V":"power","GND":"ground"}
miss=[(cur[t],t,pin,net) for t in cur for pin,net in D["parts"][t]["pins"] if (cur[t],str(pin)) not in have]
print("missing",len(miss),flush=True)
bad=[]
for ad,t,pin,net in miss:
    kind=PW.get(net,"net_label"); done=False
    for off in (16,24):
        for dr in (None,"up","down","left","right"):
            a=["sch","connect","--pin",f"{ad}:{pin}","--kind",kind,"--net",net,"--offset",str(off)]
            if dr: a+=["--direction",dr]
            if '"ok": true' in run(a): done=True; break
            time.sleep(0.15)
        if done: break
    if not done: bad.append((ad,t,pin,net))
    time.sleep(0.3)
print("connected",len(miss)-len(bad),"still bad",len(bad),flush=True)
for b in bad: print("  BAD",b,flush=True)
run(["sch","save"])

