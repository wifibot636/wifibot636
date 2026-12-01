import json, re
d=json.loads(re.search(r"\{.*\}", open("p14-geom3.json",encoding="utf-8-sig").read(), re.S).group(0)); d=d.get("result",d)
g={c["designator"]:c["bbox"] for c in d["components"]}
Z=[("MCU CORE",["U1","C4","C5","C9","C10","C11","C12","C7","R6"]),
   ("POWER IN",["J3"]),("DEBUG / SWD",["J5"]),
   ("USB",["J1","C27","R17","R18"]),
   ("INPUT",["SW6","SW7","SW8","SW9","SW10","R22","R23","R24","C23","C24","C25"]),
   ("RGB LED",["D3","D4","D5","R8","R9","R10","R11","R12"]),
   ("DISPLAY",["FPC1","Q3","R16","R21","C31"]),
   ("BOOT / XTAL",["JP1","R7","Y1","C15","C16"]),
   ("AUDIO",["U4","J4","JP2","C8"])]
P=12; frames=[]
for i,(z,rs) in enumerate(Z,1):
    bs=[g[r] for r in rs]
    x0=min(b["minX"] for b in bs)-P; y0=min(b["minY"] for b in bs)-P
    x1=max(b["maxX"] for b in bs)+P; y1=max(b["maxY"] for b in bs)+P
    frames.append({"id":f"z{i}","title":z,
      "rect":{"minX":round(x0,1),"minY":round(max(y0,14),1),"maxX":round(min(x1,1156),1),"maxY":round(min(y1,810),1)},
      "titleX":round(max(x0,16)+4,1),"titleY":round(min(y1,810)-24,1),"fontSize":20,"color":"#FF0000","lineType":1})
json.dump({"frames":frames},open("p14-frames.json","w"),ensure_ascii=False,indent=1)
# overlap test among frames
bad=[]
for i in range(len(frames)):
    for j in range(i+1,len(frames)):
        a,b=frames[i]["rect"],frames[j]["rect"]
        if a["minX"]<b["maxX"] and b["minX"]<a["maxX"] and a["minY"]<b["maxY"] and b["minY"]<a["maxY"]:
            bad.append((frames[i]["title"],frames[j]["title"]))
print("frames",len(frames),"overlapping pairs",bad)
for f in frames: print(f"  {f['title']:14s}",f["rect"])
