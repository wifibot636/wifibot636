const pcb=(await eda.dmt_Pcb.getAllPcbsInfo())[0];
const tab=await eda.dmt_EditorControl.openDocument(pcb.uuid);const tabId=tab.tabId||tab;
await eda.dmt_EditorControl.activateDocument(tabId);await eda.dmt_EditorControl.waitForDocumentReady(tabId,60000);
const lines=await eda.pcb_PrimitivePolyline.getAll()||[];
const holes=lines.filter(l=>String(l.getState_PrimitiveId()).indexOf('80484b43')>=0||String(l.getState_PrimitiveId()).indexOf('370328de')>=0);
for(const h of holes){await eda.pcb_PrimitivePolyline.delete([h.getState_PrimitiveId()]);}
await new Promise(r=>setTimeout(r,500));
let r=null,err=null;
try{r=await eda.pcb_Document.autoRouting();}catch(e){err=e.message;}
return {deleted:holes.length,success:r&&r.success,total:r&&r.totalNetsCount,ok:r&&r.successNetsCount,dur:r&&r.duration,failedSample:r&&r.failedNets?r.failedNets.slice(0,8):null,err};