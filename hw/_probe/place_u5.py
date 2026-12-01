import json, io, math
raw = io.open(r"E:\6_harness\car-edc\hw\_probe\now_positions.json", encoding="utf-8-sig").read()
raw = raw[raw.index("{"): raw.rindex("}")+1]
comps = json.loads(raw)["value"]["comps"]
SIZE = {"U1":(7.6,8.45),"U2":(6.7,7.1),"U3":(3.6,3.7),"U4":(3.5,4.0),"U5":(3.8,3.6),"U6":(2.6,2.6),
 "Q1":(3.8,5.8),"Q2":(3.3,3.3),"Y1":(6.9,3.95),"J1":(9.25,8.44),"J3":(21.0,2.8),"J5":(13.25,5.61),
 "JP1":(7.8,5.9),"JP2":(7.8,5.9),"SW1":(8.07,5.58),"SW6":(5.35,7.0),"SW7":(5.35,7.0),
 "SW9":(13.1,6.1),"SW10":(13.1,6.1),"SW8":(14.75,14.7),"J2":(5.33,7.65),"J4":(5.33,7.65),"D6":(4.0,2.6)}
def sz(c):
    w,h = SIZE.get(c["ref"], (2.2,1.4))
    if int(c.get("rot",0)) % 180 == 90:
        w,h = h,w
    return w,h
occ=[]
for c in comps:
    if c["ref"]=="U5": continue
    w,h=sz(c)
    occ.append((c["x"],c["y"],w/2+0.35,h/2+0.35))
CIR=[(-11.75,-11.3,7.9),(25.3,16,2.4),(-25.3,16,2.4)]
def free(x,y,w,h):
    if abs(x)+w/2>26.8 or abs(y)+h/2>16.8: return False
    for cx,cy,r in CIR:
        if math.hypot(x-cx,y-cy)<r+max(w,h)/2: return False
    for ox,oy,ow,oh in occ:
        if abs(x-ox)<w/2+ow and abs(y-oy)<h/2+oh: return False
    return True
w,h=3.8,3.6
best=None
for gx in [i*0.5 for i in range(-53,54)]:
    for gy in [i*0.5 for i in range(-34,35)]:
        if not free(gx,gy,w,h): continue
        d=math.hypot(gx-(-15.0),gy-8.0)
        if best is None or d<best[0]: best=(d,gx,gy)
print("U5 ->", best)
js='''const MM=39.3701;
const comps=await eda.pcb_PrimitiveComponent.getAll()||[];const by={};comps.forEach(c=>by[c.getState_Designator()]=c);
await eda.pcb_PrimitiveComponent.modify(by['U5'],{x:%f*MM,y:%f*MM});
await new Promise(r=>setTimeout(r,600));await eda.pcb_Document.save();
function flatten(l,o){for(const e of l||[]){if(Array.isArray(e))flatten(e,o);else if(e&&Array.isArray(e.list))flatten(e.list,o);else if(e&&e.errorObjType)o.push(e);}return o;}
const errs=flatten(await eda.pcb_Drc.check(true,false,true)||[],[]);
const t={};errs.forEach(e=>{t[e.errorObjType]=(t[e.errorObjType]||0)+1;});
const left=errs.filter(e=>e.errorObjType.indexOf(' to ')>0).map(e=>({t:e.errorObjType,o1:(e.obj1||{}).suffix,o2:(e.obj2||{}).suffix}));
const EXP='E:/6_harness/car-edc/hw/car-edc-hw-v1/exports/';
const pdf=await eda.pcb_ManufactureData.getPdfFile('car-edc-hw-v1_pcb_v0.3g-rev5', EPCB_PdfOutputMethod.MULTI_PAGE_PDF, {displayAttributesAsMenu:false, showOutlineOnly:false});
const pdfSaved=await eda.sys_FileSystem.saveFileToFileSystem(EXP, pdf, 'car-edc-hw-v1_pcb_v0.3g-rev5.pdf');
const pnp=await eda.pcb_ManufactureData.getPickAndPlaceFile('car-edc-hw-v1_CPL_v0.3g-rev5','xlsx','mm');
const pnpSaved=await eda.sys_FileSystem.saveFileToFileSystem(EXP, pnp, 'car-edc-hw-v1_CPL_v0.3g-rev5.xlsx');
const rat=await eda.pcb_Document.getRatlines({});
return {byType:t,left,save:true,pdfSaved,pnpSaved,ratlines:rat&&rat.total};
''' % (best[1], best[2])
io.open(r"E:\6_harness\car-edc\hw\_probe\fix_rev5e.js","w",encoding="utf-8").write(js)