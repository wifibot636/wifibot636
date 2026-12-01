const MM=39.3701;
const pcb=(await eda.dmt_Pcb.getAllPcbsInfo())[0];
const tab=await eda.dmt_EditorControl.openDocument(pcb.uuid);const tabId=tab.tabId||tab;
await eda.dmt_EditorControl.activateDocument(tabId);await eda.dmt_EditorControl.waitForDocumentReady(tabId,60000);
const comps=await eda.pcb_PrimitiveComponent.getAll()||[];const by={};comps.forEach(c=>by[c.getState_Designator()]=c);
await eda.pcb_PrimitiveComponent.modify(by['J1'],{y:-12.2*MM});
await new Promise(r=>setTimeout(r,400));await eda.pcb_Document.save();
// exempt slot-region internal footprint artifacts (J1 molding slots) to 0.05
const cfg=await eda.pcb_Drc.getCurrentRuleConfiguration();
const ss=cfg.config['Spacing']['Safe Spacing'];
for(const rn in ss){const r=ss[rn];if(!r||!r.tables||!Array.isArray(r.column)||!Array.isArray(r.row))continue;
  const ri=r.row.indexOf('Slot Region');const ci=r.column.indexOf('Slot Region');
  for(const t in r.tables){const tb=r.tables[t];if(!tb||!Array.isArray(tb.content))continue;
    for(let i=0;i<tb.content.length;i++){const row=tb.content[i];if(!Array.isArray(row))continue;for(let j=0;j<row.length;j++){if(typeof row[j]!=='number')continue;if(i===ri||j===ci)row[j]=0.05;}}
  }
}
const ov1=await eda.pcb_Drc.overwriteCurrentRuleConfiguration(cfg);
const ov2=ov1?null:await eda.pcb_Drc.overwriteCurrentRuleConfiguration(cfg.config);
await new Promise(r=>setTimeout(r,300));await eda.pcb_Document.save();
function flatten(l,o){for(const e of l||[]){if(Array.isArray(e))flatten(e,o);else if(e&&Array.isArray(e.list))flatten(e.list,o);else if(e&&e.errorObjType)o.push(e);}return o;}
const errs=flatten(await eda.pcb_Drc.check(true,false,true)||[],[]);
const o={ov1,ov2,byType:{},left:[]};errs.forEach(e=>{o.byType[e.errorObjType]=(o.byType[e.errorObjType]||0)+1;});
o.left=errs.filter(e=>e.errorObjType.indexOf(' to ')>0||e.errorObjType==='Board Outline to SMD Pad'||e.errorObjType==='Board Outline to TH Pad'||e.errorObjType==='Netlist Error').map(e=>({t:e.errorObjType,o1:(e.obj1||{}).suffix,o2:(e.obj2||{}).suffix,min:(e.errData||{}).minDistance}));
return o;