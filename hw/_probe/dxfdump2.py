p=r"E:\6_harness\car-edc\mech\exports\v3_board_fit_for_eda.dxf"
lines=[l.strip() for l in open(p,encoding="utf-8",errors="ignore").read().splitlines()]
out=[];cur=None;i=0
while i+1<len(lines):
    c,v=lines[i],lines[i+1]
    if c=="0":
        if cur:out.append(cur)
        cur={"t":v,"layer":"","d":{}}
    elif cur is not None:
        if c=="8":cur["layer"]=v
        else:cur["d"].setdefault(c,[]).append(v)
    i+=2
if cur:out.append(cur)
from collections import Counter
print(Counter((e["layer"],e["t"]) for e in out))
for e in out:
    if e["layer"] in ("OPENINGS","DEVICES","KEEPOUT") and e["t"]=="CIRCLE":
        d=e["d"];print(e["layer"],"circle",d.get("10"),d.get("20"),"r",d.get("40"))
    if e["layer"]=="DEVICES" and e["t"]=="LINE":
        d=e["d"];print("DEVLINE",d.get("10"),d.get("20"),d.get("11"),d.get("21"))