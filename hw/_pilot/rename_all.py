import json, subprocess, os
M=json.load(open("designator-map.json",encoding="utf-8"))
env={**os.environ,"EASYEDA_CHECKPOINT_LABEL":"rebuild-rename"}
ok=0;fail=[]
for cur,v in M.items():
    if cur==v["target"]: ok+=1; continue
    p=subprocess.run(["easyeda","--project","car-edc-hw-v1","--doc","P14","sch","modify","--id",v["pid"],"--designator",v["target"]],
        capture_output=True,text=True,encoding="utf-8",errors="replace",env=env)
    if '"ok": true' in (p.stdout or ""): ok+=1
    else: fail.append((cur,v["target"],(p.stdout or "")[-100:]))
print("renamed",ok,"failed",len(fail))
for f in fail[:6]: print("FAIL",f[0],f[1],f[2].replace("\n"," ")[:100])
subprocess.run(["easyeda","--project","car-edc-hw-v1","--doc","P14","sch","save"],capture_output=True,text=True)
