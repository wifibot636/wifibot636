const comps=await eda.pcb_PrimitiveComponent.getAll()||[];
function row(c){return {ref:c.getState_Designator(),rawX:c.getState_X(),rawY:c.getState_Y(),rot:c.getState_Rotation&&c.getState_Rotation()};}
function f(ref){const c=comps.find(x=>x.getState_Designator()===ref);return c?row(c):null;}
const u1=f('U1'),j1=f('J1'),c1=f('C1'),sw8=f('SW8');
let detail=null;
const jc=comps.find(x=>x.getState_Designator()==='J1');
if(jc&&eda.pcb_PrimitiveComponent.get){try{detail=await eda.pcb_PrimitiveComponent.get(jc.getState_PrimitiveId());}catch(e){detail='err:'+e.message;}}
return {u1,j1,c1,sw8,detailType:typeof detail,detail:detail&&detail.getState_X?{x:detail.getState_X(),y:detail.getState_Y()}:String(detail).slice(0,200)};