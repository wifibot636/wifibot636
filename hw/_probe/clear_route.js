const pcb=(await eda.dmt_Pcb.getAllPcbsInfo())[0];
const tab=await eda.dmt_EditorControl.openDocument(pcb.uuid);const tabId=tab.tabId||tab;
await eda.dmt_EditorControl.activateDocument(tabId);await eda.dmt_EditorControl.waitForDocumentReady(tabId,60000);
const lines=await eda.pcb_PrimitiveLine.getAll()||[];
const vias=await eda.pcb_PrimitiveVia.getAll()||[];
// sample nets/widths before clearing
const sample=lines.slice(0,5).map(l=>({net:l.getState_Net&&l.getState_Net(),w:l.getState_LineWidth&&l.getState_LineWidth()}));
let cleared=false,err=null;
try{await eda.pcb_Document.clearRouting();cleared=true;}catch(e){err=e.message;}
let after=0;
try{after=(await eda.pcb_PrimitiveLine.getAll()||[]).length;}catch(e){}
await eda.pcb_Document.save();
return {beforeLines:lines.length,beforeVias:vias.length,sample,cleared,err,afterLines:after};