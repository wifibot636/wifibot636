const pcb=(await eda.dmt_Pcb.getAllPcbsInfo())[0];
const tab=await eda.dmt_EditorControl.openDocument(pcb.uuid);const tabId=tab.tabId||tab;
await eda.dmt_EditorControl.activateDocument(tabId);await eda.dmt_EditorControl.waitForDocumentReady(tabId,60000);
const cfg=await eda.pcb_Drc.getCurrentRuleConfiguration();
const ss=cfg.config['Spacing']['Safe Spacing'];
let n=0;
for(const rn in ss){const r=ss[rn];if(!r||!r.tables)continue;for(const t in r.tables){const tb=r.tables[t];if(!tb||!Array.isArray(tb.content))continue;
  for(let i=0;i<tb.content.length;i++){const row=tb.content[i];if(!Array.isArray(row))continue;for(let j=0;j<row.length;j++){if(typeof row[j]==='number'){row[j]=0.2;n++;}}}}}
const ov=await eda.pcb_Drc.overwriteCurrentRuleConfiguration(cfg.config||cfg);
let r=null,err=null;
try{r=await eda.pcb_Document.autoRouting();}catch(e){err=e.message;}
return {n,ov,success:r&&r.success,total:r&&r.totalNetsCount,ok:r&&r.successNetsCount,dur:r&&r.duration,err};