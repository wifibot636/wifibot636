import csv, io, json, os

EXP = r"E:\6_harness\car-edc\hw\car-edc-hw-v1\exports"
PROBE = r"E:\6_harness\car-edc\hw\_probe"

rows = list(csv.DictReader(io.open(os.path.join(EXP, "car-edc-hw-v1_layout-v0.3g.csv"), encoding="utf-8-sig")))
items = {}
for r in rows:
    ref = r["Ref"].strip()
    if not ref or ref.startswith("--"):
        continue
    items[ref] = {"x": float(r["Board_X"]), "y": float(r["Board_Y"]), "rot": int(float(r["Rot(deg)"] or 0)),
                  "side": (r["Side(F/B/E)"] or "F").strip()[:1]}

# pack_target (54 passives, mm, board coords)
pack = json.load(io.open(os.path.join(PROBE, "pack_target.json"), encoding="utf-8"))
for k, v in pack.items():
    if k in items:
        items[k]["x"], items[k]["y"] = float(v[0]), float(v[1])

# rev4 overrides
ov = {
    "SW8": (-9.29, -11.3, 270),
    "SW1": (-25.2, -5.8, 90),
    "J1": (-23.88, -11.95, 270),
    "U3": (24.0, 6.0, 0),
    "Q1": (17.5, 6.5, 0),
    "Q2": (-13.0, 10.5, 0),
    "D5": (13.0, -4.5, 0),
    "C13": (15.8, 12.5, 0),
    "C21": (18.5, 10.5, 0),
    "J2": (items.get("J2", {}).get("x", 36.5) - 30 - 30, items.get("J2", {}).get("y", -12) - 2.7 + 20, 0),
}
# fix J2 explicitly: v0.3g board J2 = (6.5,8) -> after -2.7 y on board => y=5.3? keep simple:
ov["J2"] = (items["J2"]["x"], items["J2"]["y"] - 2.7, 0)
ov["D6"] = (items["D6"]["x"], items["D6"]["y"] - 1.0, 0)
for k, (x, y, rot) in ov.items():
    if k in items:
        items[k]["x"], items[k]["y"], items[k]["rot"] = x, y, rot

# J3 not in CSV (deleted); add explicitly
items["J3"] = {"x": 0.0, "y": -2.4, "rot": 0, "side": "F"}

rows_js = [[k, round(v["x"], 3), round(v["y"], 3), v["rot"], 1 if v["side"] == "F" else 2] for k, v in sorted(items.items())]
print("items", len(rows_js))

js = '''const MM = 39.3701;
const T = %s;
const pcb = (await eda.dmt_Pcb.getAllPcbsInfo())[0];
const tab = await eda.dmt_EditorControl.openDocument(pcb.uuid);
const tabId = tab.tabId || tab;
await eda.dmt_EditorControl.activateDocument(tabId);
await eda.dmt_EditorControl.waitForDocumentReady(tabId, 60000);
let all = await eda.pcb_PrimitiveComponent.getAll() || [];
const bd = {}; all.forEach(c => { bd[c.getState_Designator()] = c; });
const out = { moved: 0, missing: [], rotSet: 0 };
for (const t of T) {
  const c = bd[t[0]];
  if (!c) { out.missing.push(t[0]); continue; }
  await eda.pcb_PrimitiveComponent.modify(c, { x: t[1] * MM, y: t[2] * MM, layer: t[4] });
  if (t[3]) { await eda.pcb_PrimitiveComponent.modify(c, { rotation: t[3] }); out.rotSet++; }
  out.moved++;
}
await new Promise(r => setTimeout(r, 800));
out.save = await eda.pcb_Document.save();
const comps2 = await eda.pcb_PrimitiveComponent.getAll() || [];
out.count = comps2.length;
out.j1y = (comps2.find(c => c.getState_Designator() === 'J1') || {}).getState_Y ? 0 : null;
return out;
''' % json.dumps(rows_js, ensure_ascii=False)
io.open(os.path.join(PROBE, "restore_rev5.js"), "w", encoding="utf-8").write(js)
print("wrote restore_rev5.js")
