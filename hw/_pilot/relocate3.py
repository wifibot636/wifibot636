import json, re, subprocess, os
G=json.loads(re.search(r"\{.*\}", open("p14-geom.json",encoding="utf-8-sig").read(), re.S).group(0)); G=G.get("result",G)
bb={c["designator"]:c["bbox"] for c in G["components"]}
pid={c["designator"]:c["primitiveId"] for c in G["components"] if c.get("designator")}
Z=[("MCU CORE",["U1","C4","C5","C9","C10","C11","C12","C7","R6"],15,600,470,812),
   ("POWER IN",["J3"],620,800,700,812),
   ("DEBUG / SWD",["J5"],620,800,560,690),
   ("USB",["J1","C27","R17","R18"],820,1158,560,812),
   ("INPUT",["SW6","SW7","SW8","SW9","SW10","R22","R23","R24","C23","C24","C25"],15,600,200,455),
   ("RGB LED",["D3","D4","D5","R8","R9","R10","R11","R12"],15,285,15,185),
   ("DISPLAY",["FPC1","Q3","R16","R21","C31"],300,460,15,185),
   ("BOOT / XTAL",["JP1","R7","Y1","C15","C16"],620,800,200,455),
   ("AUDIO",["U4","J4","JP2","C8"],820,1158,200,455)]
SP=40
def sz(r):
    b=bb[r]; return max(b["maxX"]-b["minX"],20), max(b["maxY"]-b["minY"],9)
plan=[]
for name,refs,x0,x1,y0,y1 in Z:
    items=sorted(refs,key=lambda r:-sz(r)[1])
    cx=x0+SP/2; cy=y1-SP/2; rowh=0
    for r in items:
        w,h=sz(r)
        if cx+w/2 > x1-SP/2 and cx>x0+SP/2:
            cx=x0+SP/2; cy-=rowh+SP; rowh=0
        plan.append((name,r,round(cx+w/2,1),round(cy-h/2,1)))
        cx+=w+SP; rowh=max(rowh,h)
json.dump(plan,open("relocate-plan.json","w"),ensure_ascii=False)
env={**os.environ,"EASYEDA_CHECKPOINT_LABEL":"rebuild-relocate2"}
ok=0;fail=[]
for z,r,x,y in plan:
    p=subprocess.run(["easyeda","--project","car-edc-hw-v1","--doc","P14","sch","modify","--id",pid[r],"--x",str(x),"--y",str(y)],
        capture_output=True,text=True,encoding="utf-8",errors="replace",env=env)
    ok += '"ok": true' in (p.stdout or "")
    if '"ok": true' not in (p.stdout or ""): fail.append(r)
print("moved",ok,"failed",fail)
