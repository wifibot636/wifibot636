const out={};
const pcb=(await eda.dmt_Pcb.getAllPcbsInfo())[0];
const tab=await eda.dmt_EditorControl.openDocument(pcb.uuid);const tabId=tab.tabId||tab;
await eda.dmt_EditorControl.activateDocument(tabId);await eda.dmt_EditorControl.waitForDocumentReady(tabId,60000);
const d=await eda.pcb_Drc.check(true,false,true)||[];
const flat=[];(function f(l){for(const e of l||[]){if(Array.isArray(e))f(e);else if(e&&Array.isArray(e.list))f(e.list);else if(e&&e.errorObjType)flat.push(e);}})(d);
const b=flat.filter(e=>String(e.errorObjType).indexOf('Board Outline')>=0);
out.rows=b.map(e=>({ref:((e.obj2||{}).suffix||''), type:e.errorType, obj1:(e.errData||{}).obj1Type, obj1suf:(e.errData||{}).obj1Suffix,
  min:(e.errData||{}).minDistance, clear:(e.errData||{}).clearance, same:(e.errData||{}).isInSameComponent}));
out.byType={};b.forEach(e=>{const k=e.errorType+' | obj1='+((e.errData||{}).obj1Type)+' | same='+((e.errData||{}).isInSameComponent);out.byType[k]=(out.byType[k]||0)+1;});
return out;