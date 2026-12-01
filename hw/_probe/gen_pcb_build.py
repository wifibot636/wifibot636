import io, os, json, math
import openpyxl

ROOT = r'E:\6_harness\car-edc\hw\car-edc-hw-v1'
EXP = os.path.join(ROOT, 'exports')
PROBE = r'E:\6_harness\car-edc\hw\_probe'
LIB = '0819f05c4eef4c71ace90d822a990e87'
MIL = 39.3701  # per mm

# --- BOM: ref -> LCSC part number
wb = openpyxl.load_workbook(os.path.join(EXP, 'car-edc-hw-v1_BOM_v0.3.xlsx'), data_only=True)
ws = wb.active
ref_cp = {}
for row in list(ws.iter_rows(values_only=True))[1:]:
    des, cp = row[3], row[8]
    if not des or not cp:
        continue
    for r in str(des).split(','):
        ref_cp[r.strip()] = str(cp).strip()

# DNP not in BOM
manual = {'SW11': 'C22448938', 'J6': 'C9900000097'}
ref_cp.update(manual)

# --- layout CSV
import csv
rows = list(csv.DictReader(io.open(os.path.join(EXP, 'car-edc-hw-v1_layout-v0.3g.csv'), encoding='utf-8-sig')))
comps = []
missing_cp = []
for r in rows:
    ref = (r.get('Ref') or '').strip()
    if not ref or ref == '--' or not (ref[0].isalpha()):
        continue
    if not any(ch.isdigit() for ch in ref):
        continue
    cp = ref_cp.get(ref)
    if not cp:
        missing_cp.append(ref)
        continue
    x = float(r['Board_X']) * MIL
    y = float(r['Board_Y']) * MIL
    rot = float(r.get('Rot') or 0)
    side = (r.get('Side') or 'F').strip()
    comps.append({'ref': ref, 'cp': cp, 'x': round(x, 3), 'y': round(y, 3), 'rot': rot, 'side': side})

# --- board outline 55x35 R2 in mil, centered at (0,0)
W, H, R = 55.0, 35.0, 2.0
hw, hh, rr = W / 2 * MIL, H / 2 * MIL, R * MIL
pts = []
SEG = 8

def arc(cx, cy, a0, a1):
    for i in range(SEG + 1):
        a = math.radians(a0 + (a1 - a0) * i / SEG)
        pts.append((round(cx + rr * math.cos(a), 3), round(cy + rr * math.sin(a), 3)))

# start bottom-left corner end, go CCW: bottom edge -> bottom-right arc -> right edge -> TR arc -> top -> TL arc -> left -> BL arc
pts.append((round(-hw + rr, 3), round(-hh, 3)))
pts.append((round(hw - rr, 3), round(-hh, 3)))
arc(hw - rr, -hh + rr, -90, 0)
pts.append((round(hw, 3), round(hh - rr, 3)))
arc(hw - rr, hh - rr, 0, 90)
pts.append((round(-hw + rr, 3), round(hh, 3)))
arc(-hw + rr, hh - rr, 90, 180)
pts.append((round(-hw, 3), round(-hh + rr, 3)))
arc(-hw + rr, -hh + rr, 180, 270)

flat = []
for p in pts:
    flat += [p[0], p[1]]
# close
flat += [flat[0], flat[1]]

