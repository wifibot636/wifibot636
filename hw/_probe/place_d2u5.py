import json, io, math

P = r"E:\6_harness\car-edc\hw\_probe\now_positions.json"
raw = io.open(P, encoding="utf-8-sig").read()
raw = raw[raw.index("{"): raw.rindex("}") + 1]
js = json.loads(raw)
comps = js["value"]["comps"]

FULL = {
 "U1":(7.6,8.45),"U2":(6.7,7.1),"U3":(3.6,3.7),"U4":(3.5,4.0),"U5":(3.8,3.6),"U6":(2.6,2.6),
 "Q1":(3.8,5.8),"Q2":(3.3,3.3),"Y1":(6.9,3.95),"J1":(11.57,8.29),"J3":(21.0,2.8),
 "J5":(13.25,5.61),"J6":(7.8,5.9),"JP1":(7.8,5.9),"JP2":(7.8,5.9),"SW1":(5.58,8.07),
 "SW6":(5.35,7.0),"SW7":(5.35,7.0),"SW9":(13.1,6.1),"SW10":(13.1,6.1),"SW8":(14.75,14.7),
 "SW11":(13.9,12.4),"J2":(5.33,7.65),"J4":(5.33,7.65),
}
SMALL = {"0402":(1.9,1.1),"0603":(2.2,1.4),"0805":(2.4,1.6)}

def dev_size(ref, dev):
    if dev in FULL: return FULL[dev]
    if dev in ("KT-0603R","KT-0603B"): return (2.4,1.6)
    if dev == "KT-0805G": return (2.4,1.6)
    if dev == "SS14": return (4.0,2.6)
    if dev in ("CL10A106KP8NNNC","CL10A475KO8NNNC"): return (2.4,1.6)
    return (2.2,1.4)

occ = []
for c in comps:
    if c["ref"] in ("D2","U5"):
        continue
    w,h = dev_size(c["ref"], c["ref"])
    occ.append((c["x"],c["y"],w/2+0.35,h/2+0.35))

CIRCLES=[(-11.75,-11.3,7.9),(25.3,16,2.4),(-25.3,16,2.4)]

def free(x,y,w,h):
    if abs(x)+w/2 > 26.8 or abs(y)+h/2 > 16.8: return False
    for cx,cy,r in CIRCLES:
        if math.hypot(x-cx,y-cy) < r+max(w,h)/2: return False
    for ox,oy,ow,oh in occ:
        if abs(x-ox) < w/2+ow and abs(y-oy) < h/2+oh: return False
    return True

def best(dev, want):
    w,h = dev_size("X", dev)
    bestc=None
    for gx in [i*0.5 for i in range(-54,55)]:
        for gy in [i*0.5 for i in range(-35,36)]:
            if not free(gx,gy,w,h): continue
            d=math.hypot(gx-want[0],gy-want[1])
            if bestc is None or d<bestc[0]: bestc=(d,gx,gy)
    return bestc

d2 = best("KT-0603R", (-14.2, 6.6))
u5 = best("U5", (-16.0, 8.5))
print("D2", d2, "U5", u5)

js_out = '''const MM=39.3701;
const comps=await eda.pcb_PrimitiveComponent.getAll()||[];const by={};comps.forEach(c=>by[c.getState_Designator()]=c);
await eda.pcb_PrimitiveComponent.modify(by['D2'],{x:%f*MM,y:%f*MM});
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
''' % (d2[1], d2[2], u5[1], u5[2])
io.open(r"E:\6_harness\car-edc\hw\_probe\fix_rev5d.js", "w", encoding="utf-8").write(js_out)
print("wrote fix_rev5d.js")
