const MM=39.3701;
const pcb=(await eda.dmt_Pcb.getAllPcbsInfo())[0];
const tab=await eda.dmt_EditorControl.openDocument(pcb.uuid);const tabId=tab.tabId||tab;
await eda.dmt_EditorControl.activateDocument(tabId);await eda.dmt_EditorControl.waitForDocumentReady(tabId,60000);
const d=await eda.pcb_Drc.check(true,false,true)||[];
const flat=[];(function f(l){for(const e of l||[]){if(Array.isArray(e))f(e);else if(e&&Array.isArray(e.list))f(e.list);else if(e&&e.errorObjType)flat.push(e);}})(d);
const bad=flat.filter(e=>e.errorObjType!=='SMD Pad to SMD Pad' && (e.errorObjType.indexOf('Hole')>=0||e.errorObjType.indexOf('Slot')>=0||e.errorObjType.indexOf('TH Pad')>=0));
const out=bad.map(e=>({t:e.errorObjType,o1:(e.obj1||{}).suffix,o2:(e.obj2||{}).suffix,pos:e.pos,min:(e.errData||{}).minDistance}));
const pads=await eda.pcb_PrimitivePad.getAll()||[];
const byId={};pads.forEach(p=>byId[p.getState_PrimitiveId()]=p);
const sw1=[];for(const p of pads){const n=p.getState_Net?p.getState_Net():'';if(String(n)==='GND'){const x=p.getState_X()/MM,y=p.getState_Y()/MM;if(x<-21&&y>-10&&y<1)sw1.push({x:+x.toFixed(2),y:+y.toFixed(2)});}}
return {count:out.length,items:out.slice(0,30),sw1gnd:sw1};