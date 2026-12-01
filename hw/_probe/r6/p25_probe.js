const MM=39.3701;
const out={ok:false,errors:[]};
function sleep(ms){return new Promise(r=>setTimeout(r,ms));}
try{
  const pcb=(await eda.dmt_Pcb.getAllPcbsInfo())[0];
  const tab=await eda.dmt_EditorControl.openDocument(pcb.uuid);
  await sleep(5000);
  let comps=null;
  for(let i=0;i<20;i++){ try{ comps=await eda.pcb_PrimitiveComponent.getAll(); if(comps&&comps.length) break;}catch(e){out.errors.push('getAll'+i+e.message);} await sleep(1000);}
  out.n=comps?comps.length:null;
  // FPC1 pads abs
  const fpc=comps.find(c=>c.getState_Designator()==='FPC1');
  if(fpc){
    const pins=await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(fpc.getState_PrimitiveId());
    out.fpcPins=pins.map(p=>({n:String(p.getState_PadNumber()),x:+(p.getState_X()/MM).toFixed(3),y:+(p.getState_Y()/MM).toFixed(3),r:p.getState_Rotation(),layer:p.getState_Layer()}));
  }
  // pads: holes
  const pads=await eda.pcb_PrimitivePad.getAll();
  out.npads=pads?pads.length:null;
  out.holePads=(pads||[]).filter(p=>{try{const h=p.getState_Hole();return h&&h.length;}catch(e){return false;}})
     .map(p=>({n:String(p.getState_PadNumber()),x:+(p.getState_X()/MM).toFixed(3),y:+(p.getState_Y()/MM).toFixed(3),layer:p.getState_Layer(),hole:p.getState_Hole(),met:p.getState_Metallization?p.getState_Metallization():null}));
  // ratlines
  const rat=await eda.pcb_Document.getRatlines({});
  out.rat=rat&&rat.total!==undefined?rat.total:(Array.isArray(rat)?rat.length:null);
  // DRC
  const drc=await eda.pcb_Drc.check(true,false,true);
  const flat=[];
  function walk(node,path){
    if(!node) return;
    if(Array.isArray(node)){ for(const n of node) walk(n,path); return; }
    if(typeof node!=='object') return;
    if(node.count!==undefined && (node.list||node.errorType||node.errorObjType)){
      flat.push({path:path.join('>'),name:node.name,errorType:node.errorType,errorObjType:node.errorObjType,ruleName:node.ruleName,count:node.count,
        sample:(node.list&&node.list[0])?JSON.stringify(node.list[0]).slice(0,400):null});
      return;
    }
    for(const k of Object.keys(node)) walk(node[k], path.concat(k));
  }
  walk(drc,[]);
  out.drc=flat;
  out.ok=true;
}catch(e){ out.errors.push('FATAL:'+e.message+' | '+(e.stack||'')); }
return out;
