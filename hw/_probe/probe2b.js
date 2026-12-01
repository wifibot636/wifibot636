const LIB = '0819f05c4eef4c71ace90d822a990e87';
const P = '4bc1227258b0b072be0a03b0cf6d9939ff22a37126bf5765a2d8c971d02932ed';
const base = { projectId: P, schematicName: 'Schematic2', pageName: 'P1' };
const out = { queries: {}, props: null, twoPin: null, wireTest: null, cleanup: null, err: null };
const list = ['2.54-8P', 'XH1.25-2P', '6*6*5', 'RGB 0805', 'SS12D00', 'pogo 5P', '25MHz 5032', '20pF 0402', '10k 0402', '330R 0402', '1k 0402', '5.1k 0402', '100k 0402', '2.4k 0402', '100nF 0402', '1uF 0402', '10uF 0603', '4.7uF 0603', 'LED 0805 red', 'LED 0805 green', '1.27-5P', 'JST 1.25'];
const norm = (it) => ({ n: it.name, u: it.uuid, c: it.supplierId, fp: (it.footprint && it.footprint.displayTitle) || it.footprintName, sym: (it.symbol && it.symbol.displayTitle) || it.symbolName, m: it.manufacturer });
for (const q of list) {
  try {
    const r = await eda.lib_Device.search(q, LIB, undefined, undefined, 1, 4);
    const items = (r && r.value && r.value.items) || (r && r.items) || r || [];
    out.queries[q] = (Array.isArray(items) ? items : []).slice(0, 3).map(norm);
  } catch (e) { out.queries[q] = 'ERR ' + (e && e.message || e); }
}
// properties of the MCU already placed in task-1 probe
try {
  const d = await eda.sch_SourcePrimitiveComponent.get(Object.assign({}, base, { designator: 'U1' }));
  const v = d.value || d;
  out.props = { keys: Object.keys(v.properties || {}), properties: v.properties };
} catch (e) { out.err = 'props: ' + (e && e.message || e); }
// place a 2-pin resistor to inspect properties + side/wire behaviour
try {
  const dev = await eda.lib_Device.search('10k 0402', LIB, undefined, undefined, 1, 1);
  const it = ((dev.value && dev.value.items) || dev.items || [])[0];
  const add = await eda.sch_SourcePrimitiveComponent.add(Object.assign({}, base, { libraryUuid: LIB, name: it.name, x: 2000, y: 6000, rotation: 0 }));
  const pid = (add.value || add).primitiveId;
  const pins = await eda.sch_SourcePin.getGeometry(Object.assign({}, base, { primitiveId: pid }));
  const pl = (pins.value || pins) || [];
  const det = await eda.sch_SourcePrimitiveComponent.get(Object.assign({}, base, { primitiveId: pid }));
  const dv = det.value || det;
  out.twoPin = { pid, name: it.name, bbox: pl.length ? pl[0].bodyBBox : null, pins: pl.map(p => ({ n: p.pinNumber, nm: p.pinName, x: p.x, y: p.y, side: p.side, len: p.length })), propKeys: Object.keys(dv.properties || {}), props: dv.properties };
  // wire from pin 1 outward according to side
  const p1 = pl[0];
  const dirMap = { left: [-1, 0], right: [1, 0], top: [0, 1], bottom: [0, -1] };
  const dir = dirMap[String(p1.side).toLowerCase()] || [-1, 0];
  const wx = p1.x + dir[0] * 100;
  const wy = p1.y + dir[1] * 100;
  const w = await eda.sch_SourcePrimitiveWire.add(Object.assign({}, base, { line: [p1.x, p1.y, wx, wy], net: 'TEST_NET' }));
  const lab = await eda.sch_SourcePrimitiveAttribute.addNetLabel(Object.assign({}, base, { net: 'TEST_NET', x: wx, y: wy, rotation: dir[0] < 0 ? 180 : 0 }));
  out.wireTest = { side: p1.side, from: [p1.x, p1.y], to: [wx, wy], wire: w, label: lab };
  // cleanup test device + wire + label
  const rm1 = await eda.sch_SourcePrimitiveComponent.remove(Object.assign({}, base, { primitiveId: pid }));
  out.cleanup = { rmComponent: rm1 };
} catch (e) { out.err = (out.err || '') + ' twoPin: ' + (e && e.stack || e); }
return out;
