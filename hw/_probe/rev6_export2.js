const out = { err: [] };
const PCB = 'd35ae42e90f8c146';
const EXP = 'E:/6_harness/car-edc/hw/car-edc-hw-v1/exports/';
try {
  const tab = await eda.dmt_EditorControl.openDocument(PCB);
  const tabId = (tab && tab.value !== undefined) ? tab.value : tab;
  try { await eda.dmt_EditorControl.activateDocument(tabId); } catch (e) { out.err.push('act:' + e); }
  try { await eda.dmt_EditorControl.waitForDocumentReady(tabId, 60000); } catch (e) { out.err.push('ready:' + e); }
  const pnp = await eda.pcb_ManufactureData.getPickAndPlaceFile('car-edc-hw-v1_CPL_v0.3g-rev6', 'xlsx', 'mm');
  out.pnp = pnp ? pnp.size : null;
  out.pnpSaved = await eda.sys_FileSystem.saveFileToFileSystem(EXP, pnp, 'car-edc-hw-v1_CPL_v0.3g-rev6.xlsx');
  const bom = await eda.pcb_ManufactureData.getBomFile('car-edc-hw-v1_BOM_pcb_v0.3g-rev6', 'xlsx');
  out.bom = bom ? bom.size : null;
  out.bomSaved = await eda.sys_FileSystem.saveFileToFileSystem(EXP, bom, 'car-edc-hw-v1_BOM_pcb_v0.3g-rev6.xlsx');
  const g = await eda.pcb_ManufactureData.getGerberFile('car-edc-hw-v1_gerber_v0.3g-rev6');
  out.gerber = g ? g.size : null;
  out.gerberSaved = await eda.sys_FileSystem.saveFileToFileSystem(EXP, g, 'car-edc-hw-v1_gerber_v0.3g-rev6.zip');
  out.save = await eda.pcb_Document.save();
} catch (e) { out.err.push('fatal:' + String(e)); }
return out;
