// p41_fullspacing_test.js - set Safe Spacing fully to 0.2mm (no zeros), then try autoroute batch 1
const out={ok:false,steps:[],errors:[]};
function log(m){out.steps.push(m);}
function sleep(ms){return new Promise(r=>setTimeout(r,ms));}
const SP=0.1999996;
const BATCH1=['VSYS','SYS','3V3','VBUS_5V','BAT_RAW','VBUS_DET','BAT_SENSE','PROT_VDD','PROT_VM','PROT_D','PROT_COUT','PROT_DOUT'];
try{
  const pcb=(await eda.dmt_Pcb.getAllPcbsInfo())[0];
  const tab=await eda.dmt_EditorControl.openDocument(pcb.uuid);
  await sleep(3000);
  try{ await eda.dmt_EditorControl.waitForDocumentReady(tab,60000); }catch(e){}
  try{ await eda.dmt_EditorControl.activateDocument(tab); }catch(e){}
  await sleep(1500);
  for(let i=0;i<15;i++){ try{ const c=await eda.pcb_PrimitiveComponent.getAll(); if(c&&c.length) break; }catch(e){} await sleep(800); }
  // full 0.2 everywhere
  const cfg=await eda.pcb_Drc.getCurrentRuleConfiguration();
  const ss=cfg.config['Spacing']['Safe Spacing'];
  let cells=0;
  for(const rn in ss){ const r=ss[rn]; if(!r||!r.tables) continue;
    for(const t in r.tables){ const tb=r.tables[t]; if(!tb||!Array.isArray(tb.content)) continue;
      for(let i=0;i<tb.content.length;i++){ const row=tb.content[i]; if(!Array.isArray(row)) continue;
        for(let j=0;j<row.length;j++){ if(typeof row[j]==='number'){ row[j]=SP; cells++; } } } } }
  out.cells=cells;
  out.ruleSave=await eda.pcb_Drc.overwriteCurrentRuleConfiguration(cfg.config);
  await sleep(400);
  const t=Date.now();
  const res=await eda.pcb_Document.autoRouting({RoutingNets:BATCH1, ignoreNets:['GND'], cornerStyle:0, optimization:1, existingPrimitiveMode:'keep', layers:[1,2]});
  out.ms=Date.now()-t;
  out.res=JSON.parse(JSON.stringify(res||{}));
  try{ out.save=await eda.pcb_Document.save(); }catch(e){ out.errors.push('save:'+e.message); }
  try{ const lines=await eda.pcb_PrimitiveLine.getAll(); out.nLines=lines?lines.length:null; }catch(e){}
  try{ const vias=await eda.pcb_PrimitiveVia.getAll(); out.nVias=vias?vias.length:null; }catch(e){}
  try{ const rat=await eda.pcb_Document.getRatlines({}); out.rat=rat?rat.total:null; }catch(e){}
  out.ok=true;
}catch(e){ out.errors.push('FATAL:'+e.message+' | '+(e.stack||'')); }
return out;
