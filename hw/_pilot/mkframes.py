import json, re
G=json.loads(re.search(r"\{.*\}", open("p14-geom.json",encoding="utf-8-sig").read(), re.S).group(0)); G=G.get("result",G)
bb={c["designator"]:c["bbox"] for c in G["components"]}
plan=json.load(open("relocate-plan.json",encoding="utf-8"))
z={}
for zone,r,x,y in plan:
    w=bb[r]["maxX"]-bb[r]["minX"]; h=bb[r]["maxY"]-bb[r]["minY"]
    b=(x-w/2,y-h/2,x+w/2,y+h/2)
    if zone not in z: z[zone]=list(b)
    else:
        z[zone]=[min(z[zone][0],b[0]),min(z[zone][1],b[1]),max(z[zone][2],b[2]),max(z[zone][3],b[3])]
P=15
frames=[]
for i,(zone,(x0,y0,x1,y1)) in enumerate(sorted(z.items()),1):
    frames.append({"id":f"z{i}","title":zone,
        "rect":{"minX":round(x0-P,1),"minY":round(y0-P,1),"maxX":round(x1+P,1),"maxY":round(y1+P,1)},
        "titleX":round(x0-P+4,1),"titleY":round(y1+P-22,1),"fontSize":22,"color":"#FF0000","lineType":1})
json.dump({"frames":frames},open("p14-frames.json","w"),ensure_ascii=False,indent=1)
for f in frames: print(f["title"], f["rect"])
