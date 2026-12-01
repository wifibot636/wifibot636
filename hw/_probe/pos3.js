const MM=39.3701;
const pcb=(await eda.dmt_Pcb.getAllPcbsInfo())[0];
const tab=await eda.dmt_EditorControl.openDocument(pcb.uuid);const tabId=tab.tabId||tab;
await eda.dmt_EditorControl.activateDocument(tabId);await eda.dmt_EditorControl.waitForDocumentReady(tabId,60000);
const comps=await eda.pcb_PrimitiveComponent.getAll()||[];
const want=['C3','C13','C18','C8','D5','Q1','U5','Q2','U3','U2','U4','U6','L1'];
return comps.filter(c=>want.includes(c.getState_Designator())).map(c=>({ref:c.getState_Designator(),x:+(c.getState_X()/MM).toFixed(2),y:+(c.getState_Y()/MM).toFixed(2),rot:c.getState_Rotation()}));