const pcb=(await eda.dmt_Pcb.getAllPcbsInfo())[0];
const tab=await eda.dmt_EditorControl.openDocument(pcb.uuid);const tabId=tab.tabId||tab;
await eda.dmt_EditorControl.activateDocument(tabId);await eda.dmt_EditorControl.waitForDocumentReady(tabId,60000);
const out={};
try{const r1=await eda.pcb_Document.autoRouting();out.noargs={success:r1&&r1.success,total:r1&&r1.totalNetsCount,ok:r1&&r1.successNetsCount,dur:r1&&r1.duration};}catch(e){out.noargs='ERR '+e.message;}
try{const st=await eda.pcb_Layer.getStackup();out.stack=st?Object.keys(st):null;}catch(e){out.stack='ERR '+e.message;}
try{out.layers=await eda.pcb_Layer.getTheNumberOfCopperLayers?await eda.pcb_Layer.getTheNumberOfCopperLayers():null;}catch(e){out.layers='ERR '+e.message;}
return out;