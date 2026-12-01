// p24_apply.js - 写回 81 器件坐标/旋转/层 + 2x Ø2.7 NPTH 安装孔 + 保存
const MM=39.3701;
const TABLE = [{"d": "C1", "x": -25.35, "y": 12.1, "rot": 0, "layer": 1}, {"d": "C10", "x": 7.05, "y": 14.35, "rot": 0, "layer": 1}, {"d": "C11", "x": 21.0, "y": 1.9, "rot": 0, "layer": 1}, {"d": "C12", "x": 18.45, "y": 9.1, "rot": 0, "layer": 1}, {"d": "C13", "x": 15.8, "y": 12.5, "rot": 0, "layer": 1}, {"d": "C14", "x": 23.0, "y": 1.9, "rot": 0, "layer": 1}, {"d": "C15", "x": -13.65, "y": 0.4, "rot": 0, "layer": 1}, {"d": "C16", "x": 0.75, "y": 14.35, "rot": 0, "layer": 1}, {"d": "C17", "x": -20.4, "y": -5.0, "rot": 0, "layer": 1}, {"d": "C18", "x": 12.45, "y": -7.25, "rot": 0, "layer": 1}, {"d": "C19", "x": 21.0, "y": -0.6, "rot": 0, "layer": 1}, {"d": "C2", "x": 25.05, "y": -3.65, "rot": 0, "layer": 1}, {"d": "C20", "x": 25.05, "y": -6.35, "rot": 0, "layer": 1}, {"d": "C21", "x": 18.5, "y": 10.5, "rot": 0, "layer": 1}, {"d": "C22", "x": 9.75, "y": 12.1, "rot": 0, "layer": 1}, {"d": "C23", "x": 25.05, "y": -9.05, "rot": 0, "layer": 1}, {"d": "C24", "x": 13.8, "y": -5.0, "rot": 0, "layer": 1}, {"d": "C25", "x": 25.05, "y": -11.3, "rot": 0, "layer": 1}, {"d": "C26", "x": 25.05, "y": -14.0, "rot": 0, "layer": 1}, {"d": "C27", "x": -15.0, "y": -2.3, "rot": 0, "layer": 1}, {"d": "C28", "x": 13.8, "y": 14.35, "rot": 0, "layer": 1}, {"d": "C29", "x": 21.0, "y": 4.3, "rot": 0, "layer": 2}, {"d": "C3", "x": 15.15, "y": -9.5, "rot": 0, "layer": 1}, {"d": "C30", "x": 23.0, "y": 4.3, "rot": 0, "layer": 2}, {"d": "C31", "x": 22.6, "y": 6.0, "rot": 0, "layer": 2}, {"d": "C4", "x": 3.45, "y": 12.55, "rot": 0, "layer": 1}, {"d": "C5", "x": -0.6, "y": 1.3, "rot": 0, "layer": 1}, {"d": "C6", "x": 4.8, "y": 1.3, "rot": 0, "layer": 1}, {"d": "C7", "x": 7.5, "y": 9.85, "rot": 0, "layer": 1}, {"d": "C8", "x": -11.4, "y": 4.9, "rot": 0, "layer": 1}, {"d": "C9", "x": 10.2, "y": 8.95, "rot": 0, "layer": 1}, {"d": "D1", "x": -16.8, "y": 4.9, "rot": 0, "layer": 1}, {"d": "D2", "x": -14.0, "y": 7.0, "rot": 0, "layer": 1}, {"d": "D3", "x": 5.7, "y": -15.35, "rot": 0, "layer": 1}, {"d": "D4", "x": 4.8, "y": -13.1, "rot": 0, "layer": 1}, {"d": "D5", "x": 12.406, "y": -4.129, "rot": 0, "layer": 1}, {"d": "D6", "x": 21.45, "y": 13.35, "rot": 0, "layer": 1}, {"d": "FPC1", "x": 21.658, "y": 7.2, "rot": 90, "layer": 1}, {"d": "J1", "x": -23.88, "y": -11.95, "rot": 270, "layer": 2}, {"d": "J2", "x": -12.0, "y": 13.8, "rot": 0, "layer": 2}, {"d": "J4", "x": 20.0, "y": -1.6, "rot": 0, "layer": 2}, {"d": "J5", "x": -24.728, "y": 1.048, "rot": 90, "layer": 2}, {"d": "JP1", "x": 10.5, "y": 3.0, "rot": 0, "layer": 1}, {"d": "JP2", "x": 17.5, "y": 3.0, "rot": 0, "layer": 1}, {"d": "Q1", "x": 17.5, "y": 6.5, "rot": 0, "layer": 1}, {"d": "Q2", "x": -13.0, "y": 10.5, "rot": 0, "layer": 1}, {"d": "Q3", "x": 24.0, "y": 8.3, "rot": 0, "layer": 2}, {"d": "R1", "x": -16.8, "y": 3.1, "rot": 0, "layer": 1}, {"d": "R10", "x": -20.4, "y": -0.05, "rot": 0, "layer": 1}, {"d": "R11", "x": -19.541, "y": -6.508, "rot": 0, "layer": 1}, {"d": "R12", "x": -19.05, "y": -3.2, "rot": 0, "layer": 1}, {"d": "R13", "x": -20.4, "y": 3.1, "rot": 0, "layer": 1}, {"d": "R14", "x": -17.7, "y": 1.3, "rot": 0, "layer": 1}, {"d": "R15", "x": -11.85, "y": 3.1, "rot": 0, "layer": 1}, {"d": "R16", "x": 13.8, "y": -2.3, "rot": 0, "layer": 1}, {"d": "R17", "x": -10.95, "y": 1.3, "rot": 0, "layer": 1}, {"d": "R18", "x": -8.25, "y": 0.4, "rot": 0, "layer": 1}, {"d": "R19", "x": -12.3, "y": -1.4, "rot": 0, "layer": 1}, {"d": "R2", "x": -16.8, "y": -0.5, "rot": 0, "layer": 1}, {"d": "R20", "x": -5.55, "y": 0.4, "rot": 0, "layer": 1}, {"d": "R21", "x": 20.6, "y": 8.3, "rot": 180, "layer": 2}, {"d": "R3", "x": -0.6, "y": 12.55, "rot": 0, "layer": 1}, {"d": "R4", "x": 3.45, "y": 14.35, "rot": 0, "layer": 1}, {"d": "R5", "x": 2.1, "y": 1.75, "rot": 0, "layer": 1}, {"d": "R6", "x": 8.85, "y": 7.15, "rot": 0, "layer": 1}, {"d": "R7", "x": 11.1, "y": 13.9, "rot": 0, "layer": 1}, {"d": "R8", "x": -19.45, "y": -16.29, "rot": 0, "layer": 1}, {"d": "R9", "x": 6.15, "y": 12.55, "rot": 0, "layer": 1}, {"d": "SW1", "x": -25.2, "y": -5.8, "rot": 90, "layer": 1}, {"d": "SW10", "x": 0.0, "y": -11.0, "rot": 90, "layer": 1}, {"d": "SW6", "x": 6.5, "y": -7.5, "rot": 0, "layer": 1}, {"d": "SW7", "x": 11.5, "y": -14.5, "rot": 0, "layer": 1}, {"d": "SW8", "x": -9.29, "y": -11.3, "rot": 270, "layer": 1}, {"d": "SW9", "x": 20.0, "y": -11.0, "rot": 90, "layer": 1}, {"d": "U1", "x": 2.0, "y": 7.0, "rot": 0, "layer": 1}, {"d": "U2", "x": -20.0, "y": 12.5, "rot": 0, "layer": 1}, {"d": "U3", "x": 24.2, "y": -0.6, "rot": 0, "layer": 1}, {"d": "U4", "x": 14.0, "y": 10.0, "rot": 0, "layer": 1}, {"d": "U5", "x": -7.0, "y": 8.0, "rot": 0, "layer": 1}, {"d": "U6", "x": -20.0, "y": 5.5, "rot": 0, "layer": 1}, {"d": "Y1", "x": -6.0, "y": 3.5, "rot": 0, "layer": 1}];
const result={ok:false,steps:[],errors:[]};
function log(m){result.steps.push(m);}
function sleep(ms){return new Promise(r=>setTimeout(r,ms));}
try{
  const pcb=(await eda.dmt_Pcb.getAllPcbsInfo())[0];
  const tab=await eda.dmt_EditorControl.openDocument(pcb.uuid);
  await sleep(5000);
  const tree=await eda.dmt_EditorControl.getSplitScreenTree();
  log('tree ok');
  try{ await eda.dmt_EditorControl.activateDocument(tab); }catch(e){ result.errors.push('activate:'+e.message); }
  await sleep(1500);
  let comps=null;
  for(let i=0;i<20;i++){ try{ comps=await eda.pcb_PrimitiveComponent.getAll(); if(comps&&comps.length) break; }catch(e){ result.errors.push('getAll try'+i+':'+e.message); } await sleep(1000); }
  log('comps='+(comps?comps.length:'null'));
  if(!comps||!comps.length){ result.errors.push('no comps'); throw new Error('no comps'); }
  const byDes={};
  for(const c of comps){ byDes[c.getState_Designator()]=c; }
  const missing=TABLE.filter(t=>!byDes[t.d]).map(t=>t.d);
  log('missing in doc: '+JSON.stringify(missing));
  let done=0;
  for(const t of TABLE){
    const c=byDes[t.d]; if(!c) continue;
    try{
      await eda.pcb_PrimitiveComponent.modify(c.getState_PrimitiveId(), {x:t.x*MM, y:t.y*MM, rotation:t.rot, layer:t.layer});
      done++;
    }catch(e){ result.errors.push('mod '+t.d+':'+e.message); }
  }
  log('modified '+done+'/'+TABLE.length);
  await sleep(1000);
  // 安装孔 2x Ø2.7 NPTH  @ board(+-25.3, 16.0)
  const holes=[];
  for(const hx of [-25.3,25.3]){
    try{
      const p=await eda.pcb_PrimitivePad.create(12, '', hx*MM, 16.0*MM, 0, ['ELLIPSE',106.3,106.3], '', ['ROUND',106.3], 0,0,0, false, 0);
      holes.push(p? p.getState_PrimitiveId(): null);
    }catch(e){ result.errors.push('hole '+hx+':'+e.message); }
  }
  log('holes created: '+JSON.stringify(holes));
  await sleep(800);
  const sv=await eda.pcb_Document.save();
  log('save='+JSON.stringify(sv));
  // 读回校验
  await sleep(1500);
  const comps2=await eda.pcb_PrimitiveComponent.getAll();
  const back={};
  for(const c of comps2){ back[c.getState_Designator()]={x:c.getState_X()/MM,y:c.getState_Y()/MM,rot:c.getState_Rotation(),layer:c.getState_Layer()}; }
  result.n=comps2.length;
  result.readback=back;
  const pads2=await eda.pcb_PrimitivePad.getAll();
  result.npads=pads2?pads2.length:null;
  result.ok=true;
}catch(e){ result.errors.push('FATAL:'+e.message+' | '+(e.stack||'')); }
return result;
