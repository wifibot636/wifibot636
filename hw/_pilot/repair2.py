import json, subprocess, re, os, time
D=json.load(open("rebuild-data.json",encoding="utf-8"))
plan=json.load(open("relocate-plan.json",encoding="utf-8"))
pos={t:(round(x/5)*5,round(y/5)*5) for z,t,x,y in plan}
fix={"C4":(300,780),"C5":(300,735),"C9":(300,690),"C10":(300,645),"C11":(360,780),"C12":(360,735),"C7":(360,690),"R6":(360,645),"R21":(395,45)}
for r,(x,y) in fix.items(): pos[r]=(round(x/5)*5,round(y/5)*5)
def run(a):
    p=subprocess.run(["easyeda","--project","car-edc-hw-v1","--doc","P14"]+a,capture_output=True,text=True,encoding="utf-8",errors="replace",env=os.environ)
    return p.stdout or ""
def J(t):
    m=re.search(r"\{.*\}",t,re.S)
    return json.loads(m.group(0)).get("result",{}) if m else {}
PW={"3V3":"power","VBUS_5V":"power","GND":"ground"}
def state():
    L=J(run(["sch","list","--include-pins"]))
    parts=[c for c in L.get("components",[]) if c.get("componentType")=="part"]
    # designator per target by nearest anchor
    dsg={}
    for t,(ex,ey) in pos.items():
        best=min(parts,key=lambda c: abs((c.get("x") or 0)-ex)+abs((c.get("y") or 0)-ey))
        dsg[t]=best.get("designator")
    have={}
    for c in parts:
        for p in (c.get("pins") or []):
            have[(c.get("designator"),str(p["pinNumber"]))]=p.get("net") or ""
    return dsg,have
fixed=0; stubborn=[]; rounds=0
while rounds<12:
    rounds+=1
    dsg,have=state()
    todo=[(dsg[t],t,str(pin),net) for t,v in D["parts"].items() for pin,net in v["pins"] if have.get((dsg[t],str(pin)),"")!=net]
    print(f"round {rounds}: todo {len(todo)} fixed_total {fixed} stubborn {len(stubborn)}",flush=True)
    if not todo: break
    batch=todo[:25]
    for cd,t,pin,net in batch:
        run(["sch","disconnect","--pin",f"{cd}:{pin}"]); time.sleep(0.2)
        kind=PW.get(net,"net_label"); ok=False
        for off in (16,20):
            for dr in (None,"up","down","left","right"):
                a=["sch","connect","--pin",f"{cd}:{pin}","--kind",kind,"--net",net,"--offset",str(off)]
                if dr: a+=["--direction",dr]
                if '"ok": true' in run(a): ok=True; break
                time.sleep(0.15)
            if ok: break
        if ok: fixed+=1
        else: stubborn.append((cd,t,pin,net))
        time.sleep(0.35)
    run(["sch","save"]); print("  saved",flush=True)
dsg,have=state()
resid=[(t,pin,net,have.get((dsg[t],str(pin)),"")) for t,v in D["parts"].items() for pin,net in v["pins"] if have.get((dsg[t],str(pin)),"")!=net]
print("FINAL fixed",fixed,"resid",len(resid),flush=True)
for x in resid[:25]: print("  RESID",x,flush=True)
json.dump({"resid":resid,"stubborn":stubborn},open("repair-resid.json","w"))
run(["sch","save"])
