const lib = '0819f05c4eef4c71ace90d822a990e87';
const qs = ['6x6x4.0', '6x6x4.3', '6*6*4', 'TS-1187A 4.0', 'TS-1187A', 'TS1187AQCHT', '4.0mm 轻触', '轻触开关 6x6', 'TS-1189', 'TS-1140'];
const out = { results: {} };
for (const q of qs) {
  try {
    const r = await eda.lib_Device.search(q, lib, undefined, undefined, undefined, 1);
    out.results[q] = (r || []).slice(0, 20).map(d => ({
      name: d.name, lcsc: d.supplierId,
      fp: (d.footprint && d.footprint.displayTitle) || d.footprintName,
      desc: d.description ? String(d.description).slice(0, 120) : ''
    }));
  } catch (e) { out.results[q] = 'ERR ' + e.message; }
}
// 精确查现有料号
try {
  const r = await eda.lib_Device.getByLcscIds(['C318884'], lib);
  out.currentTact = r ? { name: r.name, desc: String(r.description || '').slice(0, 160) } : null;
} catch (e) { out.currentTact = 'ERR ' + e.message; }
return out;
