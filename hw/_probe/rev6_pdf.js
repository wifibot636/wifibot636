const out = { err: [] };
const PCB = 'd35ae42e90f8c146';
const EXP = 'E:/6_harness/car-edc/hw/car-edc-hw-v1/exports/';
try {
  const tab = await eda.dmt_EditorControl.openDocument(PCB);
  const tabId = (tab && tab.value !== undefined) ? tab.value : tab;
  try { await eda.dmt_EditorControl.activateDocument(tabId); } catch (e) { out.err.push('act:' + e); }
  try { await eda.dmt_EditorControl.waitForDocumentReady(tabId, 60000); } catch (e) { out.err.push('ready:' + e); }
  const f = await eda.pcb_ManufactureData.getPdfFile('car-edc-hw-v1_pcb_v0.3g-rev6', EPCB_PdfOutputMethod.MULTI_PAGE_PDF, { displayAttributesAsMenu: false, showOutlineOnly: false });
  out.pdf = f ? f.size : null;
  out.saved = await eda.sys_FileSystem.saveFileToFileSystem(EXP, f, 'car-edc-hw-v1_pcb_v0.3g-rev6.pdf');
} catch (e) { out.err.push('fatal:' + String(e)); }
return out;
