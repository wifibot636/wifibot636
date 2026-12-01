const out={};const LIB='0819f05c4eef4c71ace90d822a990e87';const MM=39.3701;
for(const cp of ['C9900016186','C9900000202','C9900238837']){
  const dev=await eda.lib_Device.getByLcscIds([cp],LIB);const d=Array.isArray(dev)?dev[0]:dev;
  if(!d){out[cp]='nf';continue;}
  const g=await eda.lib_Footprint.getGeometry(d.footprintUuid,LIB);
  const pads=(g&&g.pads)||[];
  const xs=pads.map(p=>p.x/MM), ys=pads.map(p=>p.y/MM);
  out[cp]={name:d.name,fp:d.footprintName,devUuid:d.uuid,fpUuid:d.footprintUuid,n:pads.length,
    padBBox:[+Math.min.apply(null,xs).toFixed(2),+Math.min.apply(null,ys).toFixed(2),+Math.max.apply(null,xs).toFixed(2),+Math.max.apply(null,ys).toFixed(2)],
    body:g.bodyBBox?[+(g.bodyBBox.minX/MM).toFixed(2),+(g.bodyBBox.minY/MM).toFixed(2),+(g.bodyBBox.maxX/MM).toFixed(2),+(g.bodyBBox.maxY/MM).toFixed(2)]:null,
    pads:pads.map(p=>({n:p.number||p.name,x:+(p.x/MM).toFixed(2),y:+(p.y/MM).toFixed(2),w:+(p.width/MM).toFixed(2),h:+(p.height/MM).toFixed(2)})).slice(0,24)};
}
return out;