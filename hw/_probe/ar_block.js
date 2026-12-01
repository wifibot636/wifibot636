const t0=Date.now();
const pcb=(await eda.dmt_Pcb.getAllPcbsInfo())[0];
const tab=await eda.dmt_EditorControl.openDocument(pcb.uuid);const tabId=tab.tabId||tab;
await eda.dmt_EditorControl.activateDocument(tabId);await eda.dmt_EditorControl.waitForDocumentReady(tabId,60000);
try{await eda.pcb_Document.zoomToBoardOutline();}catch(e){}
await new Promise(r=>setTimeout(r,1000));
let res=null,err=null;
try{res=await eda.pcb_Document.autoRouting({layers:[1,2], cornerStyle:EPCB_AutoRoutingCornerStyle.DEGREE_45, optimization:EPCB_AutoRoutingOptimization.COMPLETION});}catch(e){err=e.message;}
await new Promise(r=>setTimeout(r,800));
await eda.pcb_Document.save();
function flatten(l,o){for(const e of l||[]){if(Array.isArray(e))flatten(e,o);else if(e&&Array.isArray(e.list))flatten(e.list,o);else if(e&&e.errorObjType)o.push(e);}return o;}
const errs=flatten(await eda.pcb_Drc.check(true,false,true)||[],[]);
const by={};errs.forEach(e=>{by[e.errorObjType]=(by[e.errorObjType]||0)+1;});
const rat=await eda.pcb_Document.getRatlines({});
return {res:res===undefined?'undefined':JSON.stringify(res).slice(0,200),err,durationMs:Date.now()-t0,byType:by,ratlines:rat&&rat.total};