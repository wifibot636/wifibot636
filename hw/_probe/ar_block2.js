const pcb=(await eda.dmt_Pcb.getAllPcbsInfo())[0];
const tab=await eda.dmt_EditorControl.openDocument(pcb.uuid);const tabId=tab.tabId||tab;
await eda.dmt_EditorControl.activateDocument(tabId);await eda.dmt_EditorControl.waitForDocumentReady(tabId,60000);
let res=null,err=null;
try{res=await eda.pcb_Document.autoRouting({layers:[1,2], cornerStyle:EPCB_AutoRoutingCornerStyle.DEGREE_45, optimization:EPCB_AutoRoutingOptimization.COMPLETION, existingPrimitiveMode:EPCB_AutoRoutingExistingPrimitiveMode.REMOVE});}catch(e){err=e.message;}
return {err,keys:res?Object.keys(res):null,res:res?JSON.stringify(res).slice(0,4000):null};