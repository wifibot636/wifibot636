// Iteratively nudge small passives to clear SMD-pad overlaps.
const out = { rounds: [], moved: {}, err: [] };
const P = /^(R|C|D)\d+$/;
const MIL = 1;
const pcb = (await eda.dmt_Pcb.getAllPcbsInfo())[0];
const tab = await eda.dmt_EditorControl.openDocument(pcb.uuid);
const tabId = tab.tabId || tab;
await eda.dmt_EditorControl.activateDocument(tabId);
await eda.dmt_EditorControl.waitForDocumentReady(tabId, 60000);

function collect(errs, list) {
  for (const e of errs || []) {
    if (Array.isArray(e)) { collect(e, list); continue; }
    if (e && Array.isArray(e.list)) { collect(e.list, list); continue; }
    if (e && e.errorObjType) list.push(e);
  }
  return list;
}
function desigOf(e) {
  // obj1Suffix like "(VBUS_5V): C1_1"
  const s = (e.obj1 && e.obj1.suffix || '') + ' | ' + (e.obj2 && e.obj2.suffix || '') + ' | ' +
    (e.errData && (e.errData.obj1Suffix || '') + ' | ' + (e.errData.obj2Suffix || ''));
  const ms = s.match(/([A-Z]{1,2}\d+)_\d+/g) || [];
  return ms.map(x => x.replace(/_\d+$/, ''));
}
for (let round = 0; round < 6; round++) {
  const d = await eda.pcb_Drc.check(true, false, true) || [];
  const flat = collect(d, []);
  const overlaps = flat.filter(e => e.errorObjType === 'SMD Pad to SMD Pad');
  out.rounds.push({ round, total: flat.length, overlaps: overlaps.length });
  if (!overlaps.length) break;
  const all = await eda.pcb_PrimitiveComponent.getAll() || [];
  const byDes = {};
  all.forEach(c => { byDes[c.getState_Designator()] = c; });
  const touched = new Set();
  for (const e of overlaps) {
    const [d1, d2] = desigOf(e);
    if (!d1 || !d2) continue;
    const c1 = byDes[d1], c2 = byDes[d2];
    if (!c1 || !c2) continue;
    let mover, anchor;
    if (P.test(d2) && !P.test(d1)) { mover = c2; anchor = c1; }
    else if (P.test(d1) && !P.test(d2)) { mover = c1; anchor = c2; }
    else { mover = c2; anchor = c1; }
    const md = mover.getState_Designator();
    if (touched.has(md)) continue;   // one nudge per part per round
    touched.add(md);
    let dx = mover.getState_X() - anchor.getState_X();
    let dy = mover.getState_Y() - anchor.getState_Y();
    const len = Math.hypot(dx, dy) || 1;
    const step = 25; // mil = 0.635mm
    dx = dx / len * step; dy = dy / len * step;
    await eda.pcb_PrimitiveComponent.modify(mover, { x: mover.getState_X() + dx, y: mover.getState_Y() + dy });
    out.moved[md] = (out.moved[md] || 0) + 1;
  }
  await new Promise(r => setTimeout(r, 800));
}
out.save = await eda.pcb_Document.save();
out.movedCount = Object.keys(out.moved).length;
return out;
