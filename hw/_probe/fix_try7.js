const MM=39.3701;
const pcb=(await eda.dmt_Pcb.getAllPcbsInfo())[0];
const tab=await eda.dmt_EditorControl.openDocument(pcb.uuid);const tabId=tab.tabId||tab;
await eda.dmt_EditorControl.activateDocument(tabId);await eda.dmt_EditorControl.waitForDocumentReady(tabId,60000);
const comps=await eda.pcb_PrimitiveComponent.getAll()||[];const by={};comps.forEach(x=>by[x.getState_Designator()]=x);
const mv={SW8:[-11.75,-8.84,0],U5:[-19,1,null],SW11:[-15,-6,null],D5:[13,-4.5,null],Q1:[3,6,null],J4:[20,-1,null]};
for(const k in mv){const c=by[k];if(!c)continue;const o={x:mv[k][0]*MM,y:mv[k][1]*MM};if(mv[k][2]!==null)o.rotation=mv[k][2];await eda.pcb_PrimitiveComponent.modify(c,o);}
await new Promise(r=>setTimeout(r,600));
await eda.pcb_Document.save();
const d=await eda.pcb_Drc.check(true,false,true)||[];
const flat=[];(function f(l){for(const e of l||[]){if(Array.isArray(e))f(e);else if(e&&Array.isArray(e.list))f(e.list);else if(e&&e.errorObjType)flat.push(e);}})(d);
const o={byType:{},pairs:[]};flat.forEach(e=>{o.byType[e.errorObjType]=(o.byType[e.errorObjType]||0)+1;});
o.pairs=flat.filter(e=>e.errorObjType.indexOf('Pad')>=0&&e.errorObjType.indexOf(' to ')>0).map(e=>({t:e.errorObjType,o1:(e.obj1||{}).suffix,o2:(e.obj2||{}).suffix,same:(e.errData||{}).isInSameComponent}));
return o;