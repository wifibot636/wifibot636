import json, io, math
raw = io.open(r"E:\6_harness\car-edc\hw\_probe\rev5_final.json", encoding="utf-8-sig").read()
raw = raw[raw.index("{"): raw.rindex("}")+1]
comps = json.loads(raw)["value"]["comps"]
SIZE = {"U1":(7.6,8.45),"U2":(6.7,7.1),"U3":(3.6,3.7),"U4":(3.5,4.0),"U5":(3.8,3.6),"U6":(2.6,2.6),
 "Q1":(3.8,5.8),"Q2":(3.3,3.3),"Y1":(6.9,3.95),"J1":(9.25,8.44),"J3":(21.0,2.8),"J5":(13.25,5.61),
 "JP1":(7.8,5.9),"JP2":(7.8,5.9),"SW1":(8.07,5.58),"SW6":(5.35,7.0),"SW7":(5.35,7.0),
 "SW9":(13.1,6.1),"SW10":(13.1,6.1),"SW8":(14.75,14.7),"J2":(5.33,7.65),"J4":(5.33,7.65),"D6":(4.0,2.6)}
def sz(c):
    w,h = SIZE.get(c["ref"],(2.2,1.4))
    if int(c.get("rot",0))%180==90: w,h = h,w
    return w,h
occ=[]
for c in comps:
    if int(c["layer"])!=1: continue   # front layer only for collision with FPC (top)
    w,h=sz(c); occ.append((c["ref"],c["x"],c["y"],w/2,h/2))
CIR=[(-11.75,-11.3,7.9),(25.3,16,2.4),(-25.3,16,2.4)]
FW,FH=9.15,6.14
def free(x,y,rot):
    w,h=(FW,FH) if rot%180==0 else (FH,FW)
    if abs(x)+w/2>26.6 or abs(y)+h/2>16.6: return None
    hits=[]
    for cx,cy,r in CIR:
        if math.hypot(x-cx,y-cy)<r+max(w,h)/2: hits.append('KEEP')
    for ref,ox,oy,ow,oh in occ:
        if abs(x-ox)<w/2+ow+0.5 and abs(y-oy)<h/2+oh+0.5: hits.append(ref)
    return hits
best=[]
for rot in (0,90):
    for gx in [i*0.5 for i in range(38,53)]:
        for gy in [i*0.5 for i in range(-20,3)]:
            hits=free(gx,gy,rot)
            if hits is None: continue
            if not hits:
                best.append((rot,round(gx,1),round(gy,1)))
print("clean positions (rot,x,y), first 20:", best[:20])
print("count", len(best))