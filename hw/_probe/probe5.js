const LIB = '0819f05c4eef4c71ace90d822a990e87';
const P = '4bc1227258b0b072be0a03b0cf6d9939ff22a37126bf5765a2d8c971d02932ed';
const base = { projectId: P, schematicName: 'Schematic2', pageName: 'P1' };
const out = { parts: {}, searches: {}, err: null };
const sleep = (ms) => new Promise(r => setTimeout(r, ms));
const known = ['USB-TYPE_C16P沉', 'EC11J 5DM20P1ZD15F7', 'TS-1187A-B-A-B', 'MAX98357AETE+T', 'TP4056', 'AP2112K-3.3TRG1', 'SS12D00G3_C50377147', 'WT125AL_1.25MMX2PIN', 'NX5032GA-25MHZ-STD-CSK-4'];
let i = 0;
for (const nm of known) {
  i++;
  try {
    const add = await eda.sch_SourcePrimitiveComponent.add(Object.assign({}, base, { libraryUuid: LIB, name: nm, x: 1000 + i * 50, y: 2000 }));
    const v = add.value || add;
    if (!v || !v.primitiveId) { out.parts[nm] = 'ADD_FAIL ' + JSON.stringify(add); continue; }
    const pins = await eda.sch_SourcePin.getGeometry(Object.assign({}, base, { primitiveId: v.primitiveId }));
    const pl = pins.value || pins;
    const det = await eda.sch_SourcePrimitiveComponent.get(Object.assign({}, base, { primitiveId: v.primitiveId }));
    const dv = det.value || det;
    out.parts[nm] = { pid: v.primitiveId, designator: v.designator, count: pl.length, bb: pl[0] && pl[0].bodyBBox, pins: pl.map(p => [p.pinNumber, p.pinName, p.x, p.y, p.side].join('|')), attrs: { supplierPart: (dv.properties || {})['Supplier Part'], manuPart: (dv.properties || {})['Manufacturer Part'] } };
    await eda.sch_SourcePrimitiveComponent.remove(Object.assign({}, base, { primitiveId: v.primitiveId }));
  } catch (e) { out.parts[nm] = 'ERR ' + (e && e.message || e); }
}
const qs = ['2.54 8P 排母', '2.54-8P', '排针 8P', 'pogo 5P', '1.27 5P', '0402WGF2401TCE', 'CL05C200JB5NNNC', '0402 0R', '2.54 5P', '2.54 3P'];
for (const q of qs) {
  try {
    const r = await eda.lib_Device.search(q, LIB, undefined, undefined, 1, 6);
    const v = (r && r.value) || r;
    const arr = v.items || v || [];
    out.searches[q] = (arr || []).slice(0, 5).map(it => ({ n: it.name, u: it.uuid, c: it.supplierId, fp: (it.footprint && it.footprint.displayTitle) || it.footprintName }));
  } catch (e) { out.searches[q] = 'ERR ' + (e && e.message || e); }
}
return out;
