const LIB='0819f05c4eef4c71ace90d822a990e87';
const out={items:[]};
for(const cp of ['C9900000202']){
  const dev=await eda.lib_Device.getByLcscIds([cp],LIB);
  if(!dev||!dev.length){out.items.push({cp,miss:true});continue;}
  const d=dev[0];
  out.items.push({cp,name:d.name,uuid:d.uuid,footprintUuid:d.footprintUuid,supplierId:d.supplierId,desc:d.description});
  const fpUuid=d.footprintUuid;
  if(fpUuid){
    const g=await eda.lib_Footprint.getGeometry(fpUuid,LIB);
    if(g){
      const MM=39.3701;
      out.items[out.items.length-1].bodyBBox=g.bodyBBox?{x:[g.bodyBBox.minX/MM,g.bodyBBox.maxX/MM],y:[g.bodyBBox.minY/MM,g.bodyBBox.maxY/MM]}:null;
      out.items[out.items.length-1].pads=(g.pads||[]).map(p=>({n:p.padNumber,x:+(p.x/MM).toFixed(2),y:+(p.y/MM).toFixed(2),w:+(p.width/MM).toFixed(2),h:+(p.height/MM).toFixed(2)}));
    }
  }
  const sym=await eda.lib_Symbol.getGeometry(d.symbolUuid||(d.symbol&&d.symbol.uuid),LIB);
  if(sym&&sym.pins)out.items[out.items.length-1].pins=sym.pins.length;
}
return out;