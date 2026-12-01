// p38_start2.js - robust readiness then start autoroute job
const out={ok:false,steps:[],errors:[]};
function log(m){out.steps.push(m);}
function sleep(ms){return new Promise(r=>setTimeout(r,ms));}
try{
  const pcb=(await eda.dmt_Pcb.getAllPcbsInfo())[0];
  const tab=await eda.dmt_EditorControl.openDocument(pcb.uuid);
  out.tab=tab;
  await sleep(3000);
  try{ out.ready=await eda.dmt_EditorControl.waitForDocumentReady(tab,60000); }catch(e){ out.errors.push('waitReady:'+e.message); }
  try{ out.act=await eda.dmt_EditorControl.activateDocument(tab); }catch(e){ out.errors.push('activate:'+e.message); }
  await sleep(2000);
  try{ out.readyState=await eda.dmt_EditorControl.getDocumentReadyState(tab); }catch(e){ out.errors.push('readyState:'+e.message); }
  let comps=null;
  for(let i=0;i<20;i++){ try{ comps=await eda.pcb_PrimitiveComponent.getAll(); if(comps&&comps.length) break; }catch(e){ out.errors.push('getAll try'+i+':'+e.message); } await sleep(1000); }
  log('comps='+(comps?comps.length:'null'));
  if(!comps||!comps.length) throw new Error('no comps');
  try{ out.zoom=await eda.pcb_Document.zoomToBoardOutline(); }catch(e){ out.errors.push('zoom:'+e.message); }
  await sleep(1200);
  const props={cornerStyle:0, optimization:1, existingPrimitiveMode:'keep', layers:[1,2]};
  out.props=props;
  const job=await eda.pcb_Document.startAutoRouting(props);
  out.job=job;
  out.jobId=job&&(job.jobId||job.id||job.job_id||job.handle);
  log('jobId='+out.jobId);
  if(out.jobId){ await sleep(1500); try{ out.status=await eda.pcb_Document.getAutoJobStatus(out.jobId); }catch(e){ out.errors.push('status:'+e.message); } }
  out.ok=true;
}catch(e){ out.errors.push('FATAL:'+e.message+' | '+(e.stack||'')); }
return out;
