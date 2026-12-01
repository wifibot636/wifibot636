// p37_start_autoroute.js - start autorouting job (all unrouted nets, 45 deg, completion priority, 2 layers)
const out={ok:false,steps:[],errors:[]};
function log(m){out.steps.push(m);}
function sleep(ms){return new Promise(r=>setTimeout(r,ms));}
try{
  const pcb=(await eda.dmt_Pcb.getAllPcbsInfo())[0];
  const tab=await eda.dmt_EditorControl.openDocument(pcb.uuid);
  await sleep(4000);
  try{ await eda.dmt_EditorControl.activateDocument(tab); }catch(e){ out.errors.push('activate:'+e.message); }
  await sleep(1500);
  let comps=null;
  for(let i=0;i<15;i++){ try{ comps=await eda.pcb_PrimitiveComponent.getAll(); if(comps&&comps.length) break; }catch(e){ out.errors.push('getAll try'+i+':'+e.message); } await sleep(1000); }
  log('comps='+(comps?comps.length:'null'));
  if(!comps||!comps.length) throw new Error('no comps');
  // copper layer status
  try{
    const ls=await eda.pcb_Document.getLayerStatus();
    out.layerStatus=ls;
  }catch(e){ out.errors.push('layerStatus:'+e.message); }
  const rat=await eda.pcb_Document.getRatlines({});
  out.ratBefore=rat?rat.total:null;
  const props={cornerStyle:0, optimization:1, existingPrimitiveMode:'keep', layers:[1,2]};
  out.props=props;
  const job=await eda.pcb_Document.startAutoRouting(props);
  out.job=job;
  out.jobId=job&&(job.jobId||job.id||job.job_id);
  log('jobId='+out.jobId);
  out.ok=true;
}catch(e){ out.errors.push('FATAL:'+e.message+' | '+(e.stack||'')); }
return out;
