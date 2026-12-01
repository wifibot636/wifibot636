// p36_restore_rules.js - restore Safe Spacing 0.2mm (keep Board Outline / Slot Region exceptions = 0), DRC stats
const MM=39.3701;
const SP=0.1999996;
const out={ok:false,steps:[],errors:[]};
function log(m){out.steps.push(m);}
function sleep(ms){return new Promise(r=>setTimeout(r,ms));}
function walk(n,fn){ if(!n) return; if(Array.isArray(n)){for(const x of n) walk(x,fn);return;} if(typeof n!=='object')return;
  if(n.errorType!==undefined){fn(n);return;} for(const k of Object.keys(n)) walk(n[k],fn); }
async function drcStats(){ const drc=await eda.pcb_Drc.check(true,false,true); const items=[];
  walk(drc,v=>items.push(v)); const by={};
  for(const v of items){ const k=v.errorType+' | '+(v.errorObjType||''); by[k]=(by[k]||0)+1; }
  const nonConn=items.filter(v=>v.errorType!=='Connection Error').map(v=>({t:v.errorType,ot:v.errorObjType||'',o1:(v.obj1||{}).suffix||'',o2:(v.obj2||{}).suffix||''}));
  let pass=null; try{ pass=await eda.pcb_Drc.check(true,false,false); }catch(e){}
  return {total:items.length,byType:by,nonConn:nonConn.slice(0,40),nonConnCount:nonConn.length,pass:pass};
}
try{
  const pcb=(await eda.dmt_Pcb.getAllPcbsInfo())[0];
  const tab=await eda.dmt_EditorControl.openDocument(pcb.uuid);
  await sleep(5000);
  try{ await eda.dmt_EditorControl.activateDocument(tab); }catch(e){ out.errors.push('activate:'+e.message); }
  await sleep(1500);
  let comps=null;
  for(let i=0;i<20;i++){ try{ comps=await eda.pcb_PrimitiveComponent.getAll(); if(comps&&comps.length) break; }catch(e){ out.errors.push('getAll try'+i+':'+e.message); } await sleep(1000); }
  log('comps='+(comps?comps.length:'null'));
  if(!comps||!comps.length) throw new Error('no comps');

  const cfg=await eda.pcb_Drc.getCurrentRuleConfiguration();
  const ss=cfg.config['Spacing']['Safe Spacing'];
  const keep=['Board Outline','Slot Region'];
  const restored={}, kept=[];
  for(const rn in ss){
    const r=ss[rn]; if(!r||!r.tables||!Array.isArray(r.column)||!Array.isArray(r.row)) continue;
    const ki=keep.map(t=>r.row.indexOf(t)).filter(i=>i>=0);
    const kj=keep.map(t=>r.column.indexOf(t)).filter(i=>i>=0);
    for(const t in r.tables){
      const tb=r.tables[t]; if(!tb||!Array.isArray(tb.content)) continue;
      for(let i=0;i<tb.content.length;i++){
        const row=tb.content[i]; if(!Array.isArray(row)) continue;
        for(let j=0;j<row.length;j++){
          if(typeof row[j]!=='number') continue;
          if(ki.indexOf(i)>=0||kj.indexOf(j)>=0){ if(row[j]!==0) row[j]=0; if(kept.indexOf(rn+':'+i+','+j)<0&&row[j]===0) kept.push(rn+':'+i+','+j); }
          else { row[j]=SP; if(!restored[rn]) restored[rn]=0; restored[rn]++; }
        }
      }
    }
  }
  log('restored='+JSON.stringify(restored));
  out.touched=Object.keys(restored);
  out.ruleSave=await eda.pcb_Drc.overwriteCurrentRuleConfiguration(cfg.config);
  await sleep(500);
  out.save=await eda.pcb_Document.save();
  await sleep(800);
  const st=await drcStats();
  out.drc=st;
  out.ok=true;
}catch(e){ out.errors.push('FATAL:'+e.message+' | '+(e.stack||'')); }
return out;
