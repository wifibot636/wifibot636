const out={};
const pcb=(await eda.dmt_Pcb.getAllPcbsInfo())[0];
const tab=await eda.dmt_EditorControl.openDocument(pcb.uuid);const tabId=tab.tabId||tab;
await eda.dmt_EditorControl.activateDocument(tabId);await eda.dmt_EditorControl.waitForDocumentReady(tabId,60000);
const d=await eda.pcb_Drc.check(true,false,true)||[];
function collect(errs,list){for(const e of errs||[]){if(Array.isArray(e)){collect(e,list);continue;} if(e&&Array.isArray(e.list)){collect(e.list,list);continue;} if(e&&e.errorObjType)list.push(e);}return list;}
const f=collect(d,[]);
const sm=f.filter(e=>e.errorObjType==='SMD Pad to SMD Pad');
out.pairs=sm.map(e=>[e.obj1&&e.obj1.suffix,e.obj2&&e.obj2.suffix,e.explanation&&e.explanation.param&&e.explanation.param.minDistance]);
const bo=f.filter(e=>e.errorObjType==='Board Outline to SMD Pad');
out.border=bo.map(e=>[(e.obj1&&e.obj1.suffix)||(e.obj2&&e.obj2.suffix),e.explanation&&e.explanation.param&&e.explanation.param.minDistance]);
return out;