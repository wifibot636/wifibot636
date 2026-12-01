const EXP='E:/6_harness/car-edc/hw/car-edc-hw-v1/exports/';
const res={ok:false,errors:[],steps:[]};
function sleep(ms){return new Promise(r=>setTimeout(r,ms));}
try{
  const pcb=(await eda.dmt_Pcb.getAllPcbsInfo())[0];
  const tab=await eda.dmt_EditorControl.openDocument(pcb.uuid);
  await sleep(5000);
  try{ await eda.dmt_EditorControl.activateDocument(tab); }catch(e){ res.actErr=String(e&&e.message); }
  await sleep(1500);
  let comps=null;
  for(let i=0;i<25;i++){ try{ comps=await eda.pcb_PrimitiveComponent.getAll(); }catch(e){ comps=null; } if(comps&&comps.length) break; await sleep(1200); }
  res.n=comps?comps.length:null;
  res.steps.push('doc');
  const t0=Date.now();
  const pdf=await eda.pcb_ManufactureData.getPdfFile('car-edc-hw-v1_pcb_v0.3g-rev6', EPCB_PdfOutputMethod.MULTI_PAGE_PDF, {displayAttributesAsMenu:false, showOutlineOnly:false});
  res.pdfDt=Date.now()-t0;
  res.pdfGot=!!pdf;
  if(pdf){
    res.pdfSaved=await eda.sys_FileSystem.saveFileToFileSystem(EXP, pdf, 'car-edc-hw-v1_pcb_v0.3g-rev6.pdf');
    res.steps.push('pdfSaved');
  }
  res.ok=true;
}catch(e){ res.errors.push('FATAL:'+e.message+' | '+(e.stack||'')); }
return res;
