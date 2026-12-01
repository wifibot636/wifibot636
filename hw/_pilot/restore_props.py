import json, re, subprocess, os
D=json.load(open("rebuild-data.json",encoding="utf-8"))
# primitive ids on P14
G=json.loads(re.search(r"\{.*\}", open("p14-geom3.json",encoding="utf-8-sig").read(), re.S).group(0)); G=G.get("result",G)
pid={c["designator"]:c["primitiveId"] for c in G["components"] if c.get("designator")}
env={**os.environ,"EASYEDA_CHECKPOINT_LABEL":"rebuild-props"}
ok=0; part=[]; fail=[]
for r,v in D["parts"].items():
    op=v.get("otherProperty") or {}
    if not op or r not in pid: continue
    p=subprocess.run(["easyeda","--project","car-edc-hw-v1","--doc","P14","sch","modify","--id",pid[r],
                      "--patch",json.dumps({"otherProperty":op},ensure_ascii=False)],
                     capture_output=True,text=True,encoding="utf-8",errors="replace",env=env)
    if '"ok": true' in (p.stdout or ""): ok+=1
    elif '"partial": true' in (p.stdout or ""): part.append(r)
    else: fail.append(r)
print("props restored",ok,"partial",len(part),"failed",len(fail))
print("partial:",part[:10]); print("failed:",fail[:10])
