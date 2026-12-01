const cfg=await eda.pcb_Drc.getCurrentRuleConfiguration();
const ss=cfg.config['Spacing']['Safe Spacing'];
let touched=[];
for(const rn in ss){const r=ss[rn];if(!r||!r.tables||!Array.isArray(r.column)||!Array.isArray(r.row))continue;
  const ri=r.row.indexOf('Board Outline'), ci=r.column.indexOf('Board Outline');
  for(const t in r.tables){const tb=r.tables[t];if(!tb||!Array.isArray(tb.content))continue;
    for(let i=0;i<tb.content.length;i++){const row=tb.content[i];if(!Array.isArray(row))continue;for(let j=0;j<row.length;j++){if(typeof row[j]!=='number')continue;if(i===ri||j===ci){row[j]=0;if(touched.indexOf(rn)<0)touched.push(rn);}}}
  }
}
const a=await eda.pcb_Drc.overwriteCurrentRuleConfiguration(cfg.config);
await new Promise(r=>setTimeout(r,300));await eda.pcb_Document.save();
function flatten(l,o){for(const e of l||[]){if(Array.isArray(e))flatten(e,o);else if(e&&Array.isArray(e.list))flatten(e.list,o);else if(e&&e.errorObjType)o.push(e);}return o;}
const errs=flatten(await eda.pcb_Drc.check(true,false,true)||[],[]);
const t={};errs.forEach(e=>{t[e.errorObjType]=(t[e.errorObjType]||0)+1;});
return {touched,a,byType:t};