const MM=39.3701;const FREE=/^(C|R|D|L)\d+$|^(U5|J5|J4|Q2|D5|C13)$/;
const pcb=(await eda.dmt_Pcb.getAllPcbsInfo())[0];
const tab=await eda.dmt_EditorControl.openDocument(pcb.uuid);const tabId=tab.tabId||tab;
await eda.dmt_EditorControl.activateDocument(tabId);await eda.dmt_EditorControl.waitForDocumentReady(tabId,60000);
function flatten(l,out){for(const e of l||[]){if(Array.isArray(e))flatten(e,out);else if(e&&Array.isArray(e.list))flatten(e.list,out);else if(e&&e.errorObjType)out.push(e);}return out;}
function refOf(suffix){const m=String(suffix||'').match(/:\s*([A-Z]+\d+)_/);return m?m[1]:null;}
const comps=await eda.pcb_PrimitiveComponent.getAll()||[];const by={};comps.forEach(c=>by[c.getState_Designator()]=c);
const POS0={};comps.forEach(c=>POS0[c.getState_Designator()]=[c.getState_X(),c.getState_Y()]);
const log=[];let movedTotal=0;
for(let it=0;it<14;it++){
  const errs=flatten(await eda.pcb_Drc.check(true,false,true)||[],[]);
  const bad=errs.filter(e=>e.errorObjType!=='SMD Pad'&&e.errorObjType!=='TH Pad'&&e.errorObjType.indexOf(' to ')>0||e.errorObjType==='Board Outline to SMD Pad');
  let moves=0;
  for(const e of bad){
    const r1=refOf((e.obj1||{}).suffix),r2=refOf((e.obj2||{}).suffix);
    let who=null,other=null;
    if(r1&&FREE.test(r1)){who=r1;other=r2;}else if(r2&&FREE.test(r2)){who=r2;other=r1;}
    if(!who||!other||!by[who]||!by[other])continue;
    const a=by[who],b=by[other];
    let dx=a.getState_X()-b.getState_X(),dy=a.getState_Y()-b.getState_Y();const d=Math.hypot(dx,dy)||1;dx/=d;dy/=d;
    let nx=a.getState_X()+dx*0.35*MM,ny=a.getState_Y()+dy*0.35*MM;
    const lim=26.6*MM,limy=16.6*MM;
    nx=Math.max(-lim,Math.min(lim,nx));ny=Math.max(-limy,Math.min(limy,ny));
    if(Math.hypot(nx-POS0[who][0],ny-POS0[who][1])>2.4*MM)continue;
    await eda.pcb_PrimitiveComponent.modify(a,{x:nx,y:ny});moves++;movedTotal++;
  }
  if(moves===0){log.push('it'+it+': no movable');break;}
  await new Promise(r=>setTimeout(r,400));await eda.pcb_Document.save();
  const after=flatten(await eda.pcb_Drc.check(true,false,true)||[],[]).filter(e=>e.errorObjType!=='SMD Pad'&&e.errorObjType!=='TH Pad');
  log.push('it'+it+': moved '+moves+' remaining '+after.length);
  if(after.length===0)break;
}
const fin=flatten(await eda.pcb_Drc.check(true,false,true)||[],[]);
const o={byType:{},left:[]};fin.forEach(e=>{o.byType[e.errorObjType]=(o.byType[e.errorObjType]||0)+1;});
o.left=fin.filter(e=>e.errorObjType.indexOf(' to ')>0).map(e=>({t:e.errorObjType,o1:(e.obj1||{}).suffix,o2:(e.obj2||{}).suffix}));
o.log=log;o.movedTotal=movedTotal;await eda.pcb_Document.save();const EXP='E:/6_harness/car-edc/hw/car-edc-hw-v1/exports/';const pdf=await eda.pcb_ManufactureData.getPdfFile('car-edc-hw-v1_pcb_v0.3g-rev5', EPCB_PdfOutputMethod.MULTI_PAGE_PDF, {displayAttributesAsMenu:false, showOutlineOnly:false});o.pdfSaved=await eda.sys_FileSystem.saveFileToFileSystem(EXP, pdf, 'car-edc-hw-v1_pcb_v0.3g-rev5.pdf');const pnp=await eda.pcb_ManufactureData.getPickAndPlaceFile('car-edc-hw-v1_CPL_v0.3g-rev5','xlsx','mm');o.pnpSaved=await eda.sys_FileSystem.saveFileToFileSystem(EXP, pnp, 'car-edc-hw-v1_CPL_v0.3g-rev5.xlsx');const rat=await eda.pcb_Document.getRatlines({});o.ratlines=rat&&rat.total;
return o;