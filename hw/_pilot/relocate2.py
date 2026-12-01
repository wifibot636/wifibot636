import json, re, subprocess, os
G=json.loads(re.search(r"\{.*\}", open("p14-geom.json",encoding="utf-8-sig").read(), re.S).group(0)); G=G.get("result",G)
pid={c["designator"]:c["primitiveId"] for c in G["components"] if c.get("designator")}
plan=json.load(open("relocate-plan.json",encoding="utf-8"))
env={**os.environ,"EASYEDA_CHECKPOINT_LABEL":"rebuild-relocate"}
ok=0; fail=[]
for i,(z,r,x,y) in enumerate(plan,1):
    p=subprocess.run(["easyeda","--project","car-edc-hw-v1","--doc","P14","sch","modify","--id",pid[r],"--x",str(x),"--y",str(y)],
        capture_output=True,text=True,encoding="utf-8",errors="replace",env=env)
    if '"ok": true' in (p.stdout or ""): ok+=1
    else: fail.append((r,(p.stdout or p.stderr or "")[-140:]))
    if i%12==0: print("  ",i,"ok",ok,"fail",len(fail))
print("moved",ok,"failed",len(fail))
for f in fail[:6]: print("FAIL",f[0],f[1].replace("\n"," ")[:120])
