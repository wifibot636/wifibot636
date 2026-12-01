# -*- coding: utf-8 -*-
import json,sys,math,os,datetime
sys.stdout.reconfigure(encoding='utf-8')
# 1) 位置回读 vs 计划
p24=json.load(open('p24_out.txt',encoding='utf-8-sig'))['value']
back=p24['readback']; plan={r['d']:r for r in json.load(open('plan_final.json',encoding='utf-8'))}
print('readback n',len(back),'plan n',len(plan))
bad=[]
for d,r in plan.items():
    b=back.get(d)
    if not b: bad.append((d,'MISSING')); continue
    dx=abs(b['x']-r['x']); dy=abs(b['y']-r['y'])
    if dx>0.02 or dy>0.02 or int(b['rot'])%360!=int(r['rot'])%360 or int(b['layer'])!=int(r['layer']):
        bad.append((d,round(dx,3),round(dy,3),b['rot'],r['rot'],b['layer'],r['layer']))
print('position mismatches:',len(bad))
for x in bad[:20]: print(' ',x)
# 2) 落盘状态
base=r'E:\6_harness\car-edc\hw\car-edc-hw-v1'
for p in [r'\pcb\PCB1.epcb2', r'\car-edc-hw-v1.eprj3']:
    f=base+p
    st=os.stat(f)
    print(os.path.basename(f), st.st_size,'B', datetime.datetime.fromtimestamp(st.st_mtime).strftime('%H:%M:%S'))
# 3) 变化清单：相对 rev5 CSV
import csv
rev5={}
with open(base+r'\exports\car-edc-hw-v1_layout-v0.3g-rev5.csv',encoding='utf-8-sig') as f:
    for row in csv.DictReader(f):
        rev5[row['Ref']]=(float(row['Board_X(mm)']),float(row['Board_Y(mm)']),int(row['Rot']),row['Side'].strip())
print('\n--- 变化清单 ---')
for d,r in sorted(plan.items()):
    if d in rev5:
        x0,y0,r0,s0=rev5[d]
        if abs(x0-r['x'])>0.005 or abs(y0-r['y'])>0.005 or r0!=r['rot'] or (s0=='F')!=(r['layer']==1):
            print('MOVED %-5s rev5(%7.2f,%6.2f) rot%-3d %s -> (%7.2f,%6.2f) rot%-3d L%d  d=%.2fmm '%(
                d,x0,y0,r0,s0,r['x'],r['y'],r['rot'],r['layer'],math.hypot(r['x']-x0,r['y']-y0)))
    else:
        print('NEW   %-5s (%7.2f,%6.2f) rot%-3d L%d  case(%7.2f,%6.2f)'%(d,r['x'],r['y'],r['rot'],r['layer'],r['case_x'],r['case_y']))
print('REMOVED: J3')
