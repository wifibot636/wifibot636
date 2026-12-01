const out = { err: [], pads: [] };
const PCB = 'd35ae42e90f8c146';
const MM = 39.37008;
const W = 1.0 * MM, H = 1.5 * MM; // pad 1.0 x 1.5 mm
// pair A: JP1 BOOT0 jumper near MCU; pair B: JP2 GAIN jumper near U4
const PAIRS = [
  { name: 'JP1', ax: 10.2, ay: 10.0, bx: 11.6, by: 10.0 },
  { name: 'JP2', ax: 8.8, ay: 5.6, bx: 10.2, by: 5.6 },
];
try {
  const tab = await eda.dmt_EditorControl.openDocument(PCB);
  const tabId = (tab && tab.value !== undefined) ? tab.value : tab;
  try { await eda.dmt_EditorControl.activateDocument(tabId); } catch (e) { out.err.push('act:' + e); }
  try { await eda.dmt_EditorControl.waitForDocumentReady(tabId, 30000); } catch (e) { out.err.push('ready:' + e); }
  const exist = await eda.pcb_PrimitivePad.getAll();
  const pads0 = (exist && exist.value !== undefined) ? exist.value : exist;
  out.before = pads0 ? pads0.length : 0;
  for (const p of PAIRS) {
    const a = await eda.pcb_PrimitivePad.create(1, p.name + '-1', p.ax * MM, p.ay * MM, 0, ['ELLIPSE', W, H], '', null, 0, 0, 0, false, 0);
    const b = await eda.pcb_PrimitivePad.create(1, p.name + '-2', p.bx * MM, p.by * MM, 0, ['ELLIPSE', W, H], '', null, 0, 0, 0, false, 0);
    out.pads.push({ pair: p.name, a: !!a, b: !!b });
  }
  out.save = await eda.pcb_Document.save();
  const after = await eda.pcb_PrimitivePad.getAll();
  const pads1 = (after && after.value !== undefined) ? after.value : after;
  out.after = pads1 ? pads1.length : 0;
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
  out.drcSample = flat.slice(0, 10).map(e => ({ t: e.errorType, r: e.ruleName, o1: e.obj1 && (e.obj1.typeName + ':' + e.obj1.suffix), o2: e.obj2 && e.obj2.typeName + ':' + (e.obj2.suffix || ''), d: e.errData && e.errData.minDistance }));
} catch (e) { out.err.push('fatal:' + String(e)); }
return out;
