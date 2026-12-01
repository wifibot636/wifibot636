const MM=39.3701, HW=27.5*MM, HH=17.5*MM;
const HW1=HW-12, HH1=HH-12;
function flatten(l,o){for(const e of l||[]){if(Array.isArray(e))flatten(e,o);else if(e&&Array.isArray(e.list))flatten(e.list,o);else if(e&&e.errorObjType)o.push(e);}return o;}
const errs=flatten(await eda.pcb_Drc.check(true,false,true)||[],[]);
const b=errs.filter(e=>e.errorObjType.indexOf('Board Outline')>=0);
const pads=(await eda.pcb_PrimitivePad.getAll())||[];
const edge=pads.filter(p=>{const x=p.getState_X(),y=p.getState_Y();return Math.abs(x)>HW1||Math.abs(y)>HH1;}).map(p=>({x:+(p.getState_X()/MM).toFixed(3),y:+(p.getState_Y()/MM).toFixed(3),net:p.getState_Net&&p.getState_Net(),id:p.getState_PrimitiveId&&p.getState_PrimitiveId()}));
return {err0:JSON.stringify(b[0]).slice(0,3000),edgeCount:edge.length,edge:edge.slice(0,40)};