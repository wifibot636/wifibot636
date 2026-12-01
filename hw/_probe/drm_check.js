const out = { steps: [], errs: [] };
const push = (k, v) => out.steps.push([k, v]);
const EXP = 'E:/6_harness/car-edc/hw/car-edc-hw-v1/exports/';
try {
  const pcb = (await eda.dmt_Pcb.getAllPcbsInfo())[0];
  const tab = await eda.dmt_EditorControl.openDocument(pcb.uuid);
  const tabId = tab.tabId || tab;
  await eda.dmt_EditorControl.activateDocument(tabId);
  await eda.dmt_EditorControl.waitForDocumentReady(tabId, 60000);

  // layers / stackup
  try {
    const st = await eda.pcb_Layer.getStackup();
    out.stackup = st ? JSON.stringify(st).slice(0, 800) : null;
  } catch (e) { out.errs.push('stackup:' + e); }

  // rule configuration + net rules
  try {
    const rc = await eda.pcb_Drc.getCurrentRuleConfiguration();
    out.ruleConfigName = rc ? rc.name : null;
    out.ruleConfigKeys = rc && rc.config ? Object.keys(rc.config).slice(0, 40) : null;
    out.ruleConfigSample = rc && rc.config ? JSON.stringify(rc.config).slice(0, 1200) : null;
  } catch (e) { out.errs.push('ruleConfig:' + e); }
  try {
    const nr = await eda.pcb_Drc.getNetRules();
    out.netRulesCount = Array.isArray(nr) ? nr.length : -1;
    out.netRules = Array.isArray(nr) ? nr.map(r => ({ type: r.type, name: r.name, keys: Object.keys(r).slice(0, 20) })) : nr;
    out.netRulesSample = Array.isArray(nr) && nr.length ? JSON.stringify(nr[0]).slice(0, 1200) : null;
  } catch (e) { out.errs.push('netRules:' + e); }

  // DRC grouped summary
  try {
    const drc = await eda.pcb_Drc.check(true, false, true);
    const summary = [];
    function walk(node, depth) {
      if (!node || typeof node !== 'object') return;
      if (Array.isArray(node)) { node.forEach(n => walk(n, depth)); return; }
      const name = node.name || node.errorType || node.ruleName || '';
      const kids = node.list;
      if (Array.isArray(kids)) {
        summary.push({ d: depth, name: name, count: kids.length });
        if (depth < 2) kids.forEach(k => walk(k, depth + 1));
      }
    }
    walk(drc, 0);
    out.drcGroups = summary;
    out.drcTopCounts = summary.filter(s => s.d === 1);
  } catch (e) { out.errs.push('drc:' + e); }

  // ratlines
  try {
    const rl = await eda.pcb_Document.getRatlines({});
    out.ratlines = rl ? { total: rl.total, items: (rl.items || []).length } : null;
    if (rl && rl.items && rl.items.length) out.ratlineSample = JSON.stringify(rl.items[0]).slice(0, 400);
  } catch (e) { out.errs.push('ratlines:' + e); }

  // placement summary
  try {
    const all = await eda.pcb_PrimitiveComponent.getAll() || [];
    const byLayer = {};
    let outside = [];
    const HW = 1082.68, HH = 688.98;
    all.forEach(c => {
      const L = c.getState_Layer(); byLayer[L] = (byLayer[L] || 0) + 1;
      const x = c.getState_X(), y = c.getState_Y();
      if (Math.abs(x) > HW + 1 || Math.abs(y) > HH + 1) outside.push(c.getState_Designator());
    });
    out.placement = { count: all.length, byLayer: byLayer, outsideBoard: outside };
  } catch (e) { out.errs.push('placement:' + e); }

  // exports
  async function save(file, name) {
    if (!file) return 'null';
    try { const ok = await eda.sys_FileSystem.saveFileToFileSystem(EXP, file, name); return String(ok); }
    catch (e) { return 'err:' + e; }
  }
  try { const f = await eda.pcb_ManufactureData.getPdfFile('PCB1_documentation', EPCB_PdfOutputMethod.MULTI_PAGE_PDF, { displayAttributesAsMenu: false, showOutlineOnly: false }); out.pdf = await save(f, 'car-edc-hw-v1_pcb_doc.pdf'); }
  catch (e) { out.errs.push('pdf:' + e); }
  try { const f = await eda.pcb_ManufactureData.getPickAndPlaceFile('PCB1_pnp', 'xlsx', 'mm'); out.pnp = await save(f, 'car-edc-hw-v1_pnp.xlsx'); }
  catch (e) { out.errs.push('pnp:' + e); }
  try { const f = await eda.pcb_ManufactureData.getGerberFile('PCB1_gerber'); out.gerber = await save(f, 'car-edc-hw-v1_gerber.zip'); }
  catch (e) { out.errs.push('gerber:' + e); }
  try { const f = await eda.pcb_ManufactureData.getBomFile('PCB1_bom', 'xlsx'); out.bom = await save(f, 'car-edc-hw-v1_BOM_pcb.xlsx'); }
  catch (e) { out.errs.push('bom:' + e); }
  try { out.save = await eda.pcb_Document.save(); } catch (e) { out.errs.push('save:' + e); }
  out.done = true;
} catch (e) { out.fatal = String(e); }
return out;
