const pcb=(await eda.dmt_Pcb.getAllPcbsInfo())[0];
const tab=await eda.dmt_EditorControl.openDocument(pcb.uuid);const tabId=tab.tabId||tab;
await eda.dmt_EditorControl.activateDocument(tabId);await eda.dmt_EditorControl.waitForDocumentReady(tabId,60000);
const d=await eda.pcb_Drc.check(true,false,true)||[];
const flat=[];(function collectL(list){for(const e of list||[]){if(Array.isArray(e))collectL(e);else if(e&&Array.isArray(e.list))collectL(e.list);else if(e&&e.errorObjType)flat.push(e);}})(d);
const b=flat.filter(e=>String(e.errorObjType).indexOf('Board Outline')>=0);
return {count:b.length, sample:b.slice(0,3)};