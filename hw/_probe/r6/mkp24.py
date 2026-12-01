# -*- coding: utf-8 -*-
import json, sys
sys.stdout.reconfigure(encoding='utf-8')
rows=json.load(open('plan_final.json',encoding='utf-8'))
# 记录 C12 微调
for r in rows:
    if r['d']=='C12': r['y']=9.1
rows_s=sorted(rows,key=lambda r:r['d'])
tbl=[{"d":r['d'],"x":r['x'],"y":r['y'],"rot":r['rot'],"layer":r['layer']} for r in rows_s]
js = r'''// p24_apply.js - 写回 81 器件坐标/旋转/层 + 2x Ø2.7 NPTH 安装孔 + 保存
const MM=39.3701;
const TABLE = __TABLE__;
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
'''
js=js.replace('__TABLE__',json.dumps(tbl,ensure_ascii=False))
open('p24_apply.js','w',encoding='utf-8').write(js)
print('wrote p24_apply.js table',len(tbl))
