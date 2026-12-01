const EXP='E:/6_harness/car-edc/hw/car-edc-hw-v1/exports/';
const res={ok:false,errors:[],steps:[]};
try{
  res.expExists=await eda.sys_FileSystem.existsPathInFileSystem(EXP);
  const pdf=await eda.pcb_ManufactureData.getPdfFile('car-edc-hw-v1_pcb_v0.3g-rev6', EPCB_PdfOutputMethod.MULTI_PAGE_PDF, {displayAttributesAsMenu:false, showOutlineOnly:false});
  res.pdfGot=!!pdf;
  res.pdfSaved=await eda.sys_FileSystem.saveFileToFileSystem(EXP, pdf, 'car-edc-hw-v1_pcb_v0.3g-rev6.pdf');
  res.steps.push('pdf');
  const pnp=await eda.pcb_ManufactureData.getPickAndPlaceFile('car-edc-hw-v1_CPL_v0.3g-rev6','xlsx','mm');
  res.pnpGot=!!pnp;
  res.pnpSaved=await eda.sys_FileSystem.saveFileToFileSystem(EXP, pnp, 'car-edc-hw-v1_CPL_v0.3g-rev6.xlsx');
  res.steps.push('cpl');
  const netl=await eda.pcb_ManufactureData.getNetlistFile('car-edc-hw-v1_pcbnet_rev6', ESYS_NetlistType.JLCEDA_PRO);
  res.netGot=!!netl;
  if(netl){ res.netSaved=await eda.sys_FileSystem.saveFileToFileSystem(EXP, netl, 'car-edc-hw-v1_pcbnet_v0.3g-rev6.net'); res.steps.push('netlist'); }
  res.ok=true;
}catch(e){ res.errors.push('FATAL:'+e.message+' | '+(e.stack||'')); }
return res;
