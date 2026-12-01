import json, subprocess, os, re
D=json.load(open("rebuild-data.json",encoding="utf-8"))
PW={"3V3":"power","VBUS_5V":"power","GND":"ground"}
env={**os.environ,"EASYEDA_CHECKPOINT_LABEL":"rebuild-connect"}
def run(args):
    p=subprocess.run(["easyeda","--project","car-edc-hw-v1","--doc","P14"]+args,capture_output=True,text=True,encoding="utf-8",errors="replace",env=env)
    return p.stdout or ""
def counts():
    t=run(["sch","connectivity"])
    m=re.search(r"\{.*\}",t,re.S)
    if not m: return None
    r=json.loads(m.group(0)).get("result",{})
    return len(r.get("components",[])),len(r.get("nets",[])),len(r.get("connections",[]))
def connect(ref,pin,net):
    kind=PW.get(net,"net_label")
    for off in (16,20,26):
        for d in (None,"up","down","left","right"):
            a=["sch","connect","--pin",f"{ref}:{pin}","--kind",kind,"--net",net,"--offset",str(off)]
            if d: a+=["--direction",d]
            if '"ok": true' in run(a): return True
    return False
todo=[(r,pin,net) for r,v in D["parts"].items() for pin,net in v["pins"]]
print("pins",len(todo),"start",counts(),flush=True)
ok=0; bad=[]
for i,(r,pin,net) in enumerate(todo,1):
    if connect(r,pin,net): ok+=1
    else: bad.append((r,pin,net))
    if i%10==0:
        run(["sch","save"]); c=counts()
        print(f"{i}/{len(todo)} ok={ok} bad={len(bad)} counts={c}",flush=True)
print("FINAL ok",ok,"bad",len(bad),flush=True)
for b in bad[:30]: print("BAD",b,flush=True)
run(["sch","save"]); print("post-save",counts(),flush=True)
json.dump(bad,open("connect-bad.json","w"))
