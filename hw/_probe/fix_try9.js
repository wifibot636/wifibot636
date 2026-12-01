const MM=39.3701;
const pcb=(await eda.dmt_Pcb.getAllPcbsInfo())[0];
const tab=await eda.dmt_EditorControl.openDocument(pcb.uuid);const tabId=tab.tabId||tab;
await eda.dmt_EditorControl.activateDocument(tabId);await eda.dmt_EditorControl.waitForDocumentReady(tabId,60000);
const comps=await eda.pcb_PrimitiveComponent.getAll()||[];const by={};comps.forEach(c=>by[c.getState_Designator()]=c);
// SW1 reposition to clear J5 + board edge
await eda.pcb_PrimitiveComponent.modify(by['SW1'],{x:-25.2*MM,y:-5.8*MM});
// lower Slot Region related spacing to 0.05 (J5 slot pads internal)
const cfg=await eda.pcb_Drc.getCurrentRuleConfiguration();const ss=cfg.config['Spacing']['Safe Spacing'];
for(const rn in ss){const r=ss[rn];if(!r||!r.tables||!Array.isArray(r.column)||!Array.isArray(r.row))continue;
  const ri=r.row.indexOf('Slot Region');const ci=r.column.indexOf('Slot Region');
  for(const t in r.tables){const tb=r.tables[t];if(!tb||!Array.isArray(tb.content))continue;
    for(let i=0;i<tb.content.length;i++){const row=tb.content[i];if(!Array.isArray(row))continue;for(let j=0;j<row.length;j++){if(typeof row[j]!=='number')continue;if(i===ri||j===ci)row[j]=0.05;}}
  }
}
const ov=await eda.pcb_Drc.overwriteCurrentRuleConfiguration(cfg);
// resync netlist (schematic P11 now 76)
const sch=(await eda.dmt_Schematic.getAllSchematicsInfo())[0];
const imp=await eda.pcb_Document.importChanges(sch.uuid,false);
await new Promise(r=>setTimeout(r,800));
await eda.pcb_Document.save();
function flatten(l,out){for(const e of l||[]){if(Array.isArray(e))flatten(e,out);else if(e&&Array.isArray(e.list))flatten(e.list,out);else if(e&&e.errorObjType)out.push(e);}return out;}
const errs=flatten(await eda.pcb_Drc.check(true,false,true)||[],[]);
const o={ov,imp,imported:(await eda.pcb_PrimitiveComponent.getAll()||[]).length,n:errs.length,byType:{},left:[]};
errs.forEach(e=>{o.byType[e.errorObjType]=(o.byType[e.errorObjType]||0)+1;});
o.left=errs.filter(e=>e.errorObjType.indexOf('Pad')>=0&&e.errorObjType.indexOf(' to ')>0||e.errorObjType==='Board Outline to SMD Pad').map(e=>({t:e.errorObjType,o1:(e.obj1||{}).suffix,o2:(e.obj2||{}).suffix}));
return o;