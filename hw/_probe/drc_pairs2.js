const out={};
const pcb=(await eda.dmt_Pcb.getAllPcbsInfo())[0];
const tab=await eda.dmt_EditorControl.openDocument(pcb.uuid);const tabId=tab.tabId||tab;
await eda.dmt_EditorControl.activateDocument(tabId);await eda.dmt_EditorControl.waitForDocumentReady(tabId,60000);
const d=await eda.pcb_Drc.check(true,false,true)||[];
function collect(errs,list){for(const e of errs||[]){if(Array.isArray(e)){collect(e,list);continue;} if(e&&Array.isArray(e.list)){collect(e.list,list);continue;} if(e&&e.errorObjType)list.push(e);}return list;}
const f=collect(d,[]);
out.byType={};f.forEach(e=>{out.byType[e.errorObjType]=(out.byType[e.errorObjType]||0)+1});
const sm=f.filter(e=>e.errorObjType==='SMD Pad to SMD Pad');
out.pairs=sm.map(e=>{const g=e.errData||{};return [(g.obj1Suffix||''),(g.obj2Suffix||''),g.minDistance,g.clearance];});
const bo=f.filter(e=>e.errorObjType==='Board Outline to SMD Pad');
out.borderBO=bo.map(e=>{const g=e.errData||{};return [g.obj1Suffix||g.obj2Suffix||'',g.minDistance,g.clearance];}).slice(0,40);
return out;