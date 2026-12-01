const MM=39.3701;const out={};
const pcb=(await eda.dmt_Pcb.getAllPcbsInfo())[0];
const tab=await eda.dmt_EditorControl.openDocument(pcb.uuid);const tabId=tab.tabId||tab;
await eda.dmt_EditorControl.activateDocument(tabId);await eda.dmt_EditorControl.waitForDocumentReady(tabId,60000);
const MOVES={U3:[-6,12.5]};
const all=await eda.pcb_PrimitiveComponent.getAll()||[];
for(const c of all){const d=c.getState_Designator(); if(MOVES[d]){await eda.pcb_PrimitiveComponent.modify(c,{x:MOVES[d][0]*MM,y:MOVES[d][1]*MM});out[d]=MOVES[d];}}
out.save=await eda.pcb_Document.save();
const d=await eda.pcb_Drc.check(true,false,true)||[];
function flat(errs,list){for(const e of errs||[]){if(Array.isArray(e)){flat(e,list);continue;} if(e&&Array.isArray(e.list)){flat(e.list,list);continue;} if(e&&e.errorObjType)list.push(e);}return list;}
const f=flat(d,[]);
out.total=f.length;
const by={};f.forEach(e=>{by[e.errorObjType]=(by[e.errorObjType]||0)+1});
out.byType=by;
return out;