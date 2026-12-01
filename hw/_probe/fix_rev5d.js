const MM=39.3701;
const comps=await eda.pcb_PrimitiveComponent.getAll()||[];const by={};comps.forEach(c=>by[c.getState_Designator()]=c);
await eda.pcb_PrimitiveComponent.modify(by['D2'],{x:-14.000000*MM,y:7.000000*MM});
await eda.pcb_PrimitiveComponent.modify(by['U5'],{x:-24.000000*MM,y:6.500000*MM});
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
