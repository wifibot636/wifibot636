import json, subprocess, os, time, re
env={**os.environ,"EASYEDA_CHECKPOINT_LABEL":"rebuild-retry"}
miss=json.load(open("missing.json",encoding="utf-8"))
PW={"3V3":"power","VBUS_5V":"power","GND":"ground"}
def run(a):
    p=subprocess.run(["easyeda","--project","car-edc-hw-v1","--doc","P14"]+a,capture_output=True,text=True,encoding="utf-8",errors="replace",env=env)
    return (p.stdout or "")
for cur,tgt,pin,net in miss:
    kind=PW.get(net,"net_label"); done=False
    for off in (16,24,34,46,60,80):
        for dr in (None,"up","down","left","right"):
            a=["sch","connect","--pin",f"{cur}:{pin}","--kind",kind,"--net",net,"--offset",str(off)]
            if dr: a+=["--direction",dr]
            if '"ok": true' in run(a):
                print("OK",cur,pin,net,"off",off,"dir",dr,flush=True); done=True; break
            time.sleep(0.2)
        if done: break
    if not done: print("FAIL",cur,pin,net,flush=True)
    time.sleep(0.3)
run(["sch","save"])
