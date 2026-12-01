import re
p=r"E:\6_harness\car-edc\mech\exports\v3_board_fit_for_eda.dxf"
lines=[l.strip() for l in open(p,encoding="utf-8",errors="ignore").read().splitlines()]
ents=[];cur=None;i=0
while i+1<len(lines):
    c,v=lines[i],lines[i+1]
    if c=="0":
        if cur:ents.append(cur)
        cur={"t":v,"layer":"","d":{}}
    elif cur is not None:
        if c=="8":cur["layer"]=v
        else:cur["d"].setdefault(c,[]).append(v)
    i+=2
if cur:ents.append(cur)
from collections import defaultdict
box=defaultdict(lambda:[1e9,1e9,-1e9,-1e9])
cnt=defaultdict(int)
for e in ents:
    d=e["d"];L=e["layer"];cnt[(L,e["t"])]+=1
    pts=[]
    if e["t"]=="LINE":
        pts=[(float(d["10"][0]),float(d["20"][0])),(float(d["11"][0]),float(d["21"][0]))]
    elif e["t"]=="CIRCLE":
        cx,cy,r=float(d["10"][0]),float(d["20"][0]),float(d["40"][0])
        pts=[(cx-r,cy-r),(cx+r,cy+r)]
    for x,y in pts:
        b=box[L];b[0]=min(b[0],x);b[1]=min(b[1],y);b[2]=max(b[2],x);b[3]=max(b[3],y)
for k in sorted(box):print(k,["%.2f"%v for v in box[k]])
print(sorted(cnt.items(), key=lambda kv:kv[0]))