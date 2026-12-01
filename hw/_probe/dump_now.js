const MM=39.3701;
const comps=await eda.pcb_PrimitiveComponent.getAll()||[];
const out=comps.map(c=>({ref:c.getState_Designator(),x:+(c.getState_X()/MM).toFixed(2),y:+(c.getState_Y()/MM).toFixed(2),rot:c.getState_Rotation?c.getState_Rotation():0,layer:c.getState_Layer()}));
return {count:out.length,comps:out};