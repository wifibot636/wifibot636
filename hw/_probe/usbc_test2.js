const out={};const LIB='0819f05c4eef4c71ace90d822a990e87';const MM=39.3701;
const pcb=(await eda.dmt_Pcb.getAllPcbsInfo())[0];
const tab=await eda.dmt_EditorControl.openDocument(pcb.uuid);const tabId=tab.tabId||tab;
await eda.dmt_EditorControl.activateDocument(tabId);await eda.dmt_EditorControl.waitForDocumentReady(tabId,60000);
async function borderFor(des){
  const dr=await eda.pcb_Drc.check(true,false,true)||[];
  const flat=[];(function f(l){for(const e of l||[]){if(Array.isArray(e))f(e);else if(e&&Array.isArray(e.list))f(e.list);else if(e&&e.errorObjType)flat.push(e);}})(dr);
  const mine=flat.filter(e=>String(e.errorObjType).indexOf('Board Outline')>=0 && ((e.obj2||{}).suffix||'').indexOf(des+'_')>=0);
  return {n:mine.length,refs:mine.map(e=>(e.obj2||{}).suffix)};
}
const tests=[['C9900016186','DXC',-22.5,-13.5,270],['C9900238837','C16D',-22.5,-13.5,270],['C9900000202','C16E',-22.5,-13.5,270]];
const res=[];
for(const [cp,des,x,y,rot] of tests){
  const dev=await eda.lib_Device.getByLcscIds([cp],LIB);const d=Array.isArray(dev)?dev[0]:dev;
  const id=await eda.pcb_PrimitiveComponent.create({libraryUuid:LIB,uuid:d.uuid},1,x*MM,y*MM,rot);
  await new Promise(r=>setTimeout(r,300));
  await eda.pcb_PrimitiveComponent.modify(id,{designator:des});
  await new Promise(r=>setTimeout(r,400));
  res.push({cp:cp,pos:[x,y,rot],border:await borderFor(des)});
  await eda.pcb_PrimitiveComponent.delete(id);await new Promise(r=>setTimeout(r,300));
}
await eda.pcb_Document.save();return {res:res};