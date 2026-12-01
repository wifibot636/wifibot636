const out={};
const pcb=(await eda.dmt_Pcb.getAllPcbsInfo())[0];
const tab=await eda.dmt_EditorControl.openDocument(pcb.uuid);const tabId=tab.tabId||tab;
await eda.dmt_EditorControl.activateDocument(tabId);await eda.dmt_EditorControl.waitForDocumentReady(tabId,60000);
const d=await eda.pcb_Drc.check(true,false,true)||[];
function collect(errs,list){for(const e of errs||[]){if(Array.isArray(e)){collect(e,list);continue;} if(e&&Array.isArray(e.list)){collect(e.list,list);continue;} if(e&&e.errorObjType)list.push(e);}return list;}
const f=collect(d,[]);
out.byType={};f.forEach(e=>{out.byType[e.errorObjType]=(out.byType[e.errorObjType]||0)+1});
const sm=f.filter(e=>e.errorObjType==='SMD Pad to SMD Pad');
out.pairs=sm.map(e=>[(e.obj1&&e.obj1.suffix),(e.obj2&&e.obj2.suffix)]).map(x=>x.join('  <>  '));
const all=await eda.pcb_PrimitiveComponent.getAll()||[];
const pos={};all.forEach(c=>{pos[c.getState_Designator()]=[Math.round(c.getState_X()/39.3701*100)/100,Math.round(c.getState_Y()/39.3701*100)/100,c.getState_Layer()]});
out.pos=pos;
return out;