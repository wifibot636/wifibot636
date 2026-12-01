import json,io
g=json.load(io.open(r"E:\6_harness\car-edc\hw\_pilot\g2.json",encoding="utf-8-sig"))
zones={"MAIN":(30,575,200,800),"LCD":(580,860,570,800),"KEY":(865,1140,570,800),"PROG":(580,860,200,565),"XTAL":(865,1140,200,565),"AUDIO":(30,575,25,195),"USB":(580,860,25,195)}
def inside(z,b):
    x0,x1,y0,y1=zones[z]
    return b["minX"]>=x0 and b["maxX"]<=x1 and b["minY"]>=y0 and b["maxY"]<=y1
rows=[]
for c in sorted(g["result"]["components"],key=lambda c:c["designator"]):
    b=c["bbox"]; cx=(b["minX"]+b["maxX"])/2; cy=(b["minY"]+b["maxY"])/2
    host=[z for z,v in zones.items() if v[0]<=cx<=v[1] and v[2]<=cy<=v[3]]
    fit=[z for z in host if inside(z,b)]
    bad="" if fit else "  <-- NOT FULLY INSIDE"
    rows.append("%-5s c=(%5.0f,%5.0f) center=%s fit=%s%s"%(c["designator"],cx,cy,",".join(host) or "-",",".join(fit) or "NO",bad))
print("\n".join(rows))