const P = '6f44b8a0c5c01aa4795d13c89015254aac0ae050e0c9a1df917e1ee7976796c7';
const base = { projectId: P, schematicName: 'SCH-Main', pageName: 'P1' };
const EXP = 'E:/6_harness/car-edc/hw/car-edc-hw-v1/exports/';
const out = { err: [], steps: [] };
async function save(name, file) {
  try {
    const r = await eda.sys_FileSystem.saveFileToFileSystem(EXP, file, name);
    out.steps.push(name + ' saved=' + JSON.stringify(r && (r.value !== undefined ? r.value : r)).slice(0, 80));
  } catch (e) { out.err.push('save ' + name + ':' + ((e && e.message) || e)); }
}
// 1. open schematic page
try {
  const info = await eda.dmt_Schematic.getSchematicPageInfo(base.schematicName, 'P1');
  const iv = info.value || info;
  const pgUuid = iv && (iv.uuid || (iv.pageInfo && iv.pageInfo.uuid));
  out.steps.push('pageInfo=' + JSON.stringify(info).slice(0, 300));
  const tab = await eda.dmt_EditorControl.openDocument(pgUuid);
  const tabId = tab.value || tab;
  const ready = await eda.dmt_EditorControl.waitForDocumentReady(tabId, 60000);
  out.steps.push('openDocument ready=' + JSON.stringify(ready && (ready.value !== undefined ? ready.value : ready)));
  await new Promise(r => setTimeout(r, 1500));
  // 2. netlist
  try {
    const nl = await eda.sch_Netlist.getNetlist('Protel2');
    const txt = (nl.value !== undefined ? nl.value : nl) || '';
    out.netlistLen = typeof txt === 'string' ? txt.length : -1;
    out.netlistHead = typeof txt === 'string' ? txt.slice(0, 1200) : JSON.stringify(txt).slice(0, 600);
    const lt = await eda.sch_ManufactureData.getNetlistFile('car-edc-hw-v1_netlist');
    await save('car-edc-hw-v1_netlist.txt', lt.value || lt);
  } catch (e) { out.err.push('netlist:' + ((e && e.message) || e)); }
  // 3. png
  try {
    const png = await eda.sch_ManufactureData.getPngFile('car-edc-hw-v1_sch', { width: 2400 });
    await save('car-edc-hw-v1_sch.png', png.value || png);
  } catch (e) { out.err.push('png:' + ((e && e.message) || e)); }
  // 4. pdf
  try {
    const pdf = await eda.sch_ManufactureData.getPdfFile('car-edc-hw-v1_sch_pdf', {});
    await save('car-edc-hw-v1_sch.pdf', pdf.value || pdf);
  } catch (e) { out.err.push('pdf:' + ((e && e.message) || e)); }
} catch (e) { out.err.push('open:' + ((e && e.message) || e)); }
return out;
