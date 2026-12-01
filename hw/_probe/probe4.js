const LIB = '0819f05c4eef4c71ace90d822a990e87';
const P = '4bc1227258b0b072be0a03b0cf6d9939ff22a37126bf5765a2d8c971d02932ed';
const base = { projectId: P, schematicName: 'Schematic2', pageName: 'P1' };
const out = { lcsc: {}, names: {}, conn: null, netlist: null, err: null };
const codes = ['C1550', 'C52923', 'C25871', 'C2296', 'C2288', 'C2290', 'C7593', 'C72043'];
const names = ['2.54mm 8P 排母', '2.54 5P 排针', '1.25 2P 卧贴', 'PH1.25-2P', 'XH2.54-2P', 'SW-SMD 6.0x6.0', 'TS-1088', 'KT-0603B'];
const norm = (it) => ({ n: it.name, u: it.uuid, c: it.supplierId, fp: (it.footprint && it.footprint.displayTitle) || it.footprintName || it.supplierFootprint });
for (const c of codes) {
  try {
    const r = await eda.lib_Device.getByLcscIds([c], LIB);
    const v = (r && r.value) || r;
    const arr = Array.isArray(v) ? v : (v.items || v.devices || []);
    out.lcsc[c] = (arr || []).length ? norm(arr[0]) : 'MISS';
  } catch (e) { out.lcsc[c] = 'ERR ' + (e && e.message || e); }
}
for (const q of names) {
  try {
    const r = await eda.lib_Device.search(q, LIB, undefined, undefined, 1, 6);
    const v = (r && r.value) || r;
    const arr = v.items || v || [];
    out.names[q] = (arr || []).slice(0, 3).map(norm);
  } catch (e) { out.names[q] = 'ERR ' + (e && e.message || e); }
}
// connectivity mini test: two resistors wired pin-to-pin with net label
try {
  const mk = async (x, y, lcsc) => {
    const r = await eda.lib_Device.getByLcscIds([lcsc], LIB);
    const v = (r && r.value) || r; const arr = Array.isArray(v) ? v : (v.items || v.devices || []);
    const add = await eda.sch_SourcePrimitiveComponent.add(Object.assign({}, base, { libraryUuid: LIB, name: arr[0].name, x, y }));
    const pid = (add.value || add).primitiveId;
    const pins = await eda.sch_SourcePin.getGeometry(Object.assign({}, base, { primitiveId: pid }));
    return { pid, desig: (add.value || add).designator, pins: pins.value || pins };
  };
  const a = await mk(3000, 7000, 'C25744');
  const b = await mk(3600, 7000, 'C25744');
  const pa = a.pins.find(p => String(p.side).toLowerCase() === 'right') || a.pins[0];
  const pb = b.pins.find(p => String(p.side).toLowerCase() === 'left') || b.pins[0];
  const mid = (pa.x + pb.x) / 2;
  const w1 = await eda.sch_SourcePrimitiveWire.add(Object.assign({}, base, { line: [pa.x, pa.y, mid, pa.y], net: 'NET_A' }));
  const l1 = await eda.sch_SourcePrimitiveAttribute.addNetLabel(Object.assign({}, base, { net: 'NET_A', x: mid, y: pa.y, rotation: 0 }));
  const w2 = await eda.sch_SourcePrimitiveWire.add(Object.assign({}, base, { line: [pb.x, pb.y, mid, pb.y], net: 'NET_A' }));
  const l2 = await eda.sch_SourcePrimitiveAttribute.addNetLabel(Object.assign({}, base, { net: 'NET_A', x: mid, y: pb.y, rotation: 180 }));
  await new Promise(r => setTimeout(r, 1500));
  let nl = null;
  try {
    const f = await eda.sch_ManufactureData.getNetlistFile('probe_conn', 'probe_conn');
    nl = { file: { name: f.name, size: f.size, type: f.type } };
    let txt = null;
    if (f && typeof f.text === 'function') txt = await f.text();
    if (txt) nl.text = txt.slice(0, 3000);
  } catch (e) { nl = 'ERR ' + (e && e.message || e); }
  out.conn = { a: { pid: a.pid, desig: a.desig }, b: { pid: b.pid, desig: b.desig }, pa, pb, w1, l1, w2, l2, netlist: nl };
  // cleanup: remove both comps (wires/labels attached get removed with them?)
  const rmA = await eda.sch_SourcePrimitiveComponent.remove(Object.assign({}, base, { primitiveId: a.pid }));
  const rmB = await eda.sch_SourcePrimitiveComponent.remove(Object.assign({}, base, { primitiveId: b.pid }));
  out.conn.rm = { rmA, rmB };
} catch (e) { out.err = 'conn: ' + (e && e.stack || e); }
return out;
