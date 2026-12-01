const EXP = 'E:/6_harness/car-edc/hw/car-edc-hw-v1/exports/';
const sleep = ms => new Promise(r => setTimeout(r, ms));
const out = { steps: [], err: [], moved: 0, missing: [], counts: [], outlines: 0 };
// ref: [x_mm, y_mm, rot_deg, layer(1=top,2=bottom)] board origin = left-bottom, 55x35
const POS = {
  J1: [50.0, 12.0, 0, 1],
  J2: [27.0, 1.8, 0, 2],
  J3: [27.5, 32.0, 0, 1],
  J4: [44.0, 2.0, 0, 1],
  J5: [4.0, 2.0, 0, 2],
  JP1: [3.2, 24.0, 0, 2],
  JP2: [3.2, 10.0, 0, 2],
  SW1: [52.0, 17.5, 90, 1],
  SW8: [48.0, 24.0, 90, 1],
  SW11: [7.0, 31.0, 0, 1],
  U1: [7.6, 26.0, 0, 2],
  U2: [8.2, 10.0, 0, 2],
  U3: [3.4, 7.0, 0, 2],
  U4: [3.6, 20.0, 0, 2],
  U5: [9.4, 21.0, 0, 2],
  U6: [3.6, 13.5, 0, 2],
  Q1: [9.4, 16.0, 0, 2],
  Y1: [3.4, 32.0, 0, 2],
  D1: [5.4, 11.4, 0, 2],
  D2: [5.4, 12.8, 0, 2],
  D3: [1.8, 20.0, 90, 1],
  D4: [1.8, 23.0, 90, 1],
  D5: [1.8, 26.0, 90, 1],
  D6: [9.2, 32.0, 0, 2],
  R1: [5.0, 16.7, 0, 2],
  R2: [3.6, 16.9, 0, 2],
  R3: [8.2, 7.2, 0, 2],
  R4: [5.6, 8.6, 0, 2],
  R5: [5.6, 10.0, 0, 2],
  R6: [12.0, 24.8, 0, 2],
  R7: [12.0, 23.4, 0, 2],
  R8: [4.0, 20.0, 0, 1],
  R9: [4.0, 23.0, 0, 1],
  R10: [4.0, 26.0, 0, 1],
  R11: [47.8, 9.6, 0, 1],
  R12: [50.0, 9.6, 0, 1],
  R13: [11.8, 21.0, 0, 2],
  R14: [11.8, 19.6, 0, 2],
  R15: [2.0, 15.9, 0, 2],
  R16: [27.5, 29.6, 0, 1],
  R17: [6.4, 12.9, 0, 2],
  R18: [6.4, 11.5, 0, 2],
  R19: [2.0, 17.1, 0, 2],
  C1: [6.6, 12.6, 0, 2],
  C2: [9.8, 12.6, 0, 2],
  C3: [1.8, 11.3, 0, 2],
  C4: [5.8, 8.4, 0, 2],
  C5: [5.8, 7.0, 0, 2],
  C6: [6.2, 15.3, 0, 2],
  C7: [10.2, 23.2, 0, 2],
  C8: [5.4, 11.3, 0, 2],
  C9: [3.0, 29.2, 0, 2],
  C10: [3.0, 27.8, 0, 2],
  C11: [3.0, 26.4, 0, 2],
  C12: [12.0, 29.2, 0, 2],
  C13: [12.0, 27.8, 0, 2],
  C14: [12.0, 26.4, 0, 2],
  C15: [1.0, 33.6, 0, 2],
  C16: [5.8, 33.6, 0, 2],
  C17: [5.8, 5.6, 0, 2],
  C18: [5.8, 4.2, 0, 2],
  C19: [6.0, 22.0, 0, 2],
  C20: [6.0, 23.4, 0, 2],
  C21: [6.0, 18.8, 0, 2],
  C22: [6.0, 20.4, 0, 2],
  C23: [16.5, 10.4, 0, 1],
  C24: [27.5, 10.4, 0, 1],
  C25: [38.5, 7.9, 0, 1],
  C26: [11.8, 22.4, 0, 2],
  C27: [6.4, 10.1, 0, 2],
  C28: [3.6, 9.3, 0, 2],
  SW2: [5.5, 5.5, 0, 1],
  SW3: [5.5, 12.5, 0, 1],
  SW6: [38.5, 5.5, 0, 1],
  SW7: [49.5, 5.5, 0, 1],
  SW9: [16.5, 8.0, 90, 1],
  SW10: [27.5, 8.0, 90, 1]
};
const CX = 27.5, CY = 17.5, K = 39.3701;
async function saveFile(name, file) {
  try {
    const f = file && file.value !== undefined ? file.value : file;
    const r = await eda.sys_FileSystem.saveFileToFileSystem(EXP, f, name);
    out.steps.push(name + '=' + (r && (r.value !== undefined ? r.value : r)));
  } catch (e) { out.err.push('save ' + name + ':' + ((e && e.message) || e)); }
}
try {
  const bs = await eda.dmt_Board.getAllBoardsInfo();
  const bl = bs.value !== undefined ? bs.value : bs;
  const board = (Array.isArray(bl) ? bl : [])[0];
  const pcb = board && board.pcb;
  if (!pcb) throw new Error('no pcb');
  out.pcbUuid = pcb.uuid;
  const tab = await eda.dmt_EditorControl.openDocument(pcb.uuid);
  const tabId = tab.value !== undefined ? tab.value : tab;
  await eda.dmt_EditorControl.activateDocument(tabId);
  await eda.dmt_EditorControl.waitForDocumentReady(tabId, 60000);
  await sleep(1500);
  const imp = await eda.pcb_Document.importChanges();
  out.steps.push('import=' + JSON.stringify(imp && (imp.value !== undefined ? imp.value : imp)));
  await sleep(2500);
  let map = {};
  for (let k = 0; k < 8; k++) {
    let all = null;
    try { all = await eda.pcb_PrimitiveComponent.getAll(); } catch (e) { out.err.push('getAll:' + ((e && e.message) || e)); }
    const raw = all && (all.value !== undefined ? all.value : all);
    const list = Array.isArray(raw) ? raw : [];
    out.counts.push(list.length);
    if (list.length) { for (const c of list) { try { map[c.getState_Designator()] = c; } catch (e) { } } break; }
    await sleep(1500);
  }
  out.imported = Object.keys(map).length;
  for (const ref of Object.keys(POS)) {
    const c = map[ref];
    if (!c) { out.missing.push(ref); continue; }
    const p = POS[ref];
    const x = Math.round((p[0] - CX) * K), y = Math.round((p[1] - CY) * K);
    try { await eda.pcb_PrimitiveComponent.modify(c.getState_PrimitiveId(), { x, y, rotation: p[2], layer: p[3] }); out.moved++; }
    catch (e) { out.err.push('mv ' + ref + ':' + ((e && e.message) || e)); }
  }
  await sleep(1500);
  // board outline (55x35mm, R3, mil)
  const W2 = Math.round(27.5 * K), H2 = Math.round(17.5 * K), R2 = Math.round(3 * K), N = 8;
  const pts = [];
  const corner = (cx, cy, a0, a1) => { for (let i = 0; i <= N; i++) { const a = a0 + (a1 - a0) * i / N; pts.push([Math.round(cx + R2 * Math.cos(a * Math.PI / 180)), Math.round(cy + R2 * Math.sin(a * Math.PI / 180))]); } };
  corner(W2 - R2, H2 - R2, 0, 90); corner(-W2 + R2, H2 - R2, 90, 180); corner(-W2 + R2, -H2 + R2, 180, 270); corner(W2 - R2, -H2 + R2, 270, 360);
  for (let i = 0; i < pts.length; i++) {
    const a = pts[i], b = pts[(i + 1) % pts.length];
    try { await eda.pcb_PrimitiveLine.create('', 11, a[0], a[1], b[0], b[1], 6, false); out.outlines++; }
    catch (e) { if (out.err.length < 6) out.err.push('outline:' + ((e && e.message) || e)); }
  }
  // mounting holes as circles on multilayer(12) if API available
  for (const h of [[-23.5, -13.5], [23.5, -13.5], [-23.5, 13.5], [23.5, 13.5]]) {
    try { await eda.pcb_PrimitiveCircle.create('', 12, Math.round(h[0] * K), Math.round(h[1] * K), Math.round(1.1 * K), 6, false, false); }
    catch (e) { out.err.push('hole:' + ((e && e.message) || e)); break; }
  }
  await sleep(1200);
  try { const sc = await eda.pcb_Document.save(); out.save = JSON.stringify(sc && (sc.value !== undefined ? sc.value : sc)); } catch (e) { out.err.push('save:' + ((e && e.message) || e)); }
  await sleep(1500);
  try { const g = await eda.pcb_ManufactureData.getGerberFile('car-edc-hw-v1_gerber_v0.3'); await saveFile('car-edc-hw-v1_gerber_v0.3.zip', g); } catch (e) { out.err.push('gerber:' + ((e && e.message) || e)); }
  try { const p = await eda.pcb_ManufactureData.getPickAndPlaceFile('car-edc-hw-v1_pnp_v0.3'); await saveFile('car-edc-hw-v1_pnp_v0.3.xlsx', p); } catch (e) { out.err.push('pnp:' + ((e && e.message) || e)); }
  try { const b = await eda.pcb_ManufactureData.getBomFile('car-edc-hw-v1_BOM_pcb_v0.3', 'xlsx'); await saveFile('car-edc-hw-v1_BOM_pcb_v0.3.xlsx', b); } catch (e) { out.err.push('bom:' + ((e && e.message) || e)); }
  try { const pdf = await eda.pcb_ManufactureData.getPdfFile('car-edc-hw-v1_pcb_v0.3'); await saveFile('car-edc-hw-v1_pcb_v0.3.pdf', pdf); } catch (e) { out.err.push('pdf:' + ((e && e.message) || e)); }
  try { const dxf = await eda.pcb_ManufactureData.getDxfFile('car-edc-hw-v1_outline_eda_v0.3'); await saveFile('car-edc-hw-v1_outline_eda_v0.3.dxf', dxf); } catch (e) { out.err.push('dxf:' + ((e && e.message) || e)); }
} catch (e) { out.err.push('main:' + ((e && e.message) || e)); }
out.err = out.err.slice(0, 20);
return out;
