const LIB = '0819f05c4eef4c71ace90d822a990e87';
const out = [];
for (const cp of ['C55172960']) {
  try {
    const ds = await eda.lib_Device.getByLcscIds([cp], LIB);
    out.push({ cp, found: (ds || []).length, d: (ds || []).map(x => [x.name, x.footprintName, x.uuid, x.otherProperty]) });
  } catch (e) { out.push({ cp, err: String(e) }); }
}
try {
  const r = await eda.lib_Device.search('KH-FPC0.5-H1.2', LIB, undefined, undefined, 1, 20);
  out.push({ kh: (r || []).map(x => [x.name, x.supplierId, x.footprintName, x.uuid]) });
} catch (e) { out.push({ kh: String(e) }); }
return out;
