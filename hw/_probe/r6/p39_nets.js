// p39_nets.js - list nets needing routing, current track/via counts
const out={ok:false,errors:[]};
function sleep(ms){return new Promise(r=>setTimeout(r,ms));}
try{
  const pcb=(await eda.dmt_Pcb.getAllPcbsInfo())[0];
  const tab=await eda.dmt_EditorControl.openDocument(pcb.uuid);
  await sleep(3000);
  try{ await eda.dmt_EditorControl.waitForDocumentReady(tab,60000); }catch(e){ out.errors.push('wait:'+e.message); }
  try{ await eda.dmt_EditorControl.activateDocument(tab); }catch(e){ out.errors.push('act:'+e.message); }
  await sleep(1500);
  for(let i=0;i<15;i++){ try{ const c=await eda.pcb_PrimitiveComponent.getAll(); if(c&&c.length) break; }catch(e){} await sleep(800); }
  const rat=await eda.pcb_Document.getRatlines({});
  const nets={};
  for(const it of rat.items||[]){ const n=it.net||it.netName||'?'; nets[n]=(nets[n]||0)+1; }
  out.ratTotal=rat.total;
  out.nets=nets;
  out.netNames=Object.keys(nets).sort();
  out.pages=rat.total&&rat.items?Math.ceil(rat.total/rat.items.length):null;
  out.pageInfo=rat.pageId||rat.nextPage||null;
  // tracks / vias
  let lines=null,vias=null;
  try{ lines=await eda.pcb_PrimitiveLine.getAll(); }catch(e){ out.errors.push('lines:'+e.message); }
  try{ vias=await eda.pcb_PrimitiveVia.getAll(); }catch(e){ out.errors.push('vias:'+e.message); }
  out.nLines=lines?lines.length:null;
  out.nVias=vias?vias.length:null;
  // net count from netlist
  try{ const nl=await eda.pcb_Document.getNetList? null:null; }catch(e){}
  out.ok=true;
}catch(e){ out.errors.push('FATAL:'+e.message); }
return out;
