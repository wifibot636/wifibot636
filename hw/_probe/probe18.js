const lib = '0819f05c4eef4c71ace90d822a990e87';
const sleep = ms => new Promise(r => setTimeout(r, ms));
const mm = v => Math.round(v / 39.3701 * 100) / 100;
const out = {};
async function searchWithRetry(kw) {
  for (let i = 0; i < 8; i++) {
    try {
      const r = await eda.lib_Device.search(kw, lib, undefined, undefined, 1, 1);
      const items = (r && r.value) ? r.value : (Array.isArray(r) ? r : []);
      if (items.length) return items;
    } catch (e) { }
    await sleep(400);
  }
  return [];
}
const list = ['SIQ-02FVS3', 'USB-TYPE_C16P', '5P-2.54PH', 'WT125AL_1.25MMX2PIN'];
for (const name of list) {
  const items = await searchWithRetry(name);
  if (!items.length) { out[name] = 'not found'; continue; }
  const it = items[0];
  try {
    const g = await eda.lib_Footprint.getGeometry(it.footprintUuid || it.fpUuid, lib);
    const bb = b => b ? { x0: mm(b.minX), y0: mm(b.minY), x1: mm(b.maxX), y1: mm(b.maxY), w: mm(b.maxX - b.minX), h: mm(b.maxY - b.minY) } : null;
    out[name] = {
      found: it.name, supplierId: it.supplierId, fp: it.footprintName,
      pads: (g.pads || []).map(p => [p.padNumber, p.layer, mm(p.x), mm(p.y), p.width ? mm(p.width) : null, p.height ? mm(p.height) : null]),
      body: bb(g.bodyBBox), model3D: bb(g.model3DBBox)
    };
  } catch (e) { out[name] = { found: it.name, error: (e && e.message) || String(e) }; }
}
return out;
