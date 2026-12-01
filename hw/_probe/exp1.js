const sleep = ms => new Promise(r => setTimeout(r, ms));
const EXP = 'E:/6_harness/car-edc/hw/car-edc-hw-v1/exports/';
const out = { steps: [], err: [] };
try {
  const cur = await eda.dmt_Project.getCurrentProjectInfo();
  const curV = cur.value !== undefined ? cur.value : cur;
  const P = (curV && curV.uuid) || '';
  const sl = await eda.dmt_Schematic.getAllSchematicsInfo();
  const slv = sl.value !== undefined ? sl.value : sl;
  const sla = Array.isArray(slv) ? slv : (slv && slv.items) || [];
  const sch = sla[0];
  const info = await eda.dmt_Schematic.getSchematicInfo(sch.uuid);
  const iv = info.value !== undefined ? info.value : info;
  const page = iv.page[0];
  out.base = { P, sch: sch.name, page: page.name };
  // open page so exports target it
  const tab = await eda.dmt_EditorControl.openDocument(page.uuid);
  const tabId = tab.value !== undefined ? tab.value : tab;
  await eda.dmt_EditorControl.activateDocument(tabId);
  const ready = await eda.dmt_EditorControl.waitForDocumentReady(tabId, 60000);
  out.ready = ready && (ready.value !== undefined ? ready.value : ready);
  await sleep(2000);
  async function saveFile(name, file) {
    try {
      const f = file && file.value !== undefined ? file.value : file;
      const r = await eda.sys_FileSystem.saveFileToFileSystem(EXP, f, name);
      const rv = r && (r.value !== undefined ? r.value : r);
      out.steps.push([name, rv, f && f.size]);
    } catch (e) { out.err.push('save ' + name + ':' + ((e && e.message) || e)); }
  }
  try { const png = await eda.sch_ManufactureData.getPngFile('car-edc-hw-v1_sch', { width: 2600 }); await saveFile('car-edc-hw-v1_sch.png', png); } catch (e) { out.err.push('png:' + ((e && e.message) || e)); }
  try { const pdf = await eda.sch_ManufactureData.getExportDocumentFile('car-edc-hw-v1_sch', 'PDF', undefined, 'Current Schematic Page'); await saveFile('car-edc-hw-v1_sch.pdf', pdf); } catch (e) { out.err.push('pdf:' + ((e && e.message) || e)); }
  try { const nl = await eda.sch_ManufactureData.getNetlistFile('car-edc-hw-v1_netlist'); await saveFile('car-edc-hw-v1_netlist.txt', nl); } catch (e) { out.err.push('nl:' + ((e && e.message) || e)); }
  try { const bom = await eda.sch_ManufactureData.getBomFile('car-edc-hw-v1_BOM_sch', 'xlsx'); await saveFile('car-edc-hw-v1_BOM_sch.xlsx', bom); } catch (e) { out.err.push('bom:' + ((e && e.message) || e)); }
  try { const bom2 = await eda.sch_ManufactureData.getBomFile('car-edc-hw-v1_BOM_sch_csv', 'csv'); await saveFile('car-edc-hw-v1_BOM_sch.csv', bom2); } catch (e) { out.err.push('bomcsv:' + ((e && e.message) || e)); }
} catch (e) { out.err.push('main:' + ((e && e.message) || e)); }
return out;
