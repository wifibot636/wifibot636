const pcb=(await eda.dmt_Pcb.getAllPcbsInfo())[0];
const tab=await eda.dmt_EditorControl.openDocument(pcb.uuid);const tabId=tab.tabId||tab;
await eda.dmt_EditorControl.activateDocument(tabId);await eda.dmt_EditorControl.waitForDocumentReady(tabId,60000);
await new Promise(r=>setTimeout(r,1200));
const save=await eda.pcb_Document.save();
const lines=await eda.pcb_PrimitiveLine.getAll()||[];
const vias=await eda.pcb_PrimitiveVia.getAll()||[];
function flatten(l,o){for(const e of l||[]){if(Array.isArray(e))flatten(e,o);else if(e&&Array.isArray(e.list))flatten(e.list,o);else if(e&&e.errorObjType)o.push(e);}return o;}
const errs=flatten(await eda.pcb_Drc.check(true,false,true)||[],[]);
const by={};errs.forEach(e=>{by[e.errorObjType]=(by[e.errorObjType]||0)+1;});
const rat=await eda.pcb_Document.getRatlines({});
return {save,lines:lines.length,vias:vias.length,byType:by,ratlines:rat&&rat.total};