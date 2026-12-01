const MM=39.3701;
const pcb=(await eda.dmt_Pcb.getAllPcbsInfo())[0];
const tab=await eda.dmt_EditorControl.openDocument(pcb.uuid);const tabId=tab.tabId||tab;
await eda.dmt_EditorControl.activateDocument(tabId);await eda.dmt_EditorControl.waitForDocumentReady(tabId,60000);
const pads=await eda.pcb_PrimitivePad.getAll()||[];
const all=pads.map(p=>[+(p.getState_X()/MM).toFixed(2),+(p.getState_Y()/MM).toFixed(2),String(p.getState_Net?p.getState_Net():'')]);
const left=all.filter(p=>p[0]<-18);
return {total:all.length,nleft:left.length,left:left.sort((a,b)=>a[0]-b[0]).slice(0,50)};