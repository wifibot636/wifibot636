const EXP='E:/6_harness/car-edc/hw/car-edc-hw-v1/exports/';
const res={ok:false,errors:[]};
try{
  const t0=Date.now();
  const pnp=await eda.pcb_ManufactureData.getPickAndPlaceFile('car-edc-hw-v1_CPL_v0.3g-rev6','xlsx','mm');
  res.dt=Date.now()-t0; res.got=!!pnp;
  res.saved=await eda.sys_FileSystem.saveFileToFileSystem(EXP, pnp, 'car-edc-hw-v1_CPL_v0.3g-rev6.xlsx');
  res.ok=true;
}catch(e){ res.errors.push('FATAL:'+e.message+' | '+(e.stack||'')); }
return res;
