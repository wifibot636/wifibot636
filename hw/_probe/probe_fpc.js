const LIB='0819f05c4eef4c71ace90d822a990e87';
const MM=39.3701;
const ids=['C9900008447','C19273926','C388536'];
const out={};
for(const id of ids){
  try{
    const ds=await eda.lib_Device.getByLcscIds([id],LIB);
    const d=ds&&ds[0];
    const g=await eda.lib_Footprint.getGeometry(d.footprintUuid,LIB);
    const f=x=>x==null?null:+(x/MM).toFixed(3);
    out[id]={name:d.name,uuid:d.uuid,fpUuid:d.footprintUuid,fpName:d.footprintName,
      attr:d.otherProperty||d.attributes||null,
      body:g?{x0:f(g.bodyBBox.minX),y0:f(g.bodyBBox.minY),x1:f(g.bodyBBox.maxX),y1:f(g.bodyBBox.maxY)}:null,
      pads:g&&g.pads?g.pads.map(p=>({n:p.padNumber||p.number,x:f(p.x),y:f(p.y),w:f(p.width||p.w),h:f(p.height||p.h)})):null};
  }catch(e){out[id]='ERR '+e.message;}
}
return out;