const MM=39.3701;
const pcb=(await eda.dmt_Pcb.getAllPcbsInfo())[0];
const tab=await eda.dmt_EditorControl.openDocument(pcb.uuid);const tabId=tab.tabId||tab;
await eda.dmt_EditorControl.activateDocument(tabId);await eda.dmt_EditorControl.waitForDocumentReady(tabId,60000);
const pads=await eda.pcb_PrimitivePad.getAll()||[];
const j1=pads.filter(p=>{const x=p.getState_X()/MM,y=p.getState_Y()/MM;return x<-18&&x>-33&&y>-20&&y>-7.0;}).map(p=>[+(p.getState_X()/MM).toFixed(2),+(p.getState_Y()/MM).toFixed(2),String(p.getState_Net?p.getState_Net():'')]);
return {n:j1.length,j1:j1.sort((a,b)=>a[0]-b[0])};