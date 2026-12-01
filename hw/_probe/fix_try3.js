const out={};const MM=39.3701;
const pcb=(await eda.dmt_Pcb.getAllPcbsInfo())[0];
const tab=await eda.dmt_EditorControl.openDocument(pcb.uuid);const tabId=tab.tabId||tab;
await eda.dmt_EditorControl.activateDocument(tabId);await eda.dmt_EditorControl.waitForDocumentReady(tabId,60000);
const comps=await eda.pcb_PrimitiveComponent.getAll()||[];
const by={};comps.forEach(c=>by[c.getState_Designator()]=c);
const moves={D2:[-12.8,6.8],D5:[13.5,-6.5],C21:[18.5,10.5],Q1:[2,8.5],U3:[24,6]};
for(const k in moves){if(!by[k])continue;await eda.pcb_PrimitiveComponent.modify(by[k],{x:moves[k][0]*MM,y:moves[k][1]*MM});}
await new Promise(r=>setTimeout(r,600));
const d=await eda.pcb_Drc.check(true,false,true)||[];
const flat=[];(function f(l){for(const e of l||[]){if(Array.isArray(e))f(e);else if(e&&Array.isArray(e.list))f(e.list);else if(e&&e.errorObjType)flat.push(e);}})(d);
out.byType={};flat.forEach(e=>{out.byType[e.errorObjType]=(out.byType[e.errorObjType]||0)+1;});
out.smdPairs=flat.filter(e=>e.errorObjType==='SMD Pad to SMD Pad').map(e=>((e.obj1||{}).suffix||'')+' | '+((e.obj2||{}).suffix||''));
const b=flat.filter(e=>String(e.errorObjType).indexOf('Board Outline')>=0);
out.border=b.map(e=>({suffix:(e.obj2||{}).suffix,type:e.errorType,min:(e.errData||{}).minDistance,clear:(e.errData||{}).clearance}));
out.smdTh=flat.filter(e=>e.errorObjType==='SMD Pad to TH Pad').map(e=>((e.obj1||{}).suffix||'')+' | '+((e.obj2||{}).suffix||''));
await eda.pcb_Document.save();
return out;