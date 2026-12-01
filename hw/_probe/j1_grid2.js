const out={best:null,grid:[]};const MM=39.3701;
const pcb=(await eda.dmt_Pcb.getAllPcbsInfo())[0];
const tab=await eda.dmt_EditorControl.openDocument(pcb.uuid);const tabId=tab.tabId||tab;
await eda.dmt_EditorControl.activateDocument(tabId);await eda.dmt_EditorControl.waitForDocumentReady(tabId,60000);
const comps=await eda.pcb_PrimitiveComponent.getAll()||[];
const by={};comps.forEach(c=>by[c.getState_Designator()]=c);
async function j1errs(rot,x,y){
  await eda.pcb_PrimitiveComponent.modify(by['J1'],{rotation:rot,x:x*MM,y:y*MM});
  await new Promise(r=>setTimeout(r,280));
  const d=await eda.pcb_Drc.check(true,false,true)||[];
  const flat=[];(function f(l){for(const e of l||[]){if(Array.isArray(e))f(e);else if(e&&Array.isArray(e.list))f(e.list);else if(e&&e.errorObjType)flat.push(e);}})(d);
  const b=flat.filter(e=>String(e.errorObjType).indexOf('Board Outline')>=0);
  return b.filter(e=>((e.obj2||{}).suffix||'').indexOf('J1_')>=0).length;
}
for(const rot of [0,90,180,270]){
  for(const x of [-27.5,-25.5,-23.5,-21.5]){
    const n=await j1errs(rot,x,-13.5);
    out.grid.push([rot,x,-13.5,n]);
    if(!out.best||n<out.best[3]) out.best=[rot,x,-13.5,n];
  }
}
// refine best around y
const br=out.best;
for(const y of [-15,-14,-12,-11,-10]){
  const n=await j1errs(br[0],br[1],y);
  out.grid.push([br[0],br[1],y,n]);
  if(n<out.best[3]) out.best=[br[0],br[1],y,n];
}
out.bestN=out.best[3];
await eda.pcb_PrimitiveComponent.modify(by['J1'],{rotation:270,x:-27.5*MM,y:-13.5*MM});
await eda.pcb_Document.save();
return out;