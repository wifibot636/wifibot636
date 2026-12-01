import csv

MM = 39.37008
CSV = r"E:\6_harness\car-edc\hw\car-edc-hw-v1\exports\car-edc-hw-v1_layout-v0.3g-rev5.csv"
rows = []
with open(CSV, encoding="utf-8-sig") as f:
    for r in csv.DictReader(f):
        ref = (r.get("Ref") or "").strip()
        if not ref:
            continue
        side = (r.get("Side") or "F").strip()
        rows.append([ref, float(r["Board_X(mm)"]), float(r["Board_Y(mm)"]), int(float(r["Rot"] or 0)), 2 if side == "B" else 1])

# new rev6 parts: designator -> [cp, x_mm, y_mm, rot, layer]
new = {
    "FPC1": ["C19273926", 23.2, 7.2, 90, 1],
    "Q3":   ["C388536", 18.0, 13.0, 0, 1],
    "R21":  ["C176153", 16.2, 13.2, 0, 1],
    "C29":  ["C52923", 20.6, 10.4, 0, 1],
    "C30":  ["C1525", 22.0, 10.4, 0, 1],
    "C31":  ["C1525", 19.6, 12.6, 0, 1],
}
lines = []
for ref, x, y, rot, lay in rows:
    lines.append("  ['%s', %.4f, %.4f, %d, %d]," % (ref, x * MM, y * MM, rot, lay))
newl = []
for ref, v in new.items():
    newl.append("  ['%s', '%s', %.4f, %.4f, %d, %d]," % (ref, v[0], v[1] * MM, v[2] * MM, v[3], v[4]))

js = """const SCH = '12ed5522a3996984';
const PCB = 'd35ae42e90f8c146';
const POS = [
%s
];
const NEW = [
%s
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
""" % ("\n".join(lines), "\n".join(newl))

path = r"E:\6_harness\car-edc\hw\_probe\rev6_pcb.js"
with open(path, "w", encoding="utf-8", newline="\n") as f:
    f.write(js)
print("wrote", path, len(js), "rows", len(rows), "new", len(new))
