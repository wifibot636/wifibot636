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
  const refs={};b.forEach(e=>{const suf=((e.obj2||{}).suffix||'');const m=suf.match(/([A-Z]+\d+)_/);const r=m?m[1]:'?';refs[r]=(refs[r]||0)+1;});
  return {n:b.length,refs};
}
// restore J1 to mech anchor
await eda.pcb_PrimitiveComponent.modify(by['J1'],{rotation:270,x:-27.5*MM,y:-13.5*MM});
// SW1 move +0.3mm x only
const sw1x=by['SW1'].getState_X(), sw1y=by['SW1'].getState_Y();
await eda.pcb_PrimitiveComponent.modify(by['SW1'],{x:sw1x+0.3*MM});
// J2 move -1.7mm y (inward) -> was board y 16.5; body extends past top edge
const j2x=by['J2'].getState_X(), j2y=by['J2'].getState_Y();
await eda.pcb_PrimitiveComponent.modify(by['J2'],{y:j2y-1.7*MM});
// D6 move +0.2 y? just shift x inward 0.2
const d6x=by['D6'].getState_X(), d6y=by['D6'].getState_Y();
await eda.pcb_PrimitiveComponent.modify(by['D6'],{x:d6x+0.25*MM});
await new Promise(r=>setTimeout(r,600));
out.after=await border();
out.pos={sw1:[by['SW1'].getState_X().toFixed(1),sw1y.toFixed(1)],j2:[j2x.toFixed(1),(j2y-1.7*MM).toFixed(1)],d6:[(d6x+0.25*MM).toFixed(1),d6y.toFixed(1)],j1:[by['J1'].getState_X().toFixed(1),by['J1'].getState_Y().toFixed(1),by['J1'].getState_Rotation()],sw8:[by['SW8'].getState_X().toFixed(1),by['SW8'].getState_Y().toFixed(1),by['SW8'].getState_Rotation()]};
await eda.pcb_Document.save();
return out;