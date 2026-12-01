import json, re, subprocess, os
d=json.loads(re.search(r"\{.*\}", open("p14-geom2.json",encoding="utf-8-sig").read(), re.S).group(0)); d=d.get("result",d)
pid={c["designator"]:c["primitiveId"] for c in d["components"]}
moves={"C4":(205,780),"C5":(205,735),"C9":(205,690),"C10":(205,645),
       "C11":(265,780),"C12":(265,735),"C7":(265,690),"R6":(265,645),"R21":(395,45)}
env={**os.environ,"EASYEDA_CHECKPOINT_LABEL":"rebuild-fixpose"}
for r,(x,y) in moves.items():
    p=subprocess.run(["easyeda","--project","car-edc-hw-v1","--doc","P14","sch","modify","--id",pid[r],"--x",str(x),"--y",str(y)],
        capture_output=True,text=True,encoding="utf-8",errors="replace",env=env)
    print(r,'ok' if '"ok": true' in (p.stdout or '') else 'FAIL')
