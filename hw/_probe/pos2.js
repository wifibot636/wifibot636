const out={};const MM=39.3701;
const pcb=(await eda.dmt_Pcb.getAllPcbsInfo())[0];
const tab=await eda.dmt_EditorControl.openDocument(pcb.uuid);const tabId=tab.tabId||tab;
await eda.dmt_EditorControl.activateDocument(tabId);await eda.dmt_EditorControl.waitForDocumentReady(tabId,60000);
const comps=await eda.pcb_PrimitiveComponent.getAll()||[];
const want=['U2','U3','U4','Q1','Q2','D1','D2','D5','D6','C8','C21','C28','C27','R9','R10','D3','D4'];
out.rows=comps.filter(c=>want.includes(c.getState_Designator())).map(c=>({ref:c.getState_Designator(),x:+(c.getState_X()/MM).toFixed(2),y:+(c.getState_Y()/MM).toFixed(2),rot:c.getState_Rotation()}));
return out;