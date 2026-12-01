const out={tests:[]};const MM=39.3701;
const pcb=(await eda.dmt_Pcb.getAllPcbsInfo())[0];
const tab=await eda.dmt_EditorControl.openDocument(pcb.uuid);const tabId=tab.tabId||tab;
await eda.dmt_EditorControl.activateDocument(tabId);await eda.dmt_EditorControl.waitForDocumentReady(tabId,60000);
const comps=await eda.pcb_PrimitiveComponent.getAll()||[];
const by={};comps.forEach(c=>by[c.getState_Designator()]=c);
async function tryJ1(rot,x,y){
  await eda.pcb_PrimitiveComponent.modify(by['J1'],{rotation:rot,x:x*MM,y:y*MM});
  await new Promise(r=>setTimeout(r,350));
  const d=await eda.pcb_Drc.check(true,false,true)||[];
  const flat=[];(function f(l){for(const e of l||[]){if(Array.isArray(e))f(e);else if(e&&Array.isArray(e.list))f(e.list);else if(e&&e.errorObjType)flat.push(e);}})(d);
  const b=flat.filter(e=>String(e.errorObjType).indexOf('Board Outline')>=0);
  const j1=b.filter(e=>((e.obj2||{}).suffix||'').indexOf('J1_')>=0).length;
  return j1;
}
for(const rot of [90,270]){
  for(const x of [-27.5,-26.5,-25.5,-24.5,-23.5]){
    const n=await tryJ1(rot,x,-13.5);
    out.tests.push({rot:rot,x:x,n:n});
  }
}
// restore to mech anchor
await eda.pcb_PrimitiveComponent.modify(by['J1'],{rotation:270,x:-27.5*MM,y:-13.5*MM});
await eda.pcb_Document.save();
return out;