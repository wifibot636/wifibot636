const P = '6f44b8a0c5c01aa4795d13c89015254aac0ae050e0c9a1df917e1ee7976796c7';
const EXP = 'E:/6_harness/car-edc/hw/car-edc-hw-v1/exports/';
const out = { err: [], steps: [] };
async function save(name, file) {
  try {
    const r = await eda.sys_FileSystem.saveFileToFileSystem(EXP, file, name);
    out.steps.push('saved ' + name + ' -> ' + JSON.stringify(r && (r.value !== undefined ? r.value : r)).slice(0, 60));
  } catch (e) { out.err.push('save ' + name + ':' + ((e && e.message) || e)); }
}
let pgUuid = null;
try {
  const pages = await eda.dmt_Schematic.getAllSchematicPagesInfo();
  out.steps.push('pages=' + JSON.stringify(pages).slice(0, 600));
  const pv = pages.value !== undefined ? pages.value : pages;
  const arr = Array.isArray(pv) ? pv : (pv && pv.items) || [];
  if (arr.length) pgUuid = arr[0].uuid || arr[0].pageUuid || (arr[0].page && arr[0].page.uuid);
} catch (e) { out.err.push('pages:' + ((e && e.message) || e)); }
try {
  const schs = await eda.dmt_Schematic.getAllSchematicsInfo();
  out.steps.push('schs=' + JSON.stringify(schs).slice(0, 600));
} catch (e) { out.err.push('schs:' + ((e && e.message) || e)); }
out.pgUuid = pgUuid;
if (pgUuid) {
  try {
    const tab = await eda.dmt_EditorControl.openDocument(pgUuid);
    const tabId = tab.value !== undefined ? tab.value : tab;
    out.steps.push('tab=' + JSON.stringify(tabId).slice(0, 100));
    const ready = await eda.dmt_EditorControl.waitForDocumentReady(tabId, 60000);
    out.steps.push('ready=' + JSON.stringify(ready && (ready.value !== undefined ? ready.value : ready)));
    await new Promise(r => setTimeout(r, 1500));
    try {
      const nl = await eda.sch_Netlist.getNetlist('Protel2');
      const txt = (nl.value !== undefined ? nl.value : nl) || '';
      out.netlistLen = typeof txt === 'string' ? txt.length : -1;
      out.netlistHead = typeof txt === 'string' ? txt.slice(0, 1500) : JSON.stringify(txt).slice(0, 800);
    } catch (e) { out.err.push('netlist:' + ((e && e.message) || e)); }
    try {
      const lt = await eda.sch_ManufactureData.getNetlistFile('car-edc-hw-v1_netlist');
      await save('car-edc-hw-v1_netlist.txt', lt.value !== undefined ? lt.value : lt);
    } catch (e) { out.err.push('netfile:' + ((e && e.message) || e)); }
    try {
      const png = await eda.sch_ManufactureData.getPngFile('car-edc-hw-v1_sch', { width: 2400 });
      await save('car-edc-hw-v1_sch.png', png.value !== undefined ? png.value : png);
    } catch (e) { out.err.push('png:' + ((e && e.message) || e)); }
    try {
      const pdf = await eda.sch_ManufactureData.getPdfFile('car-edc-hw-v1_sch_pdf', {});
      await save('car-edc-hw-v1_sch.pdf', pdf.value !== undefined ? pdf.value : pdf);
    } catch (e) { out.err.push('pdf:' + ((e && e.message) || e)); }
  } catch (e) { out.err.push('open:' + ((e && e.message) || e)); }
}
return out;
