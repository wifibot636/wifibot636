const out={};
const pcb=(await eda.dmt_Pcb.getAllPcbsInfo())[0];
const tab=await eda.dmt_EditorControl.openDocument(pcb.uuid);const tabId=tab.tabId||tab;
await eda.dmt_EditorControl.activateDocument(tabId);await eda.dmt_EditorControl.waitForDocumentReady(tabId,60000);
const d=await eda.pcb_Drc.check(true,false,true)||[];
function collect(errs,list){for(const e of errs||[]){if(Array.isArray(e)){collect(e,list);continue;} if(e&&Array.isArray(e.list)){collect(e.list,list);continue;} if(e&&e.errorObjType)list.push(e);}return list;}
const f=collect(d,[]);
const sm=f.filter(e=>e.errorObjType==='SMD Pad to SMD Pad');
out.leafKeys=Object.keys(sm[0]||{});
out.raw=JSON.stringify(sm[0]).slice(0,1200);
return out;