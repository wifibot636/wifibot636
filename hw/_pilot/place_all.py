import json, subprocess, sys

D=json.load(open("rebuild-data.json",encoding="utf-8"))
parts=D["parts"]
ZP=[("POWER IN",["J1","R17","R18","C27","J3"],20,300,620,800),
    ("INPUT",["SW6","SW7","SW8","SW9","SW10","R22","R23","R24","C23","C24","C25"],20,300,300,600),
    ("RGB LED",["D3","D4","D5","R8","R9","R10","R11","R12"],320,720,220,360),
    ("XTAL / BOOT",["Y1","C15","C16","JP1","R7"],320,560,380,540),
    ("MCU CORE",["U1","C4","C5","C9","C10","C11","C12","C7","R6"],320,720,560,800),
    ("AUDIO",["U4","JP2","J4","C8"],740,1150,220,360),
    ("DEBUG / SWD",["J5"],740,900,380,540),
    ("DISPLAY",["FPC1","Q3","R16","R21","C31"],900,1150,600,800),
]
def size(r):
    b=parts[r]["bbox"] or {"maxX":40,"minX":0,"maxY":0,"minY":-30}
    return max(b["maxX"]-b["minX"],30), max(b["maxY"]-b["minY"],25)

plan=[]
for name,refs,x0,x1,y0,y1 in ZP:
    cx=x0+18; cy=y1-18; rowh=0
    for r in refs:
        w,h=size(r)
        if cx+w/2 > x1-10:
            cx=x0+18; cy-=rowh+18; rowh=0
        cx_=cx+w/2; cy_=cy-h/2
        plan.append((name,r,cx_,cy_))
        cx += w+18; rowh=max(rowh,h)

print("planned",len(plan))
env={"EASYEDA_CHECKPOINT_LABEL":"rebuild-place"}
ok=0; fail=[]
for i,(z,r,x,y) in enumerate(plan,1):
    p=parts[r]
    cmd=["easyeda","--project","car-edc-hw-v1","--doc","P14","sch","place","--lib",p["lib"],"--uuid",p["device"],
         "--x",f"{x:.1f}","--y",f"{y:.1f}","--designator",r]
    out=subprocess.run(cmd,capture_output=True,text=True,encoding="utf-8",errors="replace",env={**__import__("os").environ,**env})
    if '"ok": true' in (out.stdout or "") : ok+=1
    else: fail.append((r,(out.stdout or out.stderr or "")[-200:]))
    if i%10==0:
        s=subprocess.run(["easyeda","--project","car-edc-hw-v1","--doc","P14","sch","save"],capture_output=True,text=True)
        print(f"  after {i}: placed_ok={ok} fail={len(fail)} saved={'saved\": true' in (s.stdout or '')}")
print("placed",ok,"failed",len(fail))
for f in fail: print("FAIL",f[0],f[1][:150])
json.dump(plan,open("place-plan.json","w"),ensure_ascii=False)
