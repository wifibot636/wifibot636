const LIB = '0819f05c4eef4c71ace90d822a990e87';
const P = '4bc1227258b0b072be0a03b0cf6d9939ff22a37126bf5765a2d8c971d02932ed';
const base = { projectId: P, schematicName: 'Schematic2', pageName: 'P1' };
const out = { searches: {}, parts: {}, err: null };
const qs = ['12*12*7 直插轻触', '12x12x7 直插', '轻触开关 12*12 TH', 'HX12x12', 'POGO-SMD_5P', '5P-2.54PH', '1.25 2P 贴片 连接器'];
for (const q of qs) {
  try {
    const r = await eda.lib_Device.search(q, LIB, undefined, undefined, 1, 8);
    const v = (r && r.value) || r;
    const arr = v.items || v || [];
    out.searches[q] = (arr || []).slice(0, 6).map(it => ({ n: it.name, u: it.uuid, c: it.supplierId, fp: (it.footprint && it.footprint.displayTitle) || it.footprintName }));
  } catch (e) { out.searches[q] = 'ERR ' + (e && e.message || e); }
}
const known = ['5P-2.54PH', 'HX 12x12x7.3TPFT-Y'];
let i = 0;
for (const nm of known) {
  i++;
  try {
    const add = await eda.sch_SourcePrimitiveComponent.add(Object.assign({}, base, { libraryUuid: LIB, name: nm, x: 1000 + i * 80, y: 4000 }));
    const v = add.value || add;
    if (!v || !v.primitiveId) { out.parts[nm] = 'ADD_FAIL ' + JSON.stringify(add); continue; }
    const pins = await eda.sch_SourcePin.getGeometry(Object.assign({}, base, { primitiveId: v.primitiveId }));
    const pl = pins.value || pins;
    out.parts[nm] = { count: pl.length, pins: pl.map(p => [p.pinNumber, p.pinName, p.x, p.y, p.side].join('|')) };
    await eda.sch_SourcePrimitiveComponent.remove(Object.assign({}, base, { primitiveId: v.primitiveId }));
  } catch (e) { out.parts[nm] = 'ERR ' + (e && e.message || e); }
}
return out;
