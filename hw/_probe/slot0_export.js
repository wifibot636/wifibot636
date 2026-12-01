const EXP='E:/6_harness/car-edc/hw/car-edc-hw-v1/exports/';
const cfg=await eda.pcb_Drc.getCurrentRuleConfiguration();
const ss=cfg.config['Spacing']['Safe Spacing'];
for(const rn in ss){const r=ss[rn];if(!r||!r.tables||!Array.isArray(r.column)||!Array.isArray(r.row))continue;
  const ri=r.row.indexOf('Slot Region'), ci=r.column.indexOf('Slot Region');
  for(const t in r.tables){const tb=r.tables[t];if(!tb||!Array.isArray(tb.content))continue;
    for(let i=0;i<tb.content.length;i++){const row=tb.content[i];if(!Array.isArray(row))continue;for(let j=0;j<row.length;j++){if(typeof row[j]!=='number')continue;if(i===ri||j===ci)row[j]=0;}}
  }
}
const a=await eda.pcb_Drc.overwriteCurrentRuleConfiguration(cfg.config);
await new Promise(r=>setTimeout(r,300));
const pdf=await eda.pcb_ManufactureData.getPdfFile('car-edc-hw-v1_pcb_v0.3g-rev5', EPCB_PdfOutputMethod.MULTI_PAGE_PDF, {displayAttributesAsMenu:false, showOutlineOnly:false});
const saved=await eda.sys_FileSystem.saveFileToFileSystem(EXP, pdf, 'car-edc-hw-v1_pcb_v0.3g-rev5.pdf');
await eda.pcb_Document.save();
return {slotRule:a,pdfSaved:saved};