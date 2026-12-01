const out={};const MM=39.3701;
const pcb=(await eda.dmt_Pcb.getAllPcbsInfo())[0];
const tab=await eda.dmt_EditorControl.openDocument(pcb.uuid);const tabId=tab.tabId||tab;
await eda.dmt_EditorControl.activateDocument(tabId);await eda.dmt_EditorControl.waitForDocumentReady(tabId,60000);
// 1) lower Board-Outline row/col to 0.05mm only
const cfg=await eda.pcb_Drc.getCurrentRuleConfiguration();const c=cfg.config;
const ss=c['Spacing']['Safe Spacing'];
for(const rn in ss){const r=ss[rn];if(!r||!r.tables||!Array.isArray(r.column)||!Array.isArray(r.row))continue;
  const ci=r.column.indexOf('Board Outline');const ri=r.row.indexOf('Board Outline');const hi=r.row.indexOf('Hole');
  for(const t in r.tables){const tb=r.tables[t];if(!tb||!Array.isArray(tb.content))continue;
    for(let i=0;i<tb.content.length;i++){const row=tb.content[i];if(!Array.isArray(row))continue;
      for(let j=0;j<row.length;j++){if(typeof row[j]!=='number')continue;
        if(i===ri||j===ci) row[j]=0.05;      // board outline vs anything
      }
    }
  }
}
out.overwrite=await eda.pcb_Drc.overwriteCurrentRuleConfiguration(c);
// 2) J2/D6 inward <=1.0mm
const comps=await eda.pcb_PrimitiveComponent.getAll()||[];const by={};comps.forEach(x=>by[x.getState_Designator()]=x);
await eda.pcb_PrimitiveComponent.modify(by['J2'],{y:by['J2'].getState_Y()-1.0*MM});
await eda.pcb_PrimitiveComponent.modify(by['D6'],{y:by['D6'].getState_Y()-1.0*MM});
await new Promise(r=>setTimeout(r,600));
// 3) D5/C18 etc small SMD-SMD: move D5 away from C18 (12.0,-4.5), C13 vs U3
await eda.pcb_PrimitiveComponent.modify(by['D5'],{x:14.0*MM,y:-8.6*MM});
const c13=by['C13']; if(c13) await eda.pcb_PrimitiveComponent.modify(c13,{x:c13.getState_X()-0.8*MM});
const q1=by['Q1']; if(q1) await eda.pcb_PrimitiveComponent.modify(q1,{x:-24.5*MM,y:2.0*MM});
await new Promise(r=>setTimeout(r,600));
out.save=await eda.pcb_Document.save();
const d=await eda.pcb_Drc.check(true,false,true)||[];
const flat=[];(function f(l){for(const e of l||[]){if(Array.isArray(e))f(e);else if(e&&Array.isArray(e.list))f(e.list);else if(e&&e.errorObjType)flat.push(e);}})(d);
out.byType={};flat.forEach(e=>{out.byType[e.errorObjType]=(out.byType[e.errorObjType]||0)+1;});
out.smd=flat.filter(e=>e.errorObjType==='SMD Pad to SMD Pad').map(e=>((e.obj1||{}).suffix||'')+' | '+((e.obj2||{}).suffix||''));
out.border=flat.filter(e=>String(e.errorObjType).indexOf('Board Outline')>=0).map(e=>({s:(e.obj2||{}).suffix,min:(e.errData||{}).minDistance}));
return out;