const MM=39.3701;
const pcb=(await eda.dmt_Pcb.getAllPcbsInfo())[0];
const tab=await eda.dmt_EditorControl.openDocument(pcb.uuid);const tabId=tab.tabId||tab;
await eda.dmt_EditorControl.activateDocument(tabId);await eda.dmt_EditorControl.waitForDocumentReady(tabId,60000);
const pads=await eda.pcb_PrimitivePad.getAll()||[];
function near(net,xr,yr){return pads.filter(p=>{const n=String(p.getState_Net?p.getState_Net():'');const x=p.getState_X()/MM,y=p.getState_Y()/MM;return n===net&&x>=xr[0]&&x<=xr[1]&&y>=yr[0]&&y<=yr[1];}).map(p=>[+(p.getState_X()/MM).toFixed(2),+(p.getState_Y()/MM).toFixed(2)]);}
function flatten(l,out){for(const e of l||[]){if(Array.isArray(e))flatten(e,out);else if(e&&Array.isArray(e.list))flatten(e.list,out);else if(e&&e.errorObjType)out.push(e);}return out;}
const errs=flatten(await eda.pcb_Drc.check(true,false,true)||[],[]);
const border=errs.filter(e=>e.errorObjType==='Board Outline to SMD Pad').map(e=>({o2:(e.obj2||{}).suffix,min:(e.errData||{}).minDistance,pos:e.pos}));
const swclk=near('SWCLK',[-30,-20],[-8,8]);
const gnd=near('GND',[-30,-20],[-8,1]);
return {border,swclk,gnd};