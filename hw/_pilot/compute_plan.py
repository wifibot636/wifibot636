import json, re, statistics, itertools
d=json.loads(re.search(r"\{.*\}", open("geom-z.json",encoding="utf-8-sig").read(), re.S).group(0)); d=d.get("result",d)
comps={c["designator"]:c for c in d["components"]}
Z={
 "POWER IN":"J1,R17,R18,C27,J3",
 "MCU CORE":"U1,C4,C5,C9,C10,C11,C12,C7,R6",
 "XTAL / BOOT":"Y1,C15,C16,JP1,R7",
 "DISPLAY":"FPC1,Q3,R16,R21,C31",
 "AUDIO":"U4,JP2,J4,C8",
 "INPUT":"SW6,SW7,SW8,SW9,SW10,R22,R23,R24,C23,C24,C25",
 "RGB LED":"D3,D4,D5,R8,R9,R10,R11,R12",
 "DEBUG / SWD":"J5",
}
def cx(c): return (c["bbox"]["minX"]+c["bbox"]["maxX"])/2
def cy(c): return (c["bbox"]["minY"]+c["bbox"]["maxY"])/2
zone_of={}
for z,m in Z.items():
    for r in m.split(","): zone_of[r]=z
med={}
for z,m in Z.items():
    ps=[p for p in m.split(",") if p in comps]
    med[z]=(statistics.median([cx(comps[p]) for p in ps]), statistics.median([cy(comps[p]) for p in ps]))
print("== 质心(中位数) ==")
for z,(x,y) in med.items(): print(f"  {z:12s} ({x:.0f},{y:.0f})")
print("\n== 离群件(>150) ==")
out=[]
for r,z in zone_of.items():
    if r not in comps: continue
    mx,my=med[z]; dist=((cx(comps[r])-mx)**2+(cy(comps[r])-my)**2)**.5
    if dist>150: out.append((dist,r,z,cx(comps[r]),cy(comps[r])))
for dist,r,z,x,y in sorted(out,reverse=True): print(f"  {r:6s} {z:12s} ({x:6.1f},{y:6.1f}) d={dist:6.1f}")
print("total outliers",len(out))
json.dump({"med":med,"out":[[r,z,x,y,dist] for dist,r,z,x,y in out]}, open("plan.json","w"))
