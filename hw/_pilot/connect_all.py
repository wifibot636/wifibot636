import json, subprocess, os, re, sys, time
D=json.load(open("rebuild-data.json",encoding="utf-8"))
PW={"3V3":"power","VBUS_5V":"power","GND":"ground"}
env={**os.environ,"EASYEDA_CHECKPOINT_LABEL":"rebuild-connect"}
def connect(ref,pin,net):
    kind=PW.get(net,"net_label")
    for off in (16,20,26):
        for d in (None,"up","down","left","right"):
            cmd=["easyeda","--project","car-edc-hw-v1","--doc","P14","sch","connect","--pin",f"{ref}:{pin}","--kind",kind,"--net",net,"--offset",str(off)]
            if d: cmd+=["--direction",d]
            p=subprocess.run(cmd,capture_output=True,text=True,encoding="utf-8",errors="replace",env=env)
            if '"ok": true' in (p.stdout or ""): return True,d,off
    return False,None,None
todo=[(r,pin,net) for r,v in D["parts"].items() for pin,net in v["pins"]]
print("pins to connect",len(todo),flush=True)
ok=0; bad=[]
for i,(r,pin,net) in enumerate(todo,1):
    good,d,off=connect(r,pin,net)
    if good: ok+=1
    else: bad.append((r,pin,net))
    if i%25==0: print(f"  {i}/{len(todo)} ok={ok} bad={len(bad)}",flush=True)
print("connected",ok,"failed",len(bad),flush=True)
for b in bad[:20]: print("BAD",b,flush=True)
json.dump(bad,open("connect-bad.json","w"))
subprocess.run(["easyeda","--project","car-edc-hw-v1","--doc","P14","sch","save"],capture_output=True,text=True)
