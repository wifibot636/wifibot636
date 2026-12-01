const out={};const LIB='0819f05c4eef4c71ace90d822a990e87';const MM=39.3701;
const pcb=(await eda.dmt_Pcb.getAllPcbsInfo())[0];
const tab=await eda.dmt_EditorControl.openDocument(pcb.uuid);const tabId=tab.tabId||tab;
await eda.dmt_EditorControl.activateDocument(tabId);await eda.dmt_EditorControl.waitForDocumentReady(tabId,60000);
const cands=[['C9900016186','DX07'],['C9900000202','C16A'],['C9900238837','C16B']];
for(const [cp,des] of cands){
  const dev=await eda.lib_Device.getByLcscIds([cp],LIB);const d=Array.isArray(dev)?dev[0]:dev;
  const id=await eda.pcb_PrimitiveComponent.create({libraryUuid:LIB,uuid:d.uuid},1,0*MM,5*MM,0);
  await new Promise(r=>setTimeout(r,300));
  await eda.pcb_PrimitiveComponent.modify(id,{designator:des});
  await new Promise(r=>setTimeout(r,300));
  const dr=await eda.pcb_Drc.check(true,false,true)||[];
  const flat=[];(function f(l){for(const e of l||[]){if(Array.isArray(e))f(e);else if(e&&Array.isArray(e.list))f(e.list);else if(e&&e.errorObjType)flat.push(e);}})(dr);
  const mine=flat.filter(e=>JSON.stringify(e.obj2||{}).indexOf(des+'_')>=0);
  const kinds={};mine.forEach(e=>{kinds[e.errorObjType]=(kinds[e.errorObjType]||0)+1;});
  out[cp]={des:des,kinds:kinds,total:mine.length,
    sameFoot:mine.filter(e=>String(e.errorType).indexOf('same footprint')>=0).map(e=>(e.obj2||{}).suffix).slice(0,6)};
  await eda.pcb_PrimitiveComponent.delete(id);
  await new Promise(r=>setTimeout(r,300));
}
await eda.pcb_Document.save();
return out;