js = """const LIB = '%s';
const BOM_COMPONENTS = %s;
const BOARD_PTS = %s;
const DNP_KEEP_OUT = ['J3','SW2','SW3','SW12','SW13'];
const out = { steps: [], errs: [] };
const log = (k, v) => out.steps.push([k, v]);
try {
  const pi = await eda.dmt_Project.getCurrentProjectInfo();
  out.project = pi.uuid;
  const schematics = await eda.dmt_Schematic.getAllSchematicsInfo() || [];
  out.schUuid = schematics.length ? schematics[0].uuid : undefined;
  const pcb = (await eda.dmt_Pcb.getAllPcbsInfo())[0];
  out.pcb = { uuid: pcb.uuid, name: pcb.name };
  const tab = await eda.dmt_EditorControl.openDocument(pcb.uuid);
  const tabId = tab.tabId || tab;
  await eda.dmt_EditorControl.activateDocument(tabId);
  await eda.dmt_EditorControl.waitForDocumentReady(tabId, 60000);

  // 1) ensure components imported
  let comps = await eda.pcb_PrimitiveComponent.getAll() || [];
  if (comps.length === 0) {
    await eda.pcb_Document.importChanges(out.schUuid, true);
    for (let i = 0; i < 15; i++) { await new Promise(r => setTimeout(r, 1500)); comps = await eda.pcb_PrimitiveComponent.getAll() || []; if (comps.length) break; }
  }
  log('importedComponents', comps.length);

  // 2) delete schematic-only parts not placed on V3 board
  const del = comps.filter(c => DNP_KEEP_OUT.indexOf(c.getState_Designator()) >= 0).map(c => c.getState_PrimitiveId());
  if (del.length) { try { await eda.pcb_PrimitiveComponent.delete(del); log('deletedKeepOut', del.length); } catch (e) { out.errs.push('del:' + e); } }

  // 3) board outline
  const poly = eda.pcb_MathPolygon.createPolygon(BOARD_PTS);
  let outline = null;
  try { outline = await eda.pcb_PrimitivePolyline.create('', 11, poly, 6, false); log('outline', outline ? outline.getState_PrimitiveId() : null); }
  catch (e) { out.errs.push('outline:' + e); }

  // 4) create missing components and place all per CSV
  const cache = {};
  async function devOf(cp) {
    if (cache[cp]) return cache[cp];
    const r = await eda.lib_Device.getByLcscIds([cp], LIB);
    const items = Array.isArray(r) ? r : (r ? [r] : []);
    cache[cp] = items[0] || null;
    return cache[cp];
  }
  const placed = [];
  const missingDev = [];
  for (const c of BOM_COMPONENTS) {
    if (!BOM_COMPONENTS.length) break;
  }
  // existing map by designator
  let existing = await eda.pcb_PrimitiveComponent.getAll() || [];
  const byDes = {};
  existing.forEach(x => { byDes[x.getState_Designator()] = x; });
  for (const c of BOM_COMPONENTS) {
    const layer = (c.side === 'B') ? 2 : 1;
    let comp = byDes[c.ref];
    if (!comp) {
      const dev = await devOf(c.cp);
      if (!dev) { missingDev.push(c.ref + ':' + c.cp); continue; }
      try { comp = await eda.pcb_PrimitiveComponent.create({ libraryUuid: LIB, uuid: dev.uuid }, layer, c.x, c.y, c.rot, false); }
      catch (e) { out.errs.push('create ' + c.ref + ':' + e); continue; }
    }
    try { await eda.pcb_PrimitiveComponent.modify(comp, { layer: layer, x: c.x, y: c.y, rotation: c.rot, designator: c.ref }); placed.push(c.ref); }
    catch (e) { out.errs.push('modify ' + c.ref + ':' + e); }
  }
  log('placed', placed.length);
  out.missingDev = missingDev;
  await new Promise(r => setTimeout(r, 2000));
  try { out.save = await eda.pcb_Document.save(); } catch (e) { out.saveErr = String(e); }
  const all = await eda.pcb_PrimitiveComponent.getAll() || [];
  out.componentCount = all.length;
  out.sample = all.slice(0, 6).map(x => [x.getState_Designator(), x.getState_Layer(), x.getState_X(), x.getState_Y()]);

  // 5) pre-routing DRC
  try {
    const drc = await eda.pcb_Drc.check(true, false, true);
    out.drc = Array.isArray(drc) ? { groups: drc.length, sample: drc.slice(0, 5).map(d => (typeof d === 'string' ? d : JSON.stringify(d).slice(0, 200))) } : drc;
  } catch (e) { out.drcErr = String(e); }
  // 6) ratlines
  try {
    const rl = await eda.pcb_Document.getRatlines({});
    out.ratlines = rl ? { total: rl.total, items: (rl.items || []).length, hasMore: rl.hasMore } : null;
  } catch (e) { out.ratlineErr = String(e); }
  out.done = true;
} catch (e) { out.fatal = String(e); }
return out;
""" % (LIB, json.dumps(comps, ensure_ascii=False), json.dumps(flat))

dst = os.path.join(PROBE, 'build_pcb.js')
io.open(dst, 'w', encoding='utf-8', newline='').write(js)
print('components:', len(comps), 'missingC:', missing_cp, 'boardPts:', len(pts))
print('wrote', dst, os.path.getsize(dst))
