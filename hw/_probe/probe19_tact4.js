const lib = '0819f05c4eef4c71ace90d822a990e87';
const qs = ['TS-1187', 'TS-1186', 'TS-1088', 'SKQG', '轻触开关 4.0', '4.0H 轻触', '5.2x5.2', '5.1x5.1 轻触'];
const out = { libWarmCheck: null, results: {} };
try {
  const all = await eda.lib_Device.search('轻触', lib, undefined, undefined, undefined, 1);
  out.libWarmCheck = all ? all.length : 'null';
} catch (e) {
  out.libWarmCheck = 'ERR ' + e.message;
  await new Promise(r => setTimeout(r, 3000));
}
for (const q of qs) {
  try {
    const r = await eda.lib_Device.search(q, lib, undefined, undefined, undefined, 1);
    out.results[q] = (r || []).slice(0, 24).map(d => ({
      name: d.name,
      lcsc: d.supplierId,
      fp: (d.footprint && d.footprint.displayTitle) || d.footprintName,
      desc: d.description ? String(d.description).slice(0, 90) : ''
    }));
  } catch (e) {
    out.results[q] = 'ERR ' + e.message;
  }
}
return out;
