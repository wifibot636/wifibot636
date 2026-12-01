import json, subprocess, os
M=json.load(open("designator-map.json",encoding="utf-8"))
plan=json.load(open("relocate-plan.json",encoding="utf-8"))
pos={t:(x,y) for z,t,x,y in plan}
fix={"C4":(205,780),"C5":(205,735),"C9":(205,690),"C10":(205,645),"C11":(265,780),"C12":(265,735),"C7":(265,690),"R6":(265,645),"R21":(395,45)}
for r,(x,y) in fix.items(): pos[r]=(x,y)
env={**os.environ,"EASYEDA_CHECKPOINT_LABEL":"rebuild-snap5"}
ok=0;fail=[]
for cur,v in M.items():
    tgt=v["target"]; x,y=pos[tgt]
    x=round(x/5)*5; y=round(y/5)*5
    p=subprocess.run(["easyeda","--project","car-edc-hw-v1","--doc","P14","sch","modify","--id",v["pid"],"--x",str(x),"--y",str(y)],
        capture_output=True,text=True,encoding="utf-8",errors="replace",env=env)
    if '"ok": true' in (p.stdout or ""): ok+=1
    else: fail.append((cur,x,y,(p.stdout or "")[-120:]))
print("snapped",ok,"failed",len(fail))
for f in fail[:5]: print("FAIL",f[0],f[1],f[2],f[3].replace("\n"," ")[:110])
subprocess.run(["easyeda","--project","car-edc-hw-v1","--doc","P14","sch","save"],capture_output=True,text=True)
