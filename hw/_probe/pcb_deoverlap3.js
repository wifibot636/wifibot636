// Aggressive but bounded de-overlap: move smaller parts, cap 2.2mm total per ref.
const out = { rounds: [], moved: {}, fixed: [] };
const MM = 39.3701;
const FIXED = ['J1', 'J2', 'J3', 'J4', 'J5', 'J6', 'SW1', 'SW6', 'SW7', 'SW8', 'SW9', 'SW10', 'SW11', 'U1', 'U4'];
const cls = d => /^(R|C|D)\d+$/.test(d) ? 1 : /^(Q|Y|U|JP)\d+$/.test(d) ? 2 : 3;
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
function desigs(e) {
  const s = [(e.obj1 && e.obj1.suffix) || '', (e.obj2 && e.obj2.suffix) || ''].join(' | ');
  const m = s.match(/([A-Z]{1,2}\d+)_\d+/g) || [];
  const r = m.map(x => x.replace(/_\d+$/, ''));
  return [r[0], r[1] || r[0]];
}
const used = {};
const CAP = 87; // 2.2mm
for (let round = 0; round < 25; round++) {
  const d = await eda.pcb_Drc.check(true, false, true) || [];
  const flat = collect(d, []);
  const ov = flat.filter(e => e.errorObjType === 'SMD Pad to SMD Pad');
  out.rounds.push({ r: round, total: flat.length, ov: ov.length });
  if (!ov.length) break;
  const all = await eda.pcb_PrimitiveComponent.getAll() || [];
  const bd = {}; all.forEach(c => { bd[c.getState_Designator()] = c; });
  const touched = new Set();
  for (const e of ov) {
    const [a, b] = desigs(e);
    if (!a || !b) continue;
    const ca = bd[a], cb = bd[b];
    if (!ca || !cb) continue;
    const fixedA = FIXED.indexOf(a) >= 0, fixedB = FIXED.indexOf(b) >= 0;
    if (fixedA && fixedB) { out.fixed.push(a + '/' + b); continue; }
    let mover, anchor;
    if (fixedA) { mover = cb; anchor = ca; }
    else if (fixedB) { mover = ca; anchor = cb; }
    else if (cls(a) < cls(b)) { mover = ca; anchor = cb; }
    else if (cls(b) < cls(a)) { mover = cb; anchor = ca; }
    else { mover = cb; anchor = ca; }
    const md = mover.getState_Designator();
    if (touched.has(md)) continue;
    const u = used[md] || 0;
    if (u >= CAP) continue;
    touched.add(md);
    let dx = mover.getState_X() - anchor.getState_X();
    let dy = mover.getState_Y() - anchor.getState_Y();
    let len = Math.hypot(dx, dy);
    if (len < 1) { dx = 1; dy = 0.3; len = Math.hypot(dx, dy); }
    const step = Math.min(30, CAP - u);
    await eda.pcb_PrimitiveComponent.modify(mover, { x: mover.getState_X() + dx / len * step, y: mover.getState_Y() + dy / len * step });
    used[md] = u + step;
  }
  await new Promise(r => setTimeout(r, 500));
}
for (const k in used) out.moved[k] = Math.round(used[k] / MM * 100) / 100;
out.save = await eda.pcb_Document.save();
return out;
