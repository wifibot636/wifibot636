const out = { err: [], moved: [], deleted: [] };
const PCB = 'd35ae42e90f8c146';
const MM = 39.37008;
const MOVES = {
  U3:   [16.5, 15.5],
  C14:  [12.5, 16.2],
  C19:  [14.0, 16.2],
  C29:  [21.6, 13.2],
  C30:  [23.0, 13.2],
  C12:  [10.6, 16.2],
  C21:  [9.1, 16.2],
  Q1:   [-24.5, 0.5],
};
try {
  const tab = await eda.dmt_EditorControl.openDocument(PCB);
  const tabId = (tab && tab.value !== undefined) ? tab.value : tab;
  try { await eda.dmt_EditorControl.activateDocument(tabId); } catch (e) { out.err.push('act:' + e); }
  try { await eda.dmt_EditorControl.waitForDocumentReady(tabId, 30000); } catch (e) { out.err.push('ready:' + e); }
  const a = await eda.pcb_PrimitiveComponent.getAll();
  const comps = (a && a.value !== undefined) ? a.value : a;
  const by = {};
  for (const c of comps) by[c.getState_Designator()] = c;
  for (const ref of Object.keys(MOVES)) {
    const c = by[ref];
    if (!c) { out.err.push('missing ' + ref); continue; }
    const [x, y] = MOVES[ref];
    await eda.pcb_PrimitiveComponent.modify(c.getState_PrimitiveId(), { x: x * MM, y: y * MM });
    out.moved.push(ref);
  }
  const delIds = [];
  for (const ref of ['JP1', 'JP2']) {
    const c = by[ref];
    if (c) { delIds.push(c.getState_PrimitiveId()); out.deleted.push(ref); }
  }
  if (delIds.length) await eda.pcb_PrimitiveComponent.delete(delIds);
  out.save = await eda.pcb_Document.save();
  const a2 = await eda.pcb_PrimitiveComponent.getAll();
  const c2 = (a2 && a2.value !== undefined) ? a2.value : a2;
  out.count = c2.length;
  const items = c2.map(c => { const x = c.getState_X() / MM, y = c.getState_Y() / MM; return { ref: c.getState_Designator(), x: Math.round(x * 100) / 100, y: Math.round(y * 100) / 100, layer: c.getState_Layer() }; });
  out.items = items;
  const inR = (it, x0, x1, y0, y1) => it.x > x0 && it.x < x1 && it.y > y0 && it.y < y1;
  out.screenZone = items.filter(it => inR(it, -18.4, 18.4, -2.6, 17.1) && it.ref !== 'FPC1').map(it => it.ref).sort();
  out.fpcKeepout = items.filter(it => inR(it, 20.0, 26.4, 2.5, 11.9) && it.ref !== 'FPC1').map(it => it.ref).sort();
  out.insertKeepout = items.filter(it => inR(it, 14.5, 20.0, 2.0, 12.0)).map(it => it.ref).sort();
  out.slotBand = items.filter(it => inR(it, 18.4, 20.4, 2.0, 12.0)).map(it => it.ref).sort();
  const drc = await eda.pcb_Drc.check(true, false, true);
  const groups = (drc && drc.value !== undefined) ? drc.value : drc;
  const flat = [];
  const walk = (n) => {
    if (!n) return;
    if (Array.isArray(n)) { n.forEach(walk); return; }
    if (n.errorType) { flat.push(n); return; }
    if (n.sub) walk(n.sub);
    if (n.errors) walk(n.errors);
    if (n.children) walk(n.children);
  };
  walk(groups);
  out.drcTotal = flat.length;
  out.drcSample = flat.slice(0, 12).map(e => ({ t: e.errorType, r: e.ruleName, o1: e.obj1 && (e.obj1.typeName + ':' + e.obj1.suffix), o2: e.obj2 && e.obj2.typeName + ':' + (e.obj2.suffix || ''), d: e.errData && e.errData.minDistance }));
  const rl = await eda.pcb_Document.getRatlines({});
  const r = (rl && rl.value !== undefined) ? rl.value : rl;
  out.ratlines = r && (r.total !== undefined ? r.total : null);
} catch (e) { out.err.push('fatal:' + String(e)); }
return out;
