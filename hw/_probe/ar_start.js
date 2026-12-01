const MM=39.3701;
const comps=await eda.pcb_PrimitiveComponent.getAll()||[];const by={};comps.forEach(c=>by[c.getState_Designator()]=c);
await eda.pcb_PrimitiveComponent.modify(by['J1'],{y:-11.90*MM});
await new Promise(r=>setTimeout(r,400));await eda.pcb_Document.save();
function flatten(l,o){for(const e of l||[]){if(Array.isArray(e))flatten(e,o);else if(e&&Array.isArray(e.list))flatten(e.list,o);else if(e&&e.errorObjType)o.push(e);}return o;}
const before=flatten(await eda.pcb_Drc.check(true,false,true)||[],[]);
const rat0=await eda.pcb_Document.getRatlines({});
const props={RoutingNets:[''], ignoreNets:['NC'], cornerStyle: EPCB_AutoRoutingCornerStyle.DEGREE_45, optimization: EPCB_AutoRoutingOptimization.COMPLETION, layers:[1,2]};
let job=null,err=null;
try{job=await eda.pcb_Document.startAutoRouting(props);}catch(e){err=e.message;}
return {j1:{x:by['J1'].getState_X()/MM,y:by['J1'].getState_Y()/MM},drcBefore:before.length,ratlinesBefore:rat0&&rat0.total,job:job?JSON.stringify(job).slice(0,300):null,err};