const MM=39.3701, HW=27.5*MM, HH=17.5*MM;
const comps=await eda.pcb_PrimitiveComponent.getAll()||[];
const j1=comps.find(c=>c.getState_Designator()==='J1');
const pads=(await eda.pcb_PrimitivePad.getAll())||[];
const mine=pads.filter(p=>String(p.getState_Net&&p.getState_Net()||'').indexOf('')>=0);
function flatten(l,o){for(const e of l||[]){if(Array.isArray(e))flatten(e,o);else if(e&&Array.isArray(e.list))flatten(e.list,o);else if(e&&e.errorObjType)o.push(e);}return o;}
const errs=flatten(await eda.pcb_Drc.check(true,false,true)||[],[]);
const border=errs.filter(e=>e.errorObjType.indexOf('Board Outline')>=0).map(e=>({t:e.errorObjType,o1:(e.obj1||{}).suffix,o2:(e.obj2||{}).suffix,d:(e.errData||{}).minDistance,clr:(e.errData||{}).clearance,pos:(e.errData||{}).position}));
// compute J1 own pads distance to board rect
const j1pads=(j1&&j1.getState_PrimitiveId)?pads.filter(p=>(p.getState_||0)&&true):pads;
return {j1:{x:j1.getState_X(),y:j1.getState_Y(),rot:j1.getState_Rotation?j1.getState_Rotation():null},border,padCount:pads.length};