const MM=39.3701;
const pads=(await eda.pcb_PrimitivePad.getAll())||[];
const sel=pads.filter(p=>{const id=String(p.getState_PrimitiveId&&p.getState_PrimitiveId()||'');return id.indexOf('6e0239cfa935a4c2')>=0;});
return {count:pads.length,matched:sel.length,list:sel.map(p=>({id:p.getState_PrimitiveId(),x:+(p.getState_X()/MM).toFixed(3),y:+(p.getState_Y()/MM).toFixed(3),net:p.getState_Net&&p.getState_Net()}))};