const MM=39.3701;
const out={ok:false,errors:[],steps:[]};
function sleep(ms){return new Promise(r=>setTimeout(r,ms));}
try{
  out.ready=await eda.dmt_Project.getReadyState();
  const pcb=(await eda.dmt_Pcb.getAllPcbsInfo())[0];
  out.pcb=pcb;
  const tab=await eda.dmt_EditorControl.openDocument(pcb.uuid);
  out.tab=tab;
  await sleep(5000);
  try{ out.activated=await eda.dmt_EditorControl.activateDocument(tab); }catch(e){ out.activatedErr=String(e&&e.message); }
  try{ out.waited=await eda.dmt_EditorControl.waitForDocumentReady(tab,60000); }catch(e){ out.waitedErr=String(e&&e.message); }
  await sleep(1500);
  let comps=null;
  for(let i=0;i<25;i++){
    try{ comps=await eda.pcb_PrimitiveComponent.getAll(); }catch(e){ comps=null; }
    if(comps&&comps.length) break;
    await sleep(1200);
  }
  if(!comps){ out.errors.push('comps null'); return out; }
  out.n=comps.length;
  out.comps=comps.map(c=>{const o={};try{o.d=c.getState_Designator();o.x=+(c.getState_X()/MM).toFixed(3);o.y=+(c.getState_Y()/MM).toFixed(3);o.rot=c.getState_Rotation();o.layer=c.getState_Layer();o.pid=c.getState_PrimitiveId();}catch(e){o.err=String(e&&e.message);}return o;});
  const byLayer={}; const byRot={};
  for(const c of out.comps){ byLayer[c.layer]=(byLayer[c.layer]||0)+1; byRot[c.rot]=(byRot[c.rot]||0)+1; }
  out.byLayer=byLayer; out.byRot=byRot;
  // pads / holes
  const pads=await eda.pcb_PrimitivePad.getAll();
  out.npads=pads?pads.length:null;
  out.holePads=(pads||[]).filter(p=>{try{const h=p.getState_Hole();return h&&h.length;}catch(e){return false;}})
     .map(p=>{const o={};try{o.n=String(p.getState_PadNumber());o.x=+(p.getState_X()/MM).toFixed(3);o.y=+(p.getState_Y()/MM).toFixed(3);o.layer=p.getState_Layer();o.hole=p.getState_Hole();o.met=p.getState_Metallization?p.getState_Metallization():null;}catch(e){o.err=String(e&&e.message);}return o;});
  // ratlines
  const rat=await eda.pcb_Document.getRatlines({});
  out.rat=rat&&rat.total!==undefined?rat.total:(Array.isArray(rat)?rat.length:null);
  // drc
  const drc=await eda.pcb_Drc.check(true,false,true);
  const items=[];
  function walk(n){ if(!n) return; if(Array.isArray(n)){for(const x of n) walk(x);return;} if(typeof n!=='object')return;
    if(n.errorType!==undefined){items.push(n);return;} for(const k of Object.keys(n)) walk(n[k]); }
  walk(drc);
  out.drcTotal=items.length;
  const by={};
  for(const v of items){ const k=v.errorType+' | '+(v.errorObjType||''); by[k]=(by[k]||0)+1; }
  out.drcByType=by;
  out.drcNonConn=items.filter(v=>v.errorType!=='Connection Error').map(v=>({t:v.errorType,ot:v.errorObjType,o1:(v.obj1||{}).suffix,o2:(v.obj2||{}).suffix,min:(v.explanation&&v.explanation.param)?v.explanation.param.minDistance:null}));
  try{ out.drcPass=await eda.pcb_Drc.check(true,false,false); }catch(e){ out.drcPassErr=String(e&&e.message); }
  out.ok=true;
}catch(e){ out.errors.push('FATAL:'+e.message+' | '+(e.stack||'')); }
return out;
