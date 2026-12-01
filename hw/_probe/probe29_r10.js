const LIB = '0819f05c4eef4c71ace90d822a990e87';
const out = [];
for (const q of ['10Ω 0603', '10R 0603', '0603 10Ω', '10Ω ±1% 0603', '10R0 0603']) {
  try {
    const r = await eda.lib_Device.search(q, LIB, undefined, undefined, 1, 40);
    out.push({ q, n: (r || []).length, items: (r || []).filter(x => (x.footprintName || '').indexOf('0603') >= 0 || (x.name || '').indexOf('0603') >= 0).slice(0, 6).map(x => [x.name, x.supplierId, x.uuid, x.footprintName]) });
  } catch (e) { out.push({ q, err: String(e) }); }
}
return out;
