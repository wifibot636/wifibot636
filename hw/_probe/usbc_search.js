const LIB='0819f05c4eef4c71ace90d822a990e87';
const q=['USB-C 16P','USB TYPE-C','TYPE-C 16PIN','USB-C-SMD'];
const seen={};const res=[];
for(const k of q){const r=await eda.lib_Device.search(k,LIB,null,null,1,1)||[];
  for(const d of (Array.isArray(r)?r:(r.items||[]))){if(!d||!d.uuid)continue;if(seen[d.uuid])continue;seen[d.uuid]=1;res.push({name:d.name,l: d.libraryUuid, u:d.uuid, sup:d.supplierId});}}
return {n:res.length,res:res.slice(0,40)};