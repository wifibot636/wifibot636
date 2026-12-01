const out={};const MM=39.3701;
const pcb=(await eda.dmt_Pcb.getAllPcbsInfo())[0];
const tab=await eda.dmt_EditorControl.openDocument(pcb.uuid);const tabId=tab.tabId||tab;
await eda.dmt_EditorControl.activateDocument(tabId);await eda.dmt_EditorControl.waitForDocumentReady(tabId,60000);
const comps=await eda.pcb_PrimitiveComponent.getAll()||[];
const by={};comps.forEach(c=>by[c.getState_Designator()]=c);
async function borderSummary(){
  const d=await eda.pcb_Drc.check(true,false,true)||[];
  const flat=[];(function f(l){for(const e of l||[]){if(Array.isArray(e))f(e);else if(e&&Array.isArray(e.list))f(e.list);else if(e&&e.errorObjType)flat.push(e);}})(d);
  const b=flat.filter(e=>String(e.errorObjType).indexOf('Board Outline')>=0);
  const refs={};b.forEach(e=>{const suf=((e.obj2||{}).suffix||'');const m=suf.match(/([A-Z]+\d+)_/);const r=m?m[1]:'?';refs[r]=(refs[r]||0)+1;});
  return {n:b.length, refs};
}
out.before=await borderSummary();
// SW1 try rot270, keep anchor
if(by['SW1']) await eda.pcb_PrimitiveComponent.modify(by['SW1'],{rotation:270});
await new Promise(r=>setTimeout(r,400));
out.sw1_270=await borderSummary();
// SW8 try rot180 with anchor adjusted to keep dial center board(-11.75,-11.3): anchor=(-11.75,-11.3+2.46)=(-11.75,-8.84)
if(by['SW8']) await eda.pcb_PrimitiveComponent.modify(by['SW8'],{rotation:180,x:-11.75*MM,y:-8.84*MM});
await new Promise(r=>setTimeout(r,400));
out.sw8_180=await borderSummary();
// Q2 move to (-13, 10.5)
if(by['Q2']) await eda.pcb_PrimitiveComponent.modify(by['Q2'],{x:-13*MM,y:10.5*MM});
await new Promise(r=>setTimeout(r,300));
const d2=await eda.pcb_Drc.check(true,false,true)||[];
const flat2=[];(function f(l){for(const e of l||[]){if(Array.isArray(e))f(e);else if(e&&Array.isArray(e.list))f(e.list);else if(e&&e.errorObjType)flat2.push(e);}})(d2);
out.byType={};flat2.forEach(e=>{out.byType[e.errorObjType]=(out.byType[e.errorObjType]||0)+1;});
out.smdPairs=flat2.filter(e=>e.errorObjType==='SMD Pad to SMD Pad').map(e=>((e.obj1||{}).suffix||'')+' | '+((e.obj2||{}).suffix||''));
await eda.pcb_Document.save();
return out;