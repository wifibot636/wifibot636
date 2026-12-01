const MM=39.3701;
const pcb=(await eda.dmt_Pcb.getAllPcbsInfo())[0];
const tab=await eda.dmt_EditorControl.openDocument(pcb.uuid);const tabId=tab.tabId||tab;
await eda.dmt_EditorControl.activateDocument(tabId);await eda.dmt_EditorControl.waitForDocumentReady(tabId,60000);
const comps=await eda.pcb_PrimitiveComponent.getAll()||[];const by={};comps.forEach(c=>by[c.getState_Designator()]=c);
const delIds=[];if(by['SW11'])delIds.push(by['SW11'].getState_PrimitiveId());if(by['J6'])delIds.push(by['J6'].getState_PrimitiveId());
if(delIds.length)await eda.pcb_PrimitiveComponent.delete(delIds);
await eda.pcb_PrimitiveComponent.modify(by['SW8'],{x:-11.75*MM,y:-8.84*MM,rotation:270});
await eda.pcb_PrimitiveComponent.modify(by['Q1'],{x:17.5*MM,y:6.5*MM});
await new Promise(r=>setTimeout(r,600));
await eda.pcb_Document.save();
function flatten(l,out){for(const e of l||[]){if(Array.isArray(e))flatten(e,out);else if(e&&Array.isArray(e.list))flatten(e.list,out);else if(e&&e.errorObjType)out.push(e);}return out;}
const errs=flatten(await eda.pcb_Drc.check(true,false,true)||[],[]);
const o={n:errs.length,byType:{},left:[]};errs.forEach(e=>{o.byType[e.errorObjType]=(o.byType[e.errorObjType]||0)+1;});
o.left=errs.filter(e=>e.errorObjType.indexOf(' to ')>0||e.errorObjType==='Board Outline to SMD Pad').map(e=>({t:e.errorObjType,o1:(e.obj1||{}).suffix,o2:(e.obj2||{}).suffix}));
o.cnt=(await eda.pcb_PrimitiveComponent.getAll()||[]).length;
return o;