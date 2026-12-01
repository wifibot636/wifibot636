import json, subprocess, os, re, time, sys
D=json.load(open("rebuild-data.json",encoding="utf-8"))
M=json.load(open("designator-map.json",encoding="utf-8"))
cur2tgt={k:v["target"] for k,v in M.items()}
PW={"3V3":"power","VBUS_5V":"power","GND":"ground"}
env={**os.environ,"EASYEDA_CHECKPOINT_LABEL":"rebuild-connect"}
def run(args,timeout=90):
    try:
        p=subprocess.run(["easyeda","--project","car-edc-hw-v1","--doc","P14"]+args,capture_output=True,text=True,encoding="utf-8",errors="replace",env=env,timeout=timeout)
        return (p.stdout or "")+(p.stderr or "")
    except subprocess.TimeoutExpired:
        return "TIMEOUT"
def window_ok():
    p=subprocess.run(["easyeda","daemon","health"],capture_output=True,text=True,encoding="utf-8",errors="replace")
    return '"windows": [\n' in (p.stdout or "") and '"windowId"' in (p.stdout or "")
def connected_pins():
    t=run(["sch","list","--include-pins"])
    m=re.search(r"\{.*\}",t,re.S)
    if not m: return set()
    r=json.loads(m.group(0)).get("result",{})
    got=set()
    for c in r.get("components",[]):
        d=c.get("designator")
        for p in (c.get("pins") or []):
            if p.get("net"): got.add((d,str(p.get("pinNumber")),p["net"]))
    return got
def connect(cur,pin,net):
    kind=PW.get(net,"net_label")
    for off in (16,20,26):
        for dr in (None,"up","down","left","right"):
            a=["sch","connect","--pin",f"{cur}:{pin}","--kind",kind,"--net",net,"--offset",str(off)]
            if dr: a+=["--direction",dr]
            if '"ok": true' in run(a): return True
    return False
todo=[(cur,tgt,pin,net) for cur,tgt in cur2tgt.items() for pin,net in D["parts"][tgt]["pins"]]
done=connected_pins()
print("pins",len(todo),"already",len(done),flush=True)
ok=0; bad=[]
for i,(cur,tgt,pin,net) in enumerate(todo,1):
    if (cur,pin,net) in done: continue
    if not window_ok():
        print("WINDOW DOWN at",i,flush=True); break
    if connect(cur,pin,net): ok+=1
    else: bad.append((cur,tgt,pin,net))
    time.sleep(0.35)
    if i%10==0:
        run(["sch","save"]); print(f"  {i}/{len(todo)} ok={ok} bad={len(bad)}",flush=True)
    if i%25==0:
        c=connected_pins(); print(f"   check connected_pins={len(c)}",flush=True)
run(["sch","save"])
print("STEP ok",ok,"bad",len(bad),flush=True)
for b in bad[:40]: print("BAD",b,flush=True)
json.dump(bad,open("connect-bad.json","w"))

