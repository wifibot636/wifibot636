import csv, io, json

lib = '0819f05c4eef4c71ace90d822a990e87'
MM = 39.3701
LAYER2 = ['J2', 'J4', 'J5']
rows = []
with io.open(r'E:\6_harness\car-edc\hw\car-edc-hw-v1\exports\car-edc-hw-v1_layout-v0.3g.csv', encoding='utf-8-sig') as f:
    for r in csv.DictReader(f):
        ref = (r.get('Ref') or '').strip()
        if not ref or ref in ('--', 'M2') or ref.startswith('STRUCT'):
            continue
        bx = float(r['Board_X']); by = float(r['Board_Y']); rot = float(r['Rot(deg)'] or 0)
        rows.append({'ref': ref, 'x': round(bx * MM, 3), 'y': round(by * MM, 3), 'rot': rot,
                     'layer': 2 if ref in LAYER2 else 1})
# J3 placed per Lead: 8x 2.54 TH pads row at board y=-2.4
for r in rows:
    if r['ref'] == 'J3':
        r['x'] = 0.0; r['y'] = round(-2.4 * MM, 3); r['rot'] = 0; r['layer'] = 1
print('components in table:', len(rows))
js = '''const MM = 39.3701;
const TABLE = %s;
const out = { steps: [] };
const pcb = (await eda.dmt_Pcb.getAllPcbsInfo())[0];
const tab = await eda.dmt_EditorControl.openDocument(pcb.uuid);
const tabId = tab.tabId || tab;
await eda.dmt_EditorControl.activateDocument(tabId);
await eda.dmt_EditorControl.waitForDocumentReady(tabId, 60000);
const sch = (await eda.dmt_Schematic.getAllSchematicsInfo())[0];
out.import = await eda.pcb_Document.importChanges(sch.uuid, true);
await new Promise(r => setTimeout(r, 2000));
let all = await eda.pcb_PrimitiveComponent.getAll() || [];
out.afterImport = all.length;
const byDes = {};
all.forEach(c => { byDes[c.getState_Designator()] = c; });
for (const t of TABLE) {
  const c = byDes[t.ref];
  if (!c) { out.steps.push('missing ' + t.ref); continue; }
  await eda.pcb_PrimitiveComponent.modify(c, { x: t.x, y: t.y, rotation: t.rot, layer: t.layer });
}
await new Promise(r => setTimeout(r, 800));
out.save = await eda.pcb_Document.save();
all = await eda.pcb_PrimitiveComponent.getAll() || [];
out.comps = all.length;
const byL = {}; all.forEach(c => { const L = c.getState_Layer(); byL[L] = (byL[L] || 0) + 1; });
out.byLayer = byL;
const j3 = all.filter(c => c.getState_Designator() === 'J3')[0];
out.j3 = j3 ? [j3.getState_X(), j3.getState_Y(), j3.getState_Layer()] : null;
return out;
''' % json.dumps(rows, ensure_ascii=False)
io.open(r'E:\6_harness\car-edc\hw\_probe\pcb_restore_all.js', 'w', encoding='utf-8').write(js)
print('wrote pcb_restore_all.js')
