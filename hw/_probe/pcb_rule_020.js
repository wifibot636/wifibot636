const MM = 39.3701;
const out = { steps: [], err: [] };
const pcb = (await eda.dmt_Pcb.getAllPcbsInfo())[0];
const tab = await eda.dmt_EditorControl.openDocument(pcb.uuid);
const tabId = tab.tabId || tab;
await eda.dmt_EditorControl.activateDocument(tabId);
await eda.dmt_EditorControl.waitForDocumentReady(tabId, 60000);

// 1) J1 orientation: rot 270 put shield pads outside board; 90 keeps pads inboard.
let all = await eda.pcb_PrimitiveComponent.getAll() || [];
const j1 = all.filter(c => c.getState_Designator() === 'J1')[0];
if (j1) {
  await eda.pcb_PrimitiveComponent.modify(j1, { rotation: 90, x: -27.5 * MM, y: -13.5 * MM });
  out.steps.push('J1 rot=90');
}
await new Promise(r => setTimeout(r, 600));

// 2) rule config: raise all Safe Spacing values to >= 0.20 mm
const cfg = await eda.pcb_Drc.getCurrentRuleConfiguration();
const c = cfg && cfg.config;
if (!c || !c['Spacing'] || !c['Spacing']['Safe Spacing']) { out.err.push('no spacing config'); return out; }
const ss = c['Spacing']['Safe Spacing'];
for (const ruleName in ss) {
  const r = ss[ruleName];
  if (!r || !r.tables) continue;
  for (const t in r.tables) {
    const tbl = r.tables[t];
    if (!tbl || !Array.isArray(tbl.content)) continue;
    for (let i = 0; i < tbl.content.length; i++) {
      const row = tbl.content[i];
      if (!Array.isArray(row)) continue;
      for (let j = 0; j < row.length; j++) {
        if (typeof row[j] === 'number' && row[j] < 0.2) row[j] = 0.2;
      }
    }
  }
  out.steps.push('spacing(' + ruleName + ') floored at 0.2');
}
const ok = await eda.pcb_Drc.overwriteCurrentRuleConfiguration(c);
out.overwrite = ok;
out.save = await eda.pcb_Document.save();
const d = await eda.pcb_Drc.check(true, false, true) || [];
function collect(errs, list) {
  for (const e of errs || []) {
    if (Array.isArray(e)) { collect(e, list); continue; }
    if (e && Array.isArray(e.list)) { collect(e.list, list); continue; }
    if (e && e.errorObjType) list.push(e);
  }
  return list;
}
const f = collect(d, []);
out.byType = {}; f.forEach(e => { out.byType[e.errorObjType] = (out.byType[e.errorObjType] || 0) + 1; });
out.borderObjs = f.filter(e => e.errorObjType === 'Board Outline to SMD Pad')
  .map(e => ((e.obj1 && e.obj1.suffix) || '') + ' | ' + ((e.obj2 && e.obj2.suffix) || '')).slice(0, 40);
return out;
