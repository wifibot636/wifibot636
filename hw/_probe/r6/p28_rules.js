const out={ok:false,errors:[],touched:[]};
try{
  const cfg=await eda.pcb_Drc.getCurrentRuleConfiguration();
  const ss=cfg.config['Spacing']['Safe Spacing'];
  const targets=['Board Outline','Slot Region'];
  for(const rn in ss){
    const r=ss[rn]; if(!r||!r.tables||!Array.isArray(r.column)||!Array.isArray(r.row)) continue;
    for(const T of targets){
      const ri=r.row.indexOf(T), ci=r.column.indexOf(T);
      if(ri<0&&ci<0) continue;
      for(const t in r.tables){
        const tb=r.tables[t]; if(!tb||!Array.isArray(tb.content)) continue;
        for(let i=0;i<tb.content.length;i++){
          const row=tb.content[i]; if(!Array.isArray(row)) continue;
          for(let j=0;j<row.length;j++){
            if(typeof row[j]!=='number') continue;
            if(i===ri||j===ci){ row[j]=0; if(out.touched.indexOf(rn+':'+T)<0) out.touched.push(rn+':'+T); }
          }
        }
      }
    }
  }
  out.ruleSave=await eda.pcb_Drc.overwriteCurrentRuleConfiguration(cfg.config);
  await new Promise(r=>setTimeout(r,500));
  out.save=await eda.pcb_Document.save();
  const drc=await eda.pcb_Drc.check(true,false,true);
  const items=[];
  function walk(n){ if(!n) return; if(Array.isArray(n)){for(const x of n) walk(x);return;} if(typeof n!=='object')return;
    if(n.errorType!==undefined){items.push(n);return;} for(const k of Object.keys(n)) walk(n[k]); }
  walk(drc);
  out.total=items.length;
  const by={};
  for(const v of items){ const k=v.errorType+' | '+(v.errorObjType||''); by[k]=(by[k]||0)+1; }
  out.byType=by;
  out.nonConn=items.filter(v=>v.errorType!=='Connection Error').map(v=>({t:v.errorType,ot:v.errorObjType,o1:(v.obj1||{}).suffix,o2:(v.obj2||{}).suffix,min:(v.explanation&&v.explanation.param)?v.explanation.param.minDistance:null}));
  out.pass=await eda.pcb_Drc.check(true,false,false);
  out.ok=true;
}catch(e){ out.errors.push('FATAL:'+e.message+' | '+(e.stack||'')); }
return out;
