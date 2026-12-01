const LIB = '0819f05c4eef4c71ace90d822a990e87';
const MM = 39.3701;
const out = { steps: [], err: [] };
const pcb = (await eda.dmt_Pcb.getAllPcbsInfo())[0];
const tab = await eda.dmt_EditorControl.openDocument(pcb.uuid);
const tabId = tab.tabId || tab;
await eda.dmt_EditorControl.activateDocument(tabId);
await eda.dmt_EditorControl.waitForDocumentReady(tabId, 60000);

// ---- 1) J3: 8x TH2.54 pads, row at board y=-2.4, x -8.89..+8.89 ----
let all = await eda.pcb_PrimitiveComponent.getAll() || [];
let j3 = all.filter(c => c.getState_Designator() === 'J3')[0];
if (!j3) {
  const dev = (await eda.lib_Device.getByLcscIds(['C9900018349'], LIB))[0];
  j3 = await eda.pcb_PrimitiveComponent.create({ libraryUuid: LIB, uuid: dev.uuid }, 1, 0, -2.4 * MM, 0);
  out.steps.push('J3 created ' + (j3 && j3.getState_PrimitiveId ? j3.getState_PrimitiveId() : ''));
} else {
  await eda.pcb_PrimitiveComponent.modify(j3, { x: 0, y: -2.4 * MM, rotation: 0, layer: 1 });
}
await eda.pcb_PrimitiveComponent.modify(j3, { x: 0, y: -2.4 * MM, rotation: 0, layer: 1, designator: 'J3' });

// ---- 2) 2x NPTH circles d2.7 on board outline layer 11 ----
function circlePoly(cx, cy, r, seg) {
  const pts = [];
  for (let i = 0; i < seg; i++) {
    const a = 2 * Math.PI * i / seg;
    pts.push(cx + r * Math.cos(a), cy + r * Math.sin(a));
    if (i > 0) pts.push('L');
  }
  pts.push(cx + r, cy);
  // interleave as [x,y,'L',x2,y2,'L',...]
  const arr = [];
  for (let i = 0; i < seg; i++) {
    const a = 2 * Math.PI * i / seg;
    arr.push(cx + r * Math.cos(a), cy + r * Math.sin(a), 'L');
  }
  arr.push(cx + r, cy);
  return arr;
}
const holes = [[-25.3 * MM, 16 * MM], [25.3 * MM, 16 * MM]];
for (const [hx, hy] of holes) {
  const poly = await eda.pcb_MathPolygon.createPolygon(circlePoly(hx, hy, 1.35 * MM, 36));
  if (!poly) { out.err.push('poly null at ' + hx); continue; }
  const pl = await eda.pcb_PrimitivePolyline.create('', 11, poly, 6, false);
  out.steps.push('hole ' + hx.toFixed(1) + ',' + hy.toFixed(1) + ' -> ' + (pl ? pl.getState_PrimitiveId() : 'null'));
}
out.outlinePrims = (await eda.pcb_PrimitivePolyline.getAll ? 'n/a' : 'n/a');
out.save = await eda.pcb_Document.save();
all = await eda.pcb_PrimitiveComponent.getAll() || [];
out.comps = all.length;
const j3b = all.filter(c => c.getState_Designator() === 'J3')[0];
out.j3pos = j3b ? [j3b.getState_X(), j3b.getState_Y()] : null;
return out;
