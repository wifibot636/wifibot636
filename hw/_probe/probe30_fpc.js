const LIB = '0819f05c4eef4c71ace90d822a990e87';
const out = [];
const seen = {};
async function collect(q) {
  let r = [];
  try { r = await eda.lib_Device.search(q, LIB, undefined, undefined, 1, 60) || []; } catch (e) { return; }
  for (const d of r) {
    const n = d.name || '';
    if (!/0\.5|FPC|FPC\b/i.test(n + ' ' + (d.footprintName || ''))) continue;
    if (seen[d.uuid]) continue;
    seen[d.uuid] = 1;
    const props = d.otherProperty || {};
    const h = props['Height Above Board'] || props['Height'] || props['Switch Height'] || '';
    out.push([n, d.supplierId, h, d.footprintName, d.uuid]);
  }
}
for (const q of ['FPC 0.5 8P', 'FPC0.5-8P', '0.5mm 8P FPC', 'FPC 8P 0.5mm 下接', 'FPC 8P 0.5mm 上接', 'HC-FPC 0.5 8P', 'FPC-0.5-8P']) { await collect(q); }
return out.slice(0, 40);
