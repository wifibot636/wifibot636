const SCH = '12ed5522a3996984';
const PCB = 'd35ae42e90f8c146';
const POS = [
  ['C1', -998.0315, 476.3780, 0, 1],
  ['C10', 277.5591, 564.9606, 0, 1],
  ['C11', 844.4882, 476.3780, 0, 1],
  ['C12', 738.1890, 370.0788, 0, 1],
  ['C13', 622.0473, 492.1260, 0, 1],
  ['C14', 986.2205, 423.2284, 0, 1],
  ['C15', -537.4016, 15.7480, 0, 1],
  ['C16', 29.5276, 564.9606, 0, 1],
  ['C17', -803.1496, -196.8504, 0, 1],
  ['C18', 490.1575, -285.4331, 0, 1],
  ['C19', 986.2205, 228.3465, 0, 1],
  ['C2', 986.2205, -143.7008, 0, 1],
  ['C20', 986.2205, -250.0000, 0, 1],
  ['C21', 728.3465, 413.3858, 0, 1],
  ['C22', 383.8583, 476.3780, 0, 1],
  ['C23', 986.2205, -356.2992, 0, 1],
  ['C24', 543.3071, -196.8504, 0, 1],
  ['C25', 986.2205, -444.8819, 0, 1],
  ['C26', 986.2205, -551.1811, 0, 1],
  ['C27', -590.5512, -90.5512, 0, 1],
  ['C28', 543.3071, 564.9606, 0, 1],
  ['C3', 596.4567, -374.0158, 0, 1],
  ['C4', 135.8268, 494.0945, 0, 1],
  ['C5', -23.6220, 51.1811, 0, 1],
  ['C6', 188.9764, 51.1811, 0, 1],
  ['C7', 295.2756, 387.7953, 0, 1],
  ['C8', -448.8189, 192.9134, 0, 1],
  ['C9', 401.5748, 352.3622, 0, 1],
  ['D1', -661.4173, 192.9134, 0, 1],
  ['D2', -551.1811, 275.5906, 0, 1],
  ['D3', 224.4095, -604.3307, 0, 1],
  ['D4', 188.9764, -515.7480, 0, 1],
  ['D5', 488.4252, -162.5591, 0, 1],
  ['D6', 844.4882, 525.5906, 0, 1],
  ['J1', -940.1575, -470.4725, 270, 2],
  ['J2', -472.4410, 543.3071, 0, 2],
  ['J3', 0.0000, -94.4882, 0, 1],
  ['J4', 787.4016, -62.9921, 0, 2],
  ['J5', -973.5433, 41.2598, 90, 2],
  ['JP1', 413.3858, 118.1102, 0, 1],
  ['JP2', 688.9764, 118.1102, 0, 1],
  ['Q1', 688.9764, 255.9055, 0, 1],
  ['Q2', -511.8110, 413.3858, 0, 1],
  ['R1', -661.4173, 122.0472, 0, 1],
  ['R10', -803.1496, -1.9685, 0, 1],
  ['R11', -769.3307, -256.2205, 0, 1],
  ['R12', -750.0000, -125.9843, 0, 1],
  ['R13', -803.1496, 122.0472, 0, 1],
  ['R14', -696.8504, 51.1811, 0, 1],
  ['R15', -466.5354, 122.0472, 0, 1],
  ['R16', 543.3071, -90.5512, 0, 1],
  ['R17', -431.1024, 51.1811, 0, 1],
  ['R18', -324.8032, 15.7480, 0, 1],
  ['R19', -484.2520, -55.1181, 0, 1],
  ['R2', -661.4173, -19.6850, 0, 1],
  ['R20', -218.5039, 15.7480, 0, 1],
  ['R3', -23.6220, 494.0945, 0, 1],
  ['R4', 135.8268, 564.9606, 0, 1],
  ['R5', 82.6772, 68.8976, 0, 1],
  ['R6', 348.4252, 281.4961, 0, 1],
  ['R7', 437.0079, 547.2441, 0, 1],
  ['R8', -765.7481, -641.3386, 0, 1],
  ['R9', 242.1260, 494.0945, 0, 1],
  ['SW1', -992.1260, -228.3465, 90, 1],
  ['SW10', 0.0000, -433.0709, 90, 1],
  ['SW6', 255.9055, -295.2756, 0, 1],
  ['SW7', 452.7559, -570.8662, 0, 1],
  ['SW8', -365.7480, -444.8819, 270, 1],
  ['SW9', 787.4016, -433.0709, 90, 1],
  ['U1', 78.7402, 275.5906, 0, 1],
  ['U2', -787.4016, 492.1260, 0, 1],
  ['U3', 944.8819, 236.2205, 0, 1],
  ['U4', 551.1811, 393.7008, 0, 1],
  ['U5', -275.5906, 314.9606, 0, 1],
  ['U6', -787.4016, 216.5354, 0, 1],
  ['Y1', -236.2205, 137.7953, 0, 1],
];
const NEW = [
  ['FPC1', 'C19273926', 913.3859, 283.4646, 90, 1],
  ['Q3', 'C388536', 708.6614, 511.8110, 0, 1],
  ['R21', 'C176153', 637.7953, 519.6851, 0, 1],
  ['C29', 'C52923', 811.0236, 409.4488, 0, 1],
  ['C30', 'C1525', 866.1418, 409.4488, 0, 1],
  ['C31', 'C1525', 771.6536, 496.0630, 0, 1],
];
const out = { err: [] };
try {
  const tab = await eda.dmt_EditorControl.openDocument(PCB);
  const tabId = (tab && tab.value !== undefined) ? tab.value : tab;
  try { await eda.dmt_EditorControl.activateDocument(tabId); } catch (e) { out.err.push('act:' + e); }
  try { await eda.dmt_EditorControl.waitForDocumentReady(tabId, 60000); } catch (e) { out.err.push('ready:' + e); }
  try { await eda.pcb_Document.importChanges(SCH, true); } catch (e) { out.err.push('imp:' + e); }
  let comps = [];
  for (let i = 0; i < 20; i++) {
    const a = await eda.pcb_PrimitiveComponent.getAll();
    comps = (a && a.value !== undefined) ? a.value : a;
    if (comps && comps.length >= POS.length + NEW.length - 1) break;
    await new Promise(r => setTimeout(r, 500));
  }
  const by = {};
  for (const c of comps) { const d = c.getState_Designator(); by[d] = c.getState_PrimitiveId(); }
  out.count = comps.length;
  let moved = 0, missing = [];
  for (const [ref, x, y, rot, lay] of POS) {
    const id = by[ref];
    if (!id) { missing.push(ref); continue; }
    await eda.pcb_PrimitiveComponent.modify(id, { x: x, y: y, rotation: rot, layer: lay });
    moved++;
  }
  for (const [ref, cp, x, y, rot, layer] of NEW) {
    const id = by[ref];
    if (!id) { missing.push(ref); continue; }
    await eda.pcb_PrimitiveComponent.modify(id, { x: x, y: y, rotation: rot, layer: layer });
    moved++;
  }
  if (by['J3']) {
    try { await eda.pcb_PrimitiveComponent.delete([by['J3']]); out.j3 = 'deleted'; } catch (e) { out.j3 = 'ERR ' + e; }
  } else { out.j3 = 'absent'; }
  out.moved = moved; out.missing = missing;
  out.save = await eda.pcb_Document.save();
  const a2 = await eda.pcb_PrimitiveComponent.getAll();
  const c2 = (a2 && a2.value !== undefined) ? a2.value : a2;
  out.count2 = c2.length;
  const lay = {};
  for (const c of c2) { const l = c.getState_Layer(); lay[l] = (lay[l] || 0) + 1; }
  out.byLayer = lay;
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
  for (const e of flat) { const k = e.errorType || e.errorObjType || '?'; bt[k] = (bt[k] || 0) + 1; }
  out.drcByType = bt;
  out.drcSample = flat.slice(0, 12).map(e => ({ t: e.errorType, r: e.ruleName, o1: e.obj1 && (e.obj1.typeName + ':' + e.obj1.suffix), o2: e.obj2 && (e.obj2.typeName + ':' + e.obj2.suffix), d: e.errData && e.errData.minDistance }));
  const rl = await eda.pcb_Document.getRatlines({});
  const r = (rl && rl.value !== undefined) ? rl.value : rl;
  out.ratlines = r && (r.total !== undefined ? r.total : (r.items ? r.items.length : null));
} catch (e) { out.err.push('fatal:' + String(e)); }
return out;
