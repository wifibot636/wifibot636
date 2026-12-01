const MM=39.3701;
const pcb=(await eda.dmt_Pcb.getAllPcbsInfo())[0];
const tab=await eda.dmt_EditorControl.openDocument(pcb.uuid);const tabId=tab.tabId||tab;
await eda.dmt_EditorControl.activateDocument(tabId);await eda.dmt_EditorControl.waitForDocumentReady(tabId,60000);
const comps=await eda.pcb_PrimitiveComponent.getAll()||[];
const id2ref={};const ref2c={};const POS0={};
comps.forEach(c=>{const id=c.getState_PrimitiveId();id2ref[id]=c.getState_Designator();ref2c[c.getState_Designator()]=id;POS0[c.getState_Designator()]=[c.getState_X(),c.getState_Y()];});
return {sample:comps.slice(0,3).map(c=>[c.getState_PrimitiveId(),c.getState_Designator()]),n:comps.length,firstId:id2ref[comps[0].getState_PrimitiveId()]};