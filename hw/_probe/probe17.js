const lib = '0819f05c4eef4c71ace90d822a990e87';
const mm = v => Math.round(v / 39.3701 * 100) / 100;
const out = {};
const list = ['SIQ-02FVS3', 'USB-TYPE_C16P沉', '5P-2.54PH', 'WT125AL_1.25MMX2PIN'];
for (const name of list) {
  try {
    const r = await eda.lib_Device.search(name, lib, undefined, undefined, 1, 1);
    const it = (r && r.value ? r.value : [])[0];
    if (!it) { out[name] = 'not found'; continue; }
    const g = await eda.lib_Footprint.getGeometry(it.footprintUuid, lib);
    const bb = b => b ? { x0: mm(b.minX), y0: mm(b.minY), x1: mm(b.maxX), y1: mm(b.maxY), w: mm(b.maxX - b.minX), h: mm(b.maxY - b.minY) } : null;
    out[name] = {
      fp: it.footprintName, pads: (g.pads || []).map(p => [p.padNumber, p.layer, mm(p.x), mm(p.y), p.width ? mm(p.width) : null, p.height ? mm(p.height) : null]),
      body: bb(g.bodyBBox), full: bb(g.fullBBox), model3D: bb(g.model3DBBox)
    };
  } catch (e) { out[name] = { error: (e && e.message) || String(e) }; }
}
return out;
