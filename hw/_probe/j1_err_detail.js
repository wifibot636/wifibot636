const out={};
const pcb=(await eda.dmt_Pcb.getAllPcbsInfo())[0];
const tab=await eda.dmt_EditorControl.openDocument(pcb.uuid);const tabId=tab.tabId||tab;
await eda.dmt_EditorControl.activateDocument(tabId);await eda.dmt_EditorControl.waitForDocumentReady(tabId,60000);
const d=await eda.pcb_Drc.check(true,false,true)||[];
const flat=[];(function f(l){for(const e of l||[]){if(Array.isArray(e))f(e);else if(e&&Array.isArray(e.list))f(e.list);else if(e&&e.errorObjType)flat.push(e);}})(d);
const b=flat.filter(e=>String(e.errorObjType).indexOf('Board Outline')>=0 && ((e.obj2||{}).suffix||'').indexOf('J1_')>=0);
out.n=b.length;
out.one=b[0];
const pads=await eda.pcb_PrimitivePad.getAll()||[];
const id=((b[0].errData||{}).obj2);
out.padId=id;
out.pad=id?pads.filter(p=>(p.getState_PrimitiveId?p.getState_PrimitiveId():'')===id).map(p=>[p.getState_X(),p.getState_Y(),(p.getState_Net?p.getState_Net():'')]):null;
// also all J1 pad ids from suffix map impossible; return first 5 errs minimal
out.list=b.slice(0,5).map(e=>({suffix:(e.obj2||{}).suffix,obj2:(e.errData||{}).obj2,min:(e.errData||{}).minDistance,clr:(e.errData||{}).clearance,pos:e.pos}));
return out;