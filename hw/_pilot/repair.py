import json, subprocess, re, os, time
D=json.load(open("rebuild-data.json",encoding="utf-8"))
IM=json.load(open("identity-map.json",encoding="utf-8"))
inv={v["target"]:k for k,v in IM.items()}
def run(a):
    p=subprocess.run(["easyeda","--project","car-edc-hw-v1","--doc","P14"]+a,capture_output=True,text=True,encoding="utf-8",errors="replace",env=os.environ)
    return p.stdout or ""
def J(t):
    m=re.search(r"\{.*\}",t,re.S)
    return json.loads(m.group(0)).get("result",{}) if m else {}
L=J(run(["sch","list","--include-pins"]))
have={}
for c in L.get("components",[]):
    for p in (c.get("pins") or []):
        have[(c.get("designator"),str(p["pinNumber"]))]=p.get("net") or ""
PW={"3V3":"power","VBUS_5V":"power","GND":"ground"}
todo=[]
for t,v in D["parts"].items():
    cd=inv.get(t)
    for pin,net in v["pins"]:
        if have.get((cd,str(pin)),"")!=net: todo.append((cd,t,str(pin),net))
print("need repair",len(todo),flush=True)
fixed=0; stubborn=[]
for i,(cd,t,pin,net) in enumerate(todo,1):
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
    if i%25==0: print(f"  {i}/{len(todo)} fixed={fixed} stubborn={len(stubborn)}",flush=True)
    time.sleep(0.35)
print("fixed",fixed,"stubborn",len(stubborn),flush=True)
for s in stubborn[:20]: print("  STUBBORN",s,flush=True)
run(["sch","save"])
json.dump(stubborn,open("stubborn.json","w"))
