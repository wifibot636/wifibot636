const out={};
const pcb=(await eda.dmt_Pcb.getAllPcbsInfo())[0];
const tab=await eda.dmt_EditorControl.openDocument(pcb.uuid);const tabId=tab.tabId||tab;
await eda.dmt_EditorControl.activateDocument(tabId);await eda.dmt_EditorControl.waitForDocumentReady(tabId,60000);
const cfg=await eda.pcb_Drc.getCurrentRuleConfiguration();
const c=cfg&&cfg.config;
const ss=c['Spacing']['Safe Spacing'];
out.rules=[];
for(const rn in ss){const r=ss[rn];if(!r||!r.tables)continue;
  let minv=null,maxv=null;
  for(const t in r.tables){const tb=r.tables[t];if(!tb||!Array.isArray(tb.content))continue;
    for(const row of tb.content){if(!Array.isArray(row))continue;for(const v of row){if(typeof v==='number'){if(minv===null||v<minv)minv=v;if(maxv===null||v>maxv)maxv=v;}}}
  }
  out.rules.push({name:rn,unit:r.unit,min:minv,max:maxv});
}
// set ALL spacing numbers to 0.2 mm (Lead: JLC 2-layer min 0.2/0.2)
for(const rn in ss){const r=ss[rn];if(!r||!r.tables)continue;
  for(const t in r.tables){const tb=r.tables[t];if(!tb||!Array.isArray(tb.content))continue;
    for(const row of tb.content){if(!Array.isArray(row))continue;for(let j=0;j<row.length;j++){if(typeof row[j]==='number')row[j]=0.2;}}
  }
}
out.overwrite=await eda.pcb_Drc.overwriteCurrentRuleConfiguration(c);
out.save=await eda.pcb_Document.save();
const d=await eda.pcb_Drc.check(true,false,true)||[];
const flat=[];(function f(l){for(const e of l||[]){if(Array.isArray(e))f(e);else if(e&&Array.isArray(e.list))f(e.list);else if(e&&e.errorObjType)flat.push(e);}})(d);
out.byType={};flat.forEach(e=>{out.byType[e.errorObjType]=(out.byType[e.errorObjType]||0)+1;});
const b=flat.filter(e=>String(e.errorObjType).indexOf('Board Outline')>=0);
const refs={};b.forEach(e=>{const suf=((e.obj2||{}).suffix||'');const m=suf.match(/([A-Z]+\d+)_/);const r=m?m[1]:'?';refs[r]=(refs[r]||0)+1;});
out.border={n:b.length,refs};
return out;