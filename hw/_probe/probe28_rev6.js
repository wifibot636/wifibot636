const LIB = '0819f05c4eef4c71ace90d822a990e87';
const rows = [];
async function info(cp) {
  const ds = await eda.lib_Device.getByLcscIds([cp], LIB);
  if (!ds || !ds.length) { rows.push({ cp, err: 'not found' }); return; }
  const d = ds[0];
  rows.push({ cp, name: d.name, uuid: d.uuid, symbolUuid: d.symbolUuid, footprintUuid: d.footprintUuid });
}
for (const cp of ['C19273926', 'C388536', 'C11702']) { try { await info(cp); } catch (e) { rows.push({ cp, err: String(e) }); } }
// search a 10 ohm 0603 resistor
try {
  const r = await eda.lib_Device.search('10Ω 0603', LIB, undefined, undefined, 1, 10);
  rows.push({ search10: (r || []).slice(0, 8).map(x => [x.name, x.supplierId, x.uuid, x.symbolUuid, x.footprintUuid]) });
} catch (e) { rows.push({ search10: String(e) }); }
// symbol pin geometry
async function sym(uuid) {
  if (!uuid) return null;
  try {
    const g = await eda.lib_Symbol.getGeometry(uuid, LIB);
    const pins = (g && g.pins) ? g.pins.map(p => [p.pinNumber, p.pinName, p.x, p.y, p.side, p.length]) : null;
    return { bbox: g && g.bbox, pins };
  } catch (e) { return String(e); }
}
for (const r of rows) {
  if (r.symbolUuid) { r.symbol = await sym(r.symbolUuid); }
}
return rows;
