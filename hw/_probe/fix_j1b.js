const MM=39.3701;
const comps=await eda.pcb_PrimitiveComponent.getAll()||[];
const j1=comps.find(c=>c.getState_Designator()==='J1');
await eda.pcb_PrimitiveComponent.modify(j1,{y:-11.95*MM});
await new Promise(r=>setTimeout(r,400));
await eda.pcb_Document.save();
function flatten(l,o){for(const e of l||[]){if(Array.isArray(e))flatten(e,o);else if(e&&Array.isArray(e.list))flatten(e.list,o);else if(e&&e.errorObjType)o.push(e);}return o;}
const errs=flatten(await eda.pcb_Drc.check(true,false,true)||[],[]);
const t={};errs.forEach(e=>{t[e.errorObjType]=(t[e.errorObjType]||0)+1;});
const bad=errs.filter(e=>e.errorObjType.indexOf(' to ')>0||e.errorObjType==='Netlist Error').map(e=>({t:e.errorObjType,o2:(e.obj2||{}).suffix,min:(e.errData||{}).minDistance}));
const pads=(await eda.pcb_PrimitivePad.getAll())||[];
const jp=pads.filter(p=>String(p.getState_PrimitiveId()).indexOf('6e0239cfa935a4c2')>=0).map(p=>({id:p.getState_PrimitiveId(),x:+(p.getState_X()/MM).toFixed(3),y:+(p.getState_Y()/MM).toFixed(3)}));
const rat=await eda.pcb_Document.getRatlines({});
return {j1:{x:+(j1.getState_X()/MM).toFixed(2),y:+(j1.getState_Y()/MM).toFixed(2)},byType:t,bad,ratlines:(rat&&rat.total),pads:jp.filter(p=>p.x<-25||p.y<-16)};