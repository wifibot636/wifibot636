const out={};
const pcb=(await eda.dmt_Pcb.getAllPcbsInfo())[0];
const tab=await eda.dmt_EditorControl.openDocument(pcb.uuid);const tabId=tab.tabId||tab;
await eda.dmt_EditorControl.activateDocument(tabId);await eda.dmt_EditorControl.waitForDocumentReady(tabId,60000);
let comps=await eda.pcb_PrimitiveComponent.getAll()||[];
const j1=comps.filter(c=>c.getState_Designator()==='J1')[0];
const HX=1082.67775, HY=688.97638, M=7.874; // 0.2mm in mil
async function padsStat(tag){
  const pads=await eda.pcb_PrimitivePad.getAll()||[];
  // J1 pads: those originally in left region; approximate by belonging to component? use position range near J1 anchor
  const jx=j1.getState_X(), jy=j1.getState_Y();
  const near=pads.filter(p=>Math.abs(p.getState_X()-jx)<700 && Math.abs(p.getState_Y()-jy)<700);
  const outN=near.length;
  const bad=near.filter(p=>{const x=p.getState_X(),y=p.getState_Y();return x<-HX+M||x>HX-M||y<-HY+M||y>HY-M;});
  return {tag, n:outN, bad:bad.length, minX:Math.min.apply(null,near.map(p=>p.getState_X())).toFixed(1), maxX:Math.max.apply(null,near.map(p=>p.getState_X())).toFixed(1), minY:Math.min.apply(null,near.map(p=>p.getState_Y())).toFixed(1), maxY:Math.max.apply(null,near.map(p=>p.getState_Y())).toFixed(1)};
}
const res=[];
for(const rot of [0,90,180,270]){
  await eda.pcb_PrimitiveComponent.modify(j1,{rotation:rot,x:-27.5*39.3701,y:-13.5*39.3701});
  await new Promise(r=>setTimeout(r,250));
  res.push(await padsStat('rot'+rot));
}
// restore to 270
await eda.pcb_PrimitiveComponent.modify(j1,{rotation:270,x:-27.5*39.3701,y:-13.5*39.3701});
await eda.pcb_Document.save();
out.res=res;
return out;