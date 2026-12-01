const pcb=(await eda.dmt_Pcb.getAllPcbsInfo())[0];
const tab=await eda.dmt_EditorControl.openDocument(pcb.uuid);const tabId=tab.tabId||tab;
await eda.dmt_EditorControl.activateDocument(tabId);await eda.dmt_EditorControl.waitForDocumentReady(tabId,60000);
const lines=await eda.pcb_PrimitivePolyline.getAll()||[];
const info=lines.map(l=>({id:l.getState_PrimitiveId(),layer:l.getState_Layer&&l.getState_Layer()}));
return {count:info.length,info:info.slice(0,10)};