import random
# frames at margin 8, gutter 5, band 10 (approx from band14/margin10 run minus ~4/zone)
R = {"P":(337,420),"M":(288,451),"I":(295,385),"U":(332,262),"D":(164,257),
     "A":(170,267),"B":(79,294),"L":(80,351),"X":(79,305),"G":(79,171)}
W,H=1154,809      # usable w,h from margin 8
KX,KY=460,190     # keepout origin: x>=KX and y<KY blocked
G=5
def free(x,y,w,h):
    if x+w>W or y+h>H: return False
    # blocked region [KX,W]x[0,KY]
    if x+w>KX and y<KY: return False
    return True
def pack(order):
    placed=[]
    for k in order:
        w,h=R[k]
        best=None
        ys=sorted({0}|{p[1]+p[3]+G for p in placed})
        xs=sorted({0}|{p[0]+p[2]+G for p in placed})
        for y in ys:
            for x in xs:
                if not free(x,y,w,h): continue
                ok=all(x+w+G<=px or px+pw+G<=x or y+h+G<=py or py+ph+G<=y for px,py,pw,ph in placed)
                if ok:
                    best=(y,x); break
            if best: break
        if not best: return None
        placed.append((best[1],best[0],w,h))
    return placed
best=None
keys=list(R)
for i in range(60000):
    o=keys[:]; random.shuffle(o)
    r=pack(o)
    if r:
        best=(o,r); break
print("found" if best else "no tiling found")
if best:
    o,r=best
    for k,(x,y,w,h) in zip(o,r): print(f"{k} @({x},{y}) {w}x{h}")
