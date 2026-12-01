const out={};const MM=39.3701;
const pcb=(await eda.dmt_Pcb.getAllPcbsInfo())[0];
const tab=await eda.dmt_EditorControl.openDocument(pcb.uuid);const tabId=tab.tabId||tab;
await eda.dmt_EditorControl.activateDocument(tabId);await eda.dmt_EditorControl.waitForDocumentReady(tabId,60000);
const comps=await eda.pcb_PrimitiveComponent.getAll()||[];
const by={};comps.forEach(c=>by[c.getState_Designator()]=c);
async function border(){
  const d=await eda.pcb_Drc.check(true,false,true)||[];
  const flat=[];(function f(l){for(const e of l||[]){if(Array.isArray(e))f(e);else if(e&&Array.isArray(e.list))f(e.list);else if(e&&e.errorObjType)flat.push(e);}})(d);
  const b=flat.filter(e=>String(e.errorObjType).indexOf('Board Outline')>=0);
  const refs={};const det=[];
  b.forEach(e=>{const suf=((e.obj2||{}).suffix||'');const m=suf.match(/([A-Z]+\d+)_/);const r=m?m[1]:'?';refs[r]=(refs[r]||0)+1;
    det.push({ref:r,suf:suf,pos:e.pos||((e.errData||{}).position)});});
  return {n:b.length,refs,det};
}
// candidate J1 anchor: rot270 at (-24.0,-11.0)mm
await eda.pcb_PrimitiveComponent.modify(by['J1'],{rotation:270,x:-24.0*MM,y:-11.0*MM});
await new Promise(r=>setTimeout(r,500));
out.j1cand=await border();
await eda.pcb_Document.save();
return {j1cand:out.j1cand};