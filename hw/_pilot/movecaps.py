import json, subprocess, os, time
M=json.load(open("designator-map.json",encoding="utf-8"))
pid={v["target"]:v["pid"] for v in M.values()}
env={**os.environ,"EASYEDA_CHECKPOINT_LABEL":"rebuild-movecaps"}
moves={"C4":(300,780),"C5":(300,735),"C9":(300,690),"C10":(300,645),
       "C11":(360,780),"C12":(360,735),"C7":(360,690),"R6":(360,645)}
for t,(x,y) in moves.items():
    p=subprocess.run(["easyeda","--project","car-edc-hw-v1","--doc","P14","sch","modify","--id",pid[t],"--x",str(x),"--y",str(y)],
        capture_output=True,text=True,encoding="utf-8",errors="replace",env=env)
    print(t,"ok" if '"ok": true' in (p.stdout or "") else "FAIL",flush=True)
subprocess.run(["easyeda","--project","car-edc-hw-v1","--doc","P14","sch","save"],capture_output=True,text=True)
