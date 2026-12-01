const LIB = '0819f05c4eef4c71ace90d822a990e87';
const out = { parts: {}, err: [] };
const cur = await eda.dmt_Project.getCurrentProjectInfo();
const P = (cur.value !== undefined ? cur.value : cur).uuid;
const base0 = { projectId: P, schematicName: 'Schematic1', pageName: 'P3' };
const names = [
  'SIQ-02FVS3', 'SIQ-02FVS3_1', 'SIQ-02FVS3_2',
  'HX DM1-3P 1A', 'MT-0-123-L001-D000-RS', 'MT-0-123-D001-D000-LF',
  'LM66100DCKR', 'SS14_C53058726', 'DW01A_C18164398', 'FS8205A', 'TP4056_C382139'
];
for (const n of names) {
  try {
    const add = await eda.sch_SourcePrimitiveComponent.add(Object.assign({}, base0, { libraryUuid: LIB, name: n, x: 700, y: 700 }));
    const v = add.value !== undefined ? add.value : add;
    if (!v || !v.primitiveId) { out.err.push('add ' + n); continue; }
    const g = await eda.sch_SourcePin.getGeometry(Object.assign({}, base0, { primitiveId: v.primitiveId }));
    const pins = (g.value !== undefined ? g.value : g) || [];
    out.parts[n] = {
      uuid: v.primitiveId, dz: v.designator,
      pins: pins.map(p => [String(p.pinNumber), p.pinName, p.side, Math.round(p.x), Math.round(p.y)].join('|')),
      bbox: pins.length && pins[0].bodyBBox ? pins[0].bodyBBox : null
    };
    await eda.sch_SourcePrimitiveComponent.remove(Object.assign({}, base0, { primitiveId: v.primitiveId }));
  } catch (e) { out.err.push(n + ': ' + ((e && e.message) || e)); }
  await new Promise(r => setTimeout(r, 400));
}
out.search = {};
const pick = r => {
  const v = r && r.value !== undefined ? r.value : r;
  const a = Array.isArray(v) ? v : (v && v.items) || [];
  return a.slice(0, 3).map(x => [x.name, x.uuid, x.supplierId].join('|'));
};
for (const q of ['0402WGF1000TCE', '0402WGF2001TCE', '0402WGF680JTCE', '0402WGF1004TCE']) {
  try { out.search[q] = pick(await eda.lib_Device.search(q, LIB)); } catch (e) { out.search[q] = 'ERR'; }
  await new Promise(r => setTimeout(r, 350));
}
return out;
