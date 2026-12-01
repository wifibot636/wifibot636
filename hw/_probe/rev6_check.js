const out = { err: [] };
const PCB = 'd35ae42e90f8c146';
const MM = 39.37008;
try {
  const tab = await eda.dmt_EditorControl.openDocument(PCB);
  const tabId = (tab && tab.value !== undefined) ? tab.value : tab;
  try { await eda.dmt_EditorControl.activateDocument(tabId); } catch (e) { out.err.push('act:' + e); }
  try { await eda.dmt_EditorControl.waitForDocumentReady(tabId, 30000); } catch (e) { out.err.push('ready:' + e); }
  const a = await eda.pcb_PrimitiveComponent.getAll();
  const comps = (a && a.value !== undefined) ? a.value : a;
  const items = [];
  for (const c of comps) {
    const x = c.getState_X() / MM, y = c.getState_Y() / MM;
    let rot = 0; try { rot = c.getState_Rotation(); } catch (e) {}
    items.push({ ref: c.getState_Designator(), x: Math.round(x * 100) / 100, y: Math.round(y * 100) / 100, layer: c.getState_Layer(), rot: rot });
  }
  out.items = items;
  out.count = items.length;
  const inR = (it, x0, x1, y0, y1) => it.x > x0 && it.x < x1 && it.y > y0 && it.y < y1;
  out.screenZone = items.filter(it => inR(it, -18.4, 18.4, -2.6, 17.1) && it.ref !== 'FPC1').map(it => it.ref).sort();
  out.fpcKeepout = items.filter(it => inR(it, 20.0, 26.4, 2.5, 11.9) && it.ref !== 'FPC1').map(it => it.ref).sort();
  out.insertKeepout = items.filter(it => inR(it, 14.5, 20.0, 2.0, 12.0)).map(it => it.ref).sort();
  out.slotBand = items.filter(it => inR(it, 18.4, 20.4, 2.0, 12.0)).map(it => it.ref).sort();
  out.save = await eda.pcb_Document.save();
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
  const bt = {};
  for (const e of flat) { const k = e.errorType || '?'; bt[k] = (bt[k] || 0) + 1; }
  out.drcByType = bt;
  out.drcSample = flat.slice(0, 10).map(e => ({ t: e.errorType, r: e.ruleName, o1: e.obj1 && (e.obj1.typeName + ':' + e.obj1.suffix), o2: e.obj2 && e.obj2.typeName + ':' + (e.obj2.suffix || ''), d: e.errData && e.errData.minDistance }));
} catch (e) { out.err.push('fatal:' + String(e)); }
return out;
