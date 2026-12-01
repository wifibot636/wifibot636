// Grid-packing for small passives (R/C/D) around fixed large parts; aims for zero pad overlaps.
const MM = 39.3701;
const out = { placed: 0, skipped: [], holeRects: 0 };
const pcb = (await eda.dmt_Pcb.getAllPcbsInfo())[0];
const tab = await eda.dmt_EditorControl.openDocument(pcb.uuid);
const tabId = tab.tabId || tab;
await eda.dmt_EditorControl.activateDocument(tabId);
await eda.dmt_EditorControl.waitForDocumentReady(tabId, 60000);

// big part half-extents (mm) [hx, hy]
const BIG = {
  U1: [4.1, 4.6], U2: [3.6, 3.8], U3: [2.0, 2.1], U4: [2.0, 2.2], U5: [2.1, 2.0], U6: [1.6, 1.6],
  Q1: [2.1, 3.0], Q2: [1.9, 1.9], Y1: [3.6, 2.2],
  J1: [6.2, 4.6], J3: [10.8, 1.6], J5: [6.7, 2.9], J6: [4.0, 3.1], JP1: [4.0, 3.1], JP2: [4.0, 3.1],
  SW1: [2.9, 4.3], SW6: [3.0, 3.8], SW7: [3.0, 3.8], SW9: [3.6, 7.2], SW10: [3.6, 7.2], SW8: [5.6, 5.9], SW11: [7.0, 6.2]
};
// passive half-extents by prefix (0402 ~ [1.0,0.7], 0603 ~ [1.3,0.9], LED 0603/0805)
const halfOf = d => {
  if (/(C1|C2|C3|C4|C8|C28|C26|C25|C23|C24|C21|C22|C19|C20|C12|C13|C14|C15|C16|C17|C18|C9|C10|C11|C5|C6|C7)$/.test(d)) return [1.25, 0.95];
  if (/(D1|D2|D3|D4|D5)$/.test(d)) return [1.35, 1.0];
  return [1.1, 0.8];
};
const all0 = await eda.pcb_PrimitiveComponent.getAll() || [];
const inMM = c => [c.getState_X() / MM, c.getState_Y() / MM];
const occupied = [];
const rectIdx = {};
for (const c of all0) {
  const d = c.getState_Designator();
  const [x, y] = inMM(c);
  const [hx, hy] = BIG[d] || halfOf(d);
  const pad = BIG[d] ? 0.45 : 0.35;
  rectIdx[d] = occupied.length;
  occupied.push({ x0: x - hx - pad, x1: x + hx + pad, y0: y - hy - pad, y1: y + hy + pad });
}
// keepouts: encoder dial r7.55, mounting holes r2.2, board margin handled by bounds
const circles = [{ x: -11.75, y: -11.3, r: 7.9 }, { x: -25.3, y: 16, r: 2.4 }, { x: 25.3, y: 16, r: 2.4 }];
const BOARD = { x0: -26.7, x1: 26.7, y0: -16.7, y1: 15.0 }; // keep 0.8mm to edge; top edge keep 2.5 for J3? keep
const free = (rect) => {
  for (const o of occupied) if (!(rect.x1 <= o.x0 || rect.x0 >= o.x1 || rect.y1 <= o.y0 || rect.y0 >= o.y1)) return false;
  for (const ci of circles) {
    const nx = Math.max(rect.x0, Math.min(ci.x, rect.x1));
    const ny = Math.max(rect.y0, Math.min(ci.y, rect.y1));
    if (Math.hypot(nx - ci.x, ny - ci.y) < ci.r) return false;
  }
  return true;
};
const passives = all0.filter(c => /^(R|C|D)\d+$/.test(c.getState_Designator()));
// order: keep LEDs near left bottom, then all by distance from board center for packing stability
passives.sort((a, b) => a.getState_Designator().localeCompare(b.getState_Designator()));
const STEP = 1.3;
for (const c of passives) {
  const d = c.getState_Designator();
  const [cx, cy] = inMM(c);
  const [hx, hy] = halfOf(d);
  // remove its own current occupancy rect (it is included) -> rebuild free test excluding its own old rect
  const selfIdx = rectIdx[d];
  let self = null;
  if (selfIdx !== undefined) { self = occupied[selfIdx]; occupied[selfIdx] = { x0: 1e9, x1: 1e9, y0: 1e9, y1: 1e9 }; }
  let best = null, bestCost = 1e9;
  for (let gx = BOARD.x0; gx <= BOARD.x1; gx += STEP) {
    for (let gy = BOARD.y0; gy <= BOARD.y1; gy += STEP) {
      const rect = { x0: gx - hx - 0.3, x1: gx + hx + 0.3, y0: gy - hy - 0.3, y1: gy + hy + 0.3 };
      if (!free(rect)) continue;
      const cost = Math.hypot(gx - cx, gy - cy);
      if (cost < bestCost) { bestCost = cost; best = [gx, gy]; }
    }
  }
  if (!best) {
    out.skipped.push(d);
    if (self) occupied[rectIdx[d]] = self;
    continue;
  }
  occupied[rectIdx[d]] = { x0: best[0] - hx - 0.3, x1: best[0] + hx + 0.3, y0: best[1] - hy - 0.3, y1: best[1] + hy + 0.3 };
  if (Math.hypot(best[0] - cx, best[1] - cy) > 0.05) {
    await eda.pcb_PrimitiveComponent.modify(c, { x: best[0] * MM, y: best[1] * MM });
  }
  out.placed++;
}
out.save = await eda.pcb_Document.save();
const d2 = await eda.pcb_Drc.check(true, false, true) || [];
function collect(errs, list) {
  for (const e of errs || []) {
    if (Array.isArray(e)) { collect(e, list); continue; }
    if (e && Array.isArray(e.list)) { collect(e.list, list); continue; }
    if (e && e.errorObjType) list.push(e);
  }
  return list;
}
const f = collect(d2, []);
out.byType = {}; f.forEach(e => { out.byType[e.errorObjType] = (out.byType[e.errorObjType] || 0) + 1; });
out.overlaps = f.filter(e => e.errorObjType === 'SMD Pad to SMD Pad').length;
return out;
