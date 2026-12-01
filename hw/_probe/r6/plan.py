# -*- coding: utf-8 -*-
import json, csv, math, sys
from collections import Counter
sys.stdout.reconfigure(encoding='utf-8')

BASE=r'E:\6_harness\car-edc\hw\car-edc-hw-v1'
EXPORTS=BASE+r'\exports'
base={}
with open(EXPORTS+r'\car-edc-hw-v1_layout-v0.3g-rev5.csv',encoding='utf-8-sig') as f:
    for row in csv.DictReader(f):
        base[row['Ref']]=dict(x=float(row['Board_X(mm)']),y=float(row['Board_Y(mm)']),
                              rot=int(row['Rot']),layer=(1 if row['Side'].strip()=='F' else 2))
d=json.load(open('p15_out.json',encoding='utf-8-sig'))
comps=d['value']['comps']; geo={c['d']:c['geo'] for c in comps}; fpname={c['d']:c['fp']['name'] for c in comps}

MOVED={'U3':(24.2,-0.6,0,1),'C11':(21.0,1.9,0,1),'C14':(23.0,1.9,0,1),'C19':(21.0,-0.6,0,1),
 'C12':(18.45,9.4,0,1),
 'FPC1':(21.658,7.2,90,1),'Q3':(24.0,8.3,0,2),'R21':(20.6,8.3,180,2),
 'C29':(21.0,4.3,0,2),'C30':(23.0,4.3,0,2),'C31':(22.6,6.0,0,2)}
P={k:[v['x'],v['y'],v['rot'],v['layer']] for k,v in base.items() if k!='J3'}
for k,v in MOVED.items(): P[k]=list(v)
assert len(P)==81, len(P)

def rot_pt(lx,ly,r,flip):
    if flip: ly=-ly
    c=round(math.cos(math.radians(r))); s=round(math.sin(math.radians(r)))
    return (lx*c-ly*s, lx*s+ly*c)
def bbox(dd):
    x,y,r,layer=P[dd]; b=geo[dd]['body']; flip=1 if layer==2 else 0
    pts=[rot_pt(px,py,r,flip) for px in (b['x0'],b['x1']) for py in (b['y0'],b['y1'])]
    xs=[x+p[0] for p in pts]; ys=[y+p[1] for p in pts]
    return min(xs),min(ys),max(xs),max(ys)
def pads(dd):
    x,y,r,layer=P[dd]; g=geo[dd]; flip=1 if layer==2 else 0
    out=[]
    for p in g['pads']:
        dx,dy=rot_pt(p['x'],p['y'],r,flip); w,h=p['w'],p['h']
        if r%180==90: w,h=h,w
        lys=p.get('ly') or [1]
        eff=set()
        for L in lys:
            eff.add(layer if L==1 else (3-layer))
        out.append(dict(n=str(p['n']),cx=x+dx,cy=y+dy,w=w,h=h,L=eff))
    return out
BB={dd:bbox(dd) for dd in P}; PADS={dd:pads(dd) for dd in P}

NEW=set(MOVED)
viol=[]
def add(k,m): viol.append((k,m))

# pad-vs-pad: only pairs involving a moved/new part (rev5 pairs already DRC-validated)
for a in sorted(P):
    for b in sorted(P):
        if not (a<b): continue
        if a not in NEW and b not in NEW: continue
        for pa in PADS[a]:
            for pb in PADS[b]:
                if not (pa['L']&pb['L']): continue
                gx=max(0,abs(pa['cx']-pb['cx'])-(pa['w']/2+pb['w']/2))
                gy=max(0,abs(pa['cy']-pb['cy'])-(pa['h']/2+pb['h']/2))
                gap=math.hypot(gx,gy)
                if gap<0.2-1e-6: add('PAD','%s.%s x %s.%s gap=%.3f'%(a,pa['n'],b,pb['n'],gap))
# body vs body: only involving NEW and only top/bottom same layer
for a in sorted(P):
    for b in sorted(P):
        if not a<b: continue
        if a not in NEW and b not in NEW: continue
        if P[a][3]!=P[b][3]: continue
        A,B=BB[a],BB[b]
        ox=min(A[2],B[2])-max(A[0],B[0]); oy=min(A[3],B[3])-max(A[1],B[1])
        if ox>0 and oy>0: add('BODY','%s x %s ox=%.2f oy=%.2f'%(a,b,ox,oy))
# FPC keepout top only (x20.0-26.4,y2.5-11.9) - own pads/mech allowed
for dd in P:
    if dd=='FPC1' or P[dd][3]!=1: continue
    A=BB[dd]; ox=min(A[2],26.4)-max(A[0],20.0); oy=min(A[3],11.9)-max(A[1],2.5)
    if ox>0 and oy>0: add('KEEPOUT_TOP','%s ox=%.2f oy=%.2f'%(dd,ox,oy))
# insertion band top, h>=3.0
H={'C0402':0.5,'C0603':0.6,'C1206':0.8,'SOT-23-3':1.1,'SOT-23-6':1.2,'SOT-25-5':1.1,'02':3.3}
for dd in P:
    if P[dd][3]!=1: continue
    A=BB[dd]; ox=min(A[2],20.0)-max(A[0],14.5); oy=min(A[3],12.0)-max(A[1],2.0)
    if ox>0 and oy>0:
        f=fpname[dd]
        h=7.0 if f.startswith('CONN-TH') else (1.5 if 'SW-SMD' in f else 1.0)
        if h>=3.0: add('INSERT_BAND','%s fp=%s h=%.1f'%(dd,f,h))
# bottom parts inside battery projection x-22..18 y-15..15 (new ones only)
for dd in NEW:
    if P[dd][3]!=2: continue
    A=BB[dd]; ox=min(A[2],18)-max(A[0],-22); oy=min(A[3],15)-max(A[1],-15)
    if ox>0 and oy>0: add('BATTERY_NEW','%s ox=%.2f oy=%.2f'%(dd,ox,oy))
# new parts near mounting holes
for dd in P:
    A=BB[dd]
    for cx in(-25.3,25.3):
        nx=min(max(cx,A[0]),A[2]); ny=min(max(16.0,A[1]),A[3])
        if math.hypot(nx-cx,ny-16.0)<1.55: add('MH','%s hole(%.1f,16)'%(dd,cx))
print('=== violations (only involving moved/new parts) ===')
print(Counter(k for k,_ in viol))
for k,m in viol: print(k,'|',m)

rows=[]
for dd in sorted(P):
    x,y,r,layer=P[dd]; A=BB[dd]
    rows.append(dict(d=dd,fp=fpname[dd],x=round(x,3),y=round(y,3),rot=r,layer=layer,
        bb=[round(v,3) for v in A],case_x=round(x+30,3),case_y=round(y+20,3),
        eda_x=round(x+27.5,3),eda_y=round(17.5-y,3),moved=(dd in MOVED)))
json.dump(rows,open('plan_final.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
print('\nwrote plan_final.json',len(rows),'moved',sum(1 for r in rows if r['moved']))
