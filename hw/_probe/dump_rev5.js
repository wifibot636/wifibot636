const MM=39.3701;
const comps=await eda.pcb_PrimitiveComponent.getAll()||[];
const out=comps.map(c=>({ref:c.getState_Designator(),layer:c.getState_Layer(),rot:c.getState_Rotation?c.getState_Rotation():0,x:+(c.getState_X()/MM).toFixed(3),y:+(c.getState_Y()/MM).toFixed(3)}));
out.sort((a,b)=>a.ref.localeCompare(b.ref,'en'));
return {count:out.length,comps:out};