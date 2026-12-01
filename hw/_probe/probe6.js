const LIB = '0819f05c4eef4c71ace90d822a990e87';
const P = '4bc1227258b0b072be0a03b0cf6d9939ff22a37126bf5765a2d8c971d02932ed';
const base = { projectId: P, schematicName: 'Schematic2', pageName: 'P1' };
const out = { parts: {}, searches: {}, err: null };
const known = ['TH2.54_8P_0.6', 'XH2.54-2P 直插', 'KT-0603R', 'KT-0603B', 'KT-0805G', '双塑直脚单排针 3p 19mm'];
let i = 0;
for (const nm of known) {
  i++;
  try {
    const add = await eda.sch_SourcePrimitiveComponent.add(Object.assign({}, base, { libraryUuid: LIB, name: nm, x: 1000 + i * 50, y: 3000 }));
    const v = add.value || add;
    if (!v || !v.primitiveId) { out.parts[nm] = 'ADD_FAIL ' + JSON.stringify(add); continue; }
    const pins = await eda.sch_SourcePin.getGeometry(Object.assign({}, base, { primitiveId: v.primitiveId }));
    const pl = pins.value || pins;
    out.parts[nm] = { count: pl.length, pins: pl.map(p => [p.pinNumber, p.pinName, p.x, p.y, p.side].join('|')) };
    await eda.sch_SourcePrimitiveComponent.remove(Object.assign({}, base, { primitiveId: v.primitiveId }));
  } catch (e) { out.parts[nm] = 'ERR ' + (e && e.message || e); }
}
const qs = ['12*12 轻触开关', '12x12x7 轻触', 'TS-1088-AR02016', '贴片 12x12 按键', 'pogo pad', 'POGO 5P 焊盘', '1.27 5P 排针', '20pF 0402', '22pF 0402', 'TH2.54_5P', '2.54 5P 直针', 'TS-1187A'];
for (const q of qs) {
  try {
    const r = await eda.lib_Device.search(q, LIB, undefined, undefined, 1, 8);
    const v = (r && r.value) || r;
    const arr = v.items || v || [];
    out.searches[q] = (arr || []).slice(0, 6).map(it => ({ n: it.name, u: it.uuid, c: it.supplierId, fp: (it.footprint && it.footprint.displayTitle) || it.footprintName }));
  } catch (e) { out.searches[q] = 'ERR ' + (e && e.message || e); }
}
return out;
