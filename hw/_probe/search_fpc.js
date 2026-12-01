const LIB='0819f05c4eef4c71ace90d822a990e87';
const qs=['FPC连接器 8P 0.5','FPC 0.5mm 8P','0.5mm 8P FPC','AFA01-S08','JS-0.5-8P','FPC-0.5-8P','SS8550'];
const out={};
for(const q of qs){
  try{const r=await eda.lib_Device.search(q,LIB,undefined,undefined,1,10);out[q]=(r&&r.length)?r.map(d=>({n:d.name,u:d.uuid,c:d.supplierId,fp:d.footprintName,fpu:d.footprintUuid})):[];}catch(e){out[q]='ERR '+e.message;}
}
return out;