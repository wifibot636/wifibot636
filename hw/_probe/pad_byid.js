const out={};
const pcb=(await eda.dmt_Pcb.getAllPcbsInfo())[0];
const tab=await eda.dmt_EditorControl.openDocument(pcb.uuid);const tabId=tab.tabId||tab;
await eda.dmt_EditorControl.activateDocument(tabId);await eda.dmt_EditorControl.waitForDocumentReady(tabId,60000);
const pads=await eda.pcb_PrimitivePad.getAll()||[];
const ids=['41e3b4e6774967cbe24','41e3b4e6774967cbe23','41e3b4e6774967cbe22'];
out.bylookup=pads.length;
for(const id of ids){const p=pads.find(q=>q.getState_PrimitiveId&&q.getState_PrimitiveId()===id);out[id]=p?{x:p.getState_X(),y:p.getState_Y(),net:p.getState_Net?p.getState_Net():''}:'nf';}
// also list all pads with x<-900mil
const left=pads.filter(p=>p.getState_X()<-900);
out.leftN=left.length;
out.left=left.slice(0,12).map(p=>[p.getState_X().toFixed(1),p.getState_Y().toFixed(1),p.getState_Net?p.getState_Net():'']);
// J1 comp state
const comps=await eda.pcb_PrimitiveComponent.getAll()||[];
const j1=comps.filter(c=>c.getState_Designator()==='J1')[0];
out.j1=j1?[j1.getState_X(),j1.getState_Y(),j1.getState_Rotation()]:'nf';
return out;