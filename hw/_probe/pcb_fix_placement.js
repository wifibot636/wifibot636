const MM = 39.3701;
const out = { steps: [] };
const pcb = (await eda.dmt_Pcb.getAllPcbsInfo())[0];
const tab = await eda.dmt_EditorControl.openDocument(pcb.uuid);
const tabId = tab.tabId || tab;
await eda.dmt_EditorControl.activateDocument(tabId);
await eda.dmt_EditorControl.waitForDocumentReady(tabId, 60000);
const MOVES = { J3: [0, -2.4], U2: [-18, 13.8], U6: [-25, 7] };
let all = await eda.pcb_PrimitiveComponent.getAll() || [];
const byDes = {};
all.forEach(c => { byDes[c.getState_Designator()] = c; });
for (const d in MOVES) {
  const c = byDes[d];
  if (!c) { out.steps.push('missing ' + d); continue; }
  await eda.pcb_PrimitiveComponent.modify(c, { x: MOVES[d][0] * MM, y: MOVES[d][1] * MM, rotation: d === 'J3' ? 0 : undefined });
  out.steps.push(d);
}
await new Promise(r => setTimeout(r, 600));

// constrained passive nudging (R/C/D only, cap 2mm), up to 10 rounds
const P = /^(R|C|D)\d+$/;
function collect(errs, list) {
  for (const e of errs || []) {
    if (Array.isArray(e)) { collect(e, list); continue; }
    if (e && Array.isArray(e.list)) { collect(e.list, list); continue; }
    if (e && e.errorObjType) list.push(e);
  }
  return list;
}
function desigOf(e) {
  const s = (e.obj1 && e.obj1.suffix || '') + ' | ' + (e.obj2 && e.obj2.suffix || '') + ' | ' +
    (e.errData ? (e.errData.obj1Suffix || '') + ' | ' + (e.errData.obj2Suffix || '') : '');
  const ms = s.match(/([A-Z]{1,2}\d+)_\d+/g) || [];
  return ms.map(x => x.replace(/_\d+$/, ''));
}
const offsets = {};
const CAP = 78;
out.rounds = [];
for (let round = 0; round < 10; round++) {
  const d = await eda.pcb_Drc.check(true, false, true) || [];
  const flat = collect(d, []);
  const overlaps = flat.filter(e => e.errorObjType === 'SMD Pad to SMD Pad');
  out.rounds.push({ round, total: flat.length, overlaps: overlaps.length });
  if (!overlaps.length) break;
  all = await eda.pcb_PrimitiveComponent.getAll() || [];
  const bd = {};
  all.forEach(c => { bd[c.getState_Designator()] = c; });
  const touched = new Set();
  for (const e of overlaps) {
    const [d1, d2] = desigOf(e);
    if (!d1 || !d2) continue;
    const c1 = bd[d1], c2 = bd[d2];
    if (!c1 || !c2) continue;
    let mover = null, anchor = null;
    if (P.test(d2) && !P.test(d1)) { mover = c2; anchor = c1; }
    else if (P.test(d1) && !P.test(d2)) { mover = c1; anchor = c2; }
    else if (P.test(d1) && P.test(d2)) { mover = c2; anchor = c1; }
    if (!mover) continue;
    const md = mover.getState_Designator();
    if (touched.has(md)) continue;
    const used = offsets[md] || 0;
    if (used >= CAP) continue;
    touched.add(md);
    let dx = mover.getState_X() - anchor.getState_X();
    let dy = mover.getState_Y() - anchor.getState_Y();
    const len = Math.hypot(dx, dy) || 1;
    const step = Math.min(25, CAP - used);
    await eda.pcb_PrimitiveComponent.modify(mover, { x: mover.getState_X() + dx / len * step, y: mover.getState_Y() + dy / len * step });
    offsets[md] = used + step;
  }
  await new Promise(r => setTimeout(r, 600));
}
out.moved = {};
for (const k in offsets) out.moved[k] = Math.round(offsets[k] / MM * 100) / 100;
out.save = await eda.pcb_Document.save();
return out;
