const LIB = '0819f05c4eef4c71ace90d822a990e87';
const P = '4bc1227258b0b072be0a03b0cf6d9939ff22a37126bf5765a2d8c971d02932ed';
const base = { projectId: P, schematicName: 'Schematic2', pageName: 'P1' };
const out = { lcsc: {}, byName: {}, twoPin: null, wire: null, err: null };
const codes = ['C25744','C25741','C11702','C25104','C25905','C1525','C19702','C19666','C2286','C2297','C318884','C160404'];
const names = ['0402WGF1002TCE','0402WGF1004TCE','CL05B104KO5NNNC','CL10A106KP8NNNC','TS-1187A','KT-0805R','TYPE-C-31-M-12','PZ254V-11-08P','PH1.25-2P','SS12D00G3','EC11J'];
const norm = (it) => ({ n: it.name, u: it.uuid, c: it.supplierId, fp: (it.footprint && it.footprint.displayTitle) || it.footprintName });
for (const c of codes) {
  try {
    const r = await eda.lib_Device.getByLcscIds([c], LIB);
    const v = (r && r.value) || r;
    const arr = Array.isArray(v) ? v : (v.items || v.devices || []);
    out.lcsc[c] = (arr || []).slice(0, 2).map(norm);
  } catch (e) { out.lcsc[c] = 'ERR ' + (e && e.message || e); }
}
for (const q of names) {
  try {
    const r = await eda.lib_Device.search(q, LIB, undefined, undefined, 1, 6);
    const v = (r && r.value) || r;
    const arr = v.items || v || [];
    out.byName[q] = { total: v.total, items: (arr || []).slice(0, 4).map(norm) };
  } catch (e) { out.byName[q] = 'ERR ' + (e && e.message || e); }
}
// reliable 2-pin placement using C25744 (10k 0402) if found
try {
  const cand = await eda.lib_Device.getByLcscIds(['C25744'], LIB);
  const v = (cand && cand.value) || cand;
  const arr = Array.isArray(v) ? v : (v.items || v.devices || []);
  const it = arr[0];
  if (!it) throw new Error('C25744 not found');
  const add = await eda.sch_SourcePrimitiveComponent.add(Object.assign({}, base, { libraryUuid: LIB, name: it.name, x: 2000, y: 6000 }));
  const pid = (add.value || add).primitiveId;
  const pins = await eda.sch_SourcePin.getGeometry(Object.assign({}, base, { primitiveId: pid }));
  const pl = (pins.value || pins) || [];
  const det = await eda.sch_SourcePrimitiveComponent.get(Object.assign({}, base, { primitiveId: pid }));
  const dv = det.value || det;
  out.twoPin = { pid, desig: (add.value || add).designator, name: it.name, pins: pl, propKeys: Object.keys(dv.properties || {}) };
  const p1 = pl[0] || { x: 2000, y: 6000, side: 'left' };
  const dirMap = { left: [-1, 0], right: [1, 0], top: [0, 1], bottom: [0, -1] };
  const s = String(p1.side || '').toLowerCase();
  const dir = dirMap[s] || [-1, 0];
  const wx = p1.x + dir[0] * 100;
  const wy = p1.y + dir[1] * 100;
  const w = await eda.sch_SourcePrimitiveWire.add(Object.assign({}, base, { line: [p1.x, p1.y, wx, wy], net: 'TEST_NET' }));
  const lab = await eda.sch_SourcePrimitiveAttribute.addNetLabel(Object.assign({}, base, { net: 'TEST_NET', x: wx, y: wy, rotation: dir[0] < 0 ? 180 : 0 }));
  out.wire = { side: s, from: [p1.x, p1.y], to: [wx, wy], w, lab };
  const rmC = await eda.sch_SourcePrimitiveComponent.remove(Object.assign({}, base, { primitiveId: pid }));
  out.cleanupComponent = rmC;
} catch (e) { out.err = 'twoPin: ' + (e && e.stack || e); }
return out;
