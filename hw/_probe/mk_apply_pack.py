import json, io

tgt = json.load(io.open(r'E:\6_harness\car-edc\hw\_probe\pack_target.json', encoding='utf-8'))
# J1 slightly inward (0.35mm) to satisfy board-edge pad clearance
tgt['J1'] = [-27.15, -13.5]
rows = [[k, v[0], v[1]] for k, v in tgt.items()]
js = '''const MM = 39.3701;
const T = %s;
const out = { moved: 0, steps: [] };
const pcb = (await eda.dmt_Pcb.getAllPcbsInfo())[0];
const tab = await eda.dmt_EditorControl.openDocument(pcb.uuid);
const tabId = tab.tabId || tab;
await eda.dmt_EditorControl.activateDocument(tabId);
await eda.dmt_EditorControl.waitForDocumentReady(tabId, 60000);
let all = await eda.pcb_PrimitiveComponent.getAll() || [];
const bd = {}; all.forEach(c => { bd[c.getState_Designator()] = c; });
for (const t of T) {
  const c = bd[t[0]];
  if (!c) { out.steps.push('missing ' + t[0]); continue; }
  await eda.pcb_PrimitiveComponent.modify(c, { x: t[1] * MM, y: t[2] * MM });
  out.moved++;
}
await new Promise(r => setTimeout(r, 800));
out.save = await eda.pcb_Document.save();
const d = await eda.pcb_Drc.check(true, false, true) || [];
function collect(errs, list) {
  for (const e of errs || []) {
    if (Array.isArray(e)) { collect(e, list); continue; }
    if (e && Array.isArray(e.list)) { collect(e.list, list); continue; }
    if (e && e.errorObjType) list.push(e);
  }
  return list;
}
const f = collect(d, []);
out.byType = {}; f.forEach(e => { out.byType[e.errorObjType] = (out.byType[e.errorObjType] || 0) + 1; });
const bo = f.filter(e => e.errorObjType === 'Board Outline to SMD Pad').map(e => (e.obj1 && e.obj1.suffix) || (e.obj2 && e.obj2.suffix));
out.borderObjs = bo.slice(0, 40);
const sm = f.filter(e => e.errorObjType === 'SMD Pad to SMD Pad').map(e => [(e.obj1 && e.obj1.suffix), (e.obj2 && e.obj2.suffix)].join('<>'));
out.smdPairs = sm;
return out;
''' % json.dumps(rows, ensure_ascii=False)
io.open(r'E:\6_harness\car-edc\hw\_probe\pcb_apply_pack.js', 'w', encoding='utf-8').write(js)
print('wrote apply script, rows', len(rows))
