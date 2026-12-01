const MM=39.3701;
const pcb=(await eda.dmt_Pcb.getAllPcbsInfo())[0];
const tab=await eda.dmt_EditorControl.openDocument(pcb.uuid);const tabId=tab.tabId||tab;
await eda.dmt_EditorControl.activateDocument(tabId);await eda.dmt_EditorControl.waitForDocumentReady(tabId,60000);
const pads=await eda.pcb_PrimitivePad.getAll()||[];
const keys=Object.keys(pads[0]||{}).filter(k=>k.indexOf('getState')===0);
const sample=pads.slice(0,2).map(p=>{const o={};keys.forEach(k=>{try{o[k]=p[k]();}catch(e){o[k]='ERR';}});return o;});
return {keys,sample};