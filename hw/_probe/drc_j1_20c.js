function flatten(l,o){for(const e of l||[]){if(Array.isArray(e))flatten(e,o);else if(e&&Array.isArray(e.list))flatten(e.list,o);else if(e&&e.errorObjType)o.push(e);}return o;}
const errs=flatten(await eda.pcb_Drc.check(true,false,true)||[],[]);
const b=errs.filter(e=>e.errorObjType.indexOf('Board Outline')>=0);
return {n:b.length,full:b.map(e=>({t:e.errorObjType,o2:(e.obj2||{}).suffix,exp:(e.explanation&&e.explanation.param)||null,err:(e.errData||{}).errorType}))};