p=r"E:\6_harness\car-edc\mech\exports\v3_board_fit_for_eda.dxf"
lines=[l.strip() for l in open(p,encoding="utf-8",errors="ignore").read().splitlines()]
out=[];cur=None;i=0;keep=[]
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
for e in out:
    if e["layer"]=="BOARD_A":
        d=e["d"]
        print(e["t"], d.get("10"), d.get("20"), d.get("11"), d.get("21"))
print("--- NOTES ---")
for e in out:
    if e["layer"]=="NOTES" or e["t"]=="TEXT":
        print({k:v for k,v in e["d"].items() if k in ("10","20","1","8")})