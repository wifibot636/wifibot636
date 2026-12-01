import json, re, subprocess, os
G=json.loads(re.search(r"\{.*\}", open("p14-geom.json",encoding="utf-8-sig").read(), re.S).group(0)); G=G.get("result",G)
bb={c["designator"]:c["bbox"] for c in G["components"]}
Z=[("MCU CORE",["U1","C4","C5","C9","C10","C11","C12","C7","R6"],15,580,600,812),
   ("INPUT",["SW6","SW7","SW8","SW9","SW10","R22","R23","R24","C23","C24","C25"],15,300,395,600),
   ("RGB LED",["D3","D4","D5","R8","R9","R10","R11","R12"],15,300,200,395),
   ("DISPLAY",["FPC1","Q3","R16","R21","C31"],15,300,15,200),
   ("BOOT + XTAL",["JP1","R7","Y1","C15","C16"],300,580,395,600),
   ("USB",["J1","C27","R17","R18"],300,580,200,395),
   ("AUDIO",["U4","J4","JP2","C8"],580,1158,200,395),
   ("POWER IN",["J3"],860,1158,600,812),
   ("DEBUG / SWD",["J5"],860,1158,395,600)]
def sz(r):
    b=bb.get(r) or {"maxX":40,"minX":0,"maxY":0,"minY":-30}
    return max(b["maxX"]-b["minX"],28), max(b["maxY"]-b["minY"],22)
plan=[]; SP=45
for name,refs,x0,x1,y0,y1 in Z:
    cx=x0+SP/2; cy=y1-SP/2; rowh=0
    for r in refs:
        w,h=sz(r)
        if cx+w/2 > x1-SP/2:
            cx=x0+SP/2; cy-=rowh+SP; rowh=0
        plan.append((name,r,round(cx+w/2,1),round(cy-h/2,1)))
        cx+=w+SP; rowh=max(rowh,h)
json.dump(plan,open("relocate-plan.json","w"),ensure_ascii=False)
print("planned",len(plan),"zones",len(Z))
env={**os.environ,"EASYEDA_CHECKPOINT_LABEL":"rebuild-relocate"}
ok=0; fail=[]
for i,(z,r,x,y) in enumerate(plan,1):
    p=subprocess.run(["easyeda","--project","car-edc-hw-v1","--doc","P14","sch","modify","--designator",r,"--x",str(x),"--y",str(y)],
        capture_output=True,text=True,encoding="utf-8",errors="replace",env=env)
    if '"ok": true' in (p.stdout or ""): ok+=1
    else: fail.append((r,(p.stdout or p.stderr or "")[-160:]))
print("moved",ok,"failed",len(fail))
for f in fail[:6]: print("FAIL",f[0],f[1].replace("\n"," ")[:120])
