const MM=39.3701;
const pcb=(await eda.dmt_Pcb.getAllPcbsInfo())[0];
const tab=await eda.dmt_EditorControl.openDocument(pcb.uuid);const tabId=tab.tabId||tab;
await eda.dmt_EditorControl.activateDocument(tabId);await eda.dmt_EditorControl.waitForDocumentReady(tabId,60000);
const comps=await eda.pcb_PrimitiveComponent.getAll()||[];const by={};comps.forEach(x=>by[x.getState_Designator()]=x);
const mv={D5:[18.5,-6.5],C13:[15.8,12.5],Q1:[9,8]};
for(const k in mv){if(by[k])await eda.pcb_PrimitiveComponent.modify(by[k],{x:mv[k][0]*MM,y:mv[k][1]*MM});}
await new Promise(r=>setTimeout(r,500));
await eda.pcb_Document.save();
const d=await eda.pcb_Drc.check(true,false,true)||[];
const flat=[];(function f(l){for(const e of l||[]){if(Array.isArray(e))f(e);else if(e&&Array.isArray(e.list))f(e.list);else if(e&&e.errorObjType)flat.push(e);}})(d);
const o={byType:{},smd:[],border:[]};flat.forEach(e=>{o.byType[e.errorObjType]=(o.byType[e.errorObjType]||0)+1;});
o.smd=flat.filter(e=>e.errorObjType==='SMD Pad to SMD Pad').map(e=>((e.obj1||{}).suffix||'')+' | '+((e.obj2||{}).suffix||''));
o.border=flat.filter(e=>String(e.errorObjType).indexOf('Board Outline')>=0).map(e=>(e.obj2||{}).suffix);
return o;