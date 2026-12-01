import json, subprocess, os, re, sys
D=json.load(open("rebuild-data.json",encoding="utf-8"))
M=json.load(open("designator-map.json",encoding="utf-8"))
# current designator (key) -> target part in rebuild-data
cur2tgt={k:v["target"] for k,v in M.items()}
PW={"3V3":"power","VBUS_5V":"power","GND":"ground"}
env={**os.environ,"EASYEDA_CHECKPOINT_LABEL":"rebuild-connect"}
def run(args):
    p=subprocess.run(["easyeda","--project","car-edc-hw-v1","--doc","P14"]+args,capture_output=True,text=True,encoding="utf-8",errors="replace",env=env)
    return (p.stdout or "")+(p.stderr or "")
def connect(cur,pin,net):
    kind=PW.get(net,"net_label")
    for off in (16,20,26):
        for d in (None,"up","down","left","right"):
            a=["sch","connect","--pin",f"{cur}:{pin}","--kind",kind,"--net",net,"--offset",str(off)]
            if d: a+=["--direction",d]
            if '"ok": true' in run(a): return True
    return False
todo=[(cur,tgt,pin,net) for cur,tgt in cur2tgt.items() for pin,net in D["parts"][tgt]["pins"]]
print("pins",len(todo),flush=True)
ok=0; bad=[]
for i,(cur,tgt,pin,net) in enumerate(todo,1):
    if connect(cur,pin,net): ok+=1
    else: bad.append((cur,tgt,pin,net))
    if i%10==0:
        run(["sch","save"]); print(f"  {i}/{len(todo)} ok={ok} bad={len(bad)}",flush=True)
run(["sch","save"])
print("FINAL ok",ok,"bad",len(bad),flush=True)
for b in bad[:40]: print("BAD",b,flush=True)
json.dump(bad,open("connect-bad.json","w"))
