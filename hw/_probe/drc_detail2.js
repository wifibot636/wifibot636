const out={};
const pcb=(await eda.dmt_Pcb.getAllPcbsInfo())[0];
const tab=await eda.dmt_EditorControl.openDocument(pcb.uuid);const tabId=tab.tabId||tab;
await eda.dmt_EditorControl.activateDocument(tabId);await eda.dmt_EditorControl.waitForDocumentReady(tabId,60000);
const d=await eda.pcb_Drc.check(true,false,true)||[];
function flat(errs,list){for(const e of errs||[]){if(Array.isArray(e)){flat(e,list);continue;} if(e&&Array.isArray(e.list)){flat(e.list,list);continue;} if(e&&e.errorObjType)list.push(e);}return list;}
const f=flat(d,[]);
const nl=f.filter(e=>e.errorType==='Netlist Error'||/Netlist/.test(e.errorObjType||''));
out.netlist=nl.slice(0,6).map(e=>({t:e.errorObjType,msg:e.explanation&&e.explanation.str,d:e.errData&&e.errData}));
const be=f.filter(e=>e.errorObjType==='Board Outline to SMD Pad');
out.borderN=be.length;
out.border=be.slice(0,12).map(e=>({s:(e.errData&&e.errData.obj1Suffix)||(e.obj1&&e.obj1.suffix),min:e.errData&&e.errData.minDistance,clr:e.errData&&e.errData.clearance,rule:e.ruleTypeName}));
const smd=f.filter(e=>e.errorObjType==='SMD Pad to SMD Pad');
out.smdPairs=smd.map(e=>({o1:e.errData&&e.errData.obj1Suffix,o2:e.errData&&e.errData.obj2Suffix,min:e.errData&&e.errData.minDistance,clr:e.errData&&e.errData.clearance}));
return out;