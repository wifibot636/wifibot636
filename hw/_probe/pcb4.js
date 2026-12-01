const PCB = '0e47198e43ae9b4b';
const EXP = 'E:/6_harness/car-edc/hw/car-edc-hw-v1/exports/';
const out = { steps: [], err: [], moved: 0, missing: [], counts: [] };
const POS = {
  J3: [0, -180, 90, 1], J1: [940, 0, 90, 1], SW1: [960, -420, 90, 1],
  SW2: [-866, -520, 0, 1], SW3: [-433, -520, 0, 1], SW4: [0, -520, 0, 1], SW5: [433, -520, 0, 1], SW6: [866, -520, 0, 1],
  SW7: [700, -640, 0, 1],
  D3: [-1010, 320, 0, 1], D4: [-1010, 160, 0, 1], D5: [-1010, 0, 0, 1],
  U1: [-900, 200, 0, 2], U2: [900, 380, 0, 2], U3: [900, 120, 0, 2], U4: [900, -200, 0, 2],
  Y1: [-900, -60, 0, 2], J5: [-900, -450, 0, 2], JP1: [-450, -640, 0, 2], J2: [450, -640, 90, 2], J4: [800, -600, 0, 2],
  JP2: [900, -450, 0, 2], SW8: [-600, 500, 0, 2]
};
['C1', 'C2', 'C3', 'C4', 'C5', 'C6', 'C7', 'C8', 'C9', 'C10', 'C11', 'C12', 'C13'].forEach((ref, i) => { POS[ref] = [-975 + i * 150, -240, 0, 1]; });
['C14', 'C15', 'C16', 'C17', 'C18', 'C19', 'C20', 'C21', 'C22', 'C23', 'C24', 'C25', 'D1', 'D2'].forEach((ref, i) => { POS[ref] = [-975 + i * 150, -330, 0, 1]; });
['R1', 'R2', 'R3', 'R4', 'R5', 'R6', 'R7', 'R8', 'R9', 'R10', 'R11', 'R12'].forEach((ref, i) => { POS[ref] = [-900 + i * 150, -420, 0, 1]; });
const sleep = ms => new Promise(r => setTimeout(r, ms));
try {
  const tab = await eda.dmt_EditorControl.openDocument(PCB);
  const tabId = tab.value !== undefined ? tab.value : tab;
  await eda.dmt_EditorControl.activateDocument(tabId);
  await eda.dmt_EditorControl.waitForDocumentReady(tabId, 60000);
  await sleep(1500);
  const imp = await eda.pcb_Document.importChanges();
  out.steps.push('import=' + JSON.stringify(imp && (imp.value !== undefined ? imp.value : imp)));
  await sleep(3000);
  let sc = await eda.pcb_Document.save(); out.steps.push('save1=' + JSON.stringify(sc && (sc.value !== undefined ? sc.value : sc)));
  await sleep(1500);
  let map = {};
  for (let k = 0; k < 5; k++) {
    const all = await eda.pcb_PrimitiveComponent.getAll();
    const raw = all && (all.value !== undefined ? all.value : all);
    const list = Array.isArray(raw) ? raw : [];
    out.counts.push(list.length);
    if (list.length) { for (const c of list) { try { map[c.getState_Designator()] = c; } catch (e) { } } break; }
    await sleep(1500);
  }
  for (const ref of Object.keys(POS)) {
    const c = map[ref];
    if (!c) { out.missing.push(ref); continue; }
    const p = POS[ref];
    try { await eda.pcb_PrimitiveComponent.modify(c.getState_PrimitiveId(), { x: p[0], y: p[1], rotation: p[2], layer: p[3] }); out.moved++; }
    catch (e) { out.err.push('mv ' + ref + ':' + ((e && e.message) || e)); }
  }
  // board outline rounded rect, layer 11
  const W = 1083, H = 689, R = 118, N = 6;
  const pts = [];
  const corner = (cx, cy, a0, a1) => { for (let i = 0; i <= N; i++) { const a = a0 + (a1 - a0) * i / N; pts.push([Math.round(cx + R * Math.cos(a * Math.PI / 180)), Math.round(cy + R * Math.sin(a * Math.PI / 180))]); } };
  corner(W - R, -H + R, -90, 0); corner(W - R, H - R, 0, 90); corner(-W + R, H - R, 90, 180); corner(-W + R, -H + R, 180, 270);
  let lineFail = 0;
  for (let i = 0; i < pts.length; i++) {
    const a = pts[i], b = pts[(i + 1) % pts.length];
    try { await eda.pcb_PrimitiveLine.create('', 11, a[0], a[1], b[0], b[1], 6, false); } catch (e) { lineFail++; if (lineFail === 1) out.err.push('outline:' + ((e && e.message) || e)); }
  }
  out.steps.push('outlineSegs=' + pts.length + ' fail=' + lineFail);
  const bw = 787, bh = 591;
  const rectP = [[-bw, -bh], [bw, -bh], [bw, bh], [-bw, bh]];
  for (let i = 0; i < 4; i++) { const a = rectP[i], b = rectP[(i + 1) % 4]; try { await eda.pcb_PrimitiveLine.create('', 10, a[0], a[1], b[0], b[1], 4, false); } catch (e) { out.err.push('bat:' + ((e && e.message) || e)); } }
  await sleep(1200);
  sc = await eda.pcb_Document.save(); out.steps.push('save2=' + JSON.stringify(sc && (sc.value !== undefined ? sc.value : sc)));
  await sleep(2000);
  // line count sanity
  try { const ls = await eda.pcb_PrimitiveLine.getAll(); const lv = ls && (ls.value !== undefined ? ls.value : ls); out.lineCount = Array.isArray(lv) ? lv.length : -1; } catch (e) { out.err.push('lineCount:' + ((e && e.message) || e)); }
  // exports
  async function saveFile(name, file) {
    try { const r = await eda.sys_FileSystem.saveFileToFileSystem(EXP, file, name); out.steps.push(name + '=' + (r && (r.value !== undefined ? r.value : r))); }
    catch (e) { out.err.push('savefile ' + name + ':' + ((e && e.message) || e)); }
  }
  try { const pdf = await eda.pcb_ManufactureData.getPdfFile('car-edc-hw-v1_pcb'); await saveFile('car-edc-hw-v1_pcb.pdf', pdf.value !== undefined ? pdf.value : pdf); } catch (e) { out.err.push('pdf:' + ((e && e.message) || e)); }
  try { const dxf = await eda.pcb_ManufactureData.getDxfFile('car-edc-hw-v1_outline', [{ layerId: 11, mirror: false }], ['BoardOutline']); await saveFile('car-edc-hw-v1_outline.dxf', dxf.value !== undefined ? dxf.value : dxf); } catch (e) { out.err.push('dxf:' + ((e && e.message) || e)); }
  try { const bom = await eda.pcb_ManufactureData.getBomFile('car-edc-hw-v1_BOM', 'xlsx'); await saveFile('car-edc-hw-v1_BOM.xlsx', bom.value !== undefined ? bom.value : bom); } catch (e) { out.err.push('bom:' + ((e && e.message) || e)); }
} catch (e) { out.err.push('main:' + ((e && e.message) || e)); }
return out;
