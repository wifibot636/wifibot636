# -*- coding: utf-8 -*-
"""Generate pcb_v03.js: import schematic changes into PCB, place parts per layout CSV,
try board outline, save, and export Gerber/PnP/BOM/PDF/DXF from the (headless) PCB document."""
import csv, os

CSV = r'E:\6_harness\car-edc\hw\car-edc-hw-v1\exports\car-edc-hw-v1_layout-v0.3.csv'
rows = []
with open(CSV, encoding='utf-8-sig') as f:
    for r in csv.DictReader(f):
        ref = r['Ref']
        if ref in ('BAT903040', 'BOOT0'):
            continue
        x, y = float(r['X(mm)']), float(r['Y(mm)'])
        layer = 1 if r['Layer'] == 'TOP' else 2
        rot = int(float(r['Rotation(deg)'] or 0))
        rows.append((ref, x, y, layer, rot))

pos = ',\n  '.join(f"{ref}: [{x}, {y}, {rot}, {layer}]" for (ref, x, y, layer, rot) in rows)

js = r"""const EXP = 'E:/6_harness/car-edc/hw/car-edc-hw-v1/exports/';
const sleep = ms => new Promise(r => setTimeout(r, ms));
const out = { steps: [], err: [], moved: 0, missing: [], counts: [], outlines: 0 };
// ref: [x_mm, y_mm, rot_deg, layer(1=top,2=bottom)] board origin = left-bottom, 55x35
const POS = {
  __POS__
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
"""
js = js.replace('__POS__', pos)
open(r'E:\6_harness\car-edc\hw\_probe\pcb_v03.js', 'w', encoding='utf-8', newline='\n').write(js)
print('pcb_v03.js written', len(js), 'refs', len(rows))
