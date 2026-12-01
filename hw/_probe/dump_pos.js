const MM=39.3701;const out={};
const pcb=(await eda.dmt_Pcb.getAllPcbsInfo())[0];
const tab=await eda.dmt_EditorControl.openDocument(pcb.uuid);const tabId=tab.tabId||tab;
await eda.dmt_EditorControl.activateDocument(tabId);await eda.dmt_EditorControl.waitForDocumentReady(tabId,60000);
const all=await eda.pcb_PrimitiveComponent.getAll()||[];
out.comps=all.map(c=>{const d=c.getState_Designator();return [d,Math.round(c.getState_X()/MM*1000)/1000,Math.round(c.getState_Y()/MM*1000)/1000,c.getState_Layer(),c.getState_Rotation()];});
return out;