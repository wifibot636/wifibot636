const pcb=(await eda.dmt_Pcb.getAllPcbsInfo())[0];
const tab=await eda.dmt_EditorControl.openDocument(pcb.uuid);const tabId=tab.tabId||tab;
await eda.dmt_EditorControl.activateDocument(tabId);await eda.dmt_EditorControl.waitForDocumentReady(tabId,60000);
const sch=(await eda.dmt_Schematic.getAllSchematicsInfo())[0];
const imp=await eda.pcb_Document.importChanges(sch.uuid,true);
await new Promise(r=>setTimeout(r,1000));
await eda.pcb_Document.save();
const comps=await eda.pcb_PrimitiveComponent.getAll()||[];
function flatten(l,out){for(const e of l||[]){if(Array.isArray(e))flatten(e,out);else if(e&&Array.isArray(e.list))flatten(e.list,out);else if(e&&e.errorObjType)out.push(e);}return out;}
const errs=flatten(await eda.pcb_Drc.check(true,false,true)||[],[]);
const o={imp,comps:comps.length,byType:{},real:[]};errs.forEach(e=>{o.byType[e.errorObjType]=(o.byType[e.errorObjType]||0)+1;});
o.real=errs.filter(e=>e.errorObjType.indexOf(' to ')>0||e.errorObjType==='Board Outline to SMD Pad'||e.errorObjType==='Netlist Error').map(e=>({t:e.errorObjType,o1:(e.obj1||{}).suffix,o2:(e.obj2||{}).suffix}));
return o;