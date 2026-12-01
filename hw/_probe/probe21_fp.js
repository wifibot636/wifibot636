const LIB = '0819f05c4eef4c71ace90d822a990e87';
const out = {};
// warm-up
try { await eda.lib_Device.search('TP4056', LIB); } catch (e) { await new Promise(r => setTimeout(r, 2000)); }
const ss = await eda.lib_Device.getByLcscIds(['C50377147'], LIB);
const mw = await eda.lib_Device.getByLcscIds(['C25168851'], LIB);
const pick = (a) => Array.isArray(a) ? (a[0] || null) : (a && a.uuid ? a : null);
const ssD = pick(ss), mwD = pick(mw);
out.ssDev = ssD ? { name: ssD.name, uuid: ssD.uuid, c: ssD.supplierId, fpUuid: ssD.footprintUuid, fp: ssD.footprint && ssD.footprint.displayTitle } : ss;
out.mwDev = mwD ? { name: mwD.name, uuid: mwD.uuid, c: mwD.supplierId, fpUuid: mwD.footprintUuid, fp: mwD.footprint && mwD.footprint.displayTitle } : mw;
const M = 39.3701;
const r = (b) => b ? { x0: +(b.minX / M).toFixed(2), y0: +(b.minY / M).toFixed(2), x1: +(b.maxX / M).toFixed(2), y1: +(b.maxY / M).toFixed(2) } : null;
const geom = async (dev) => {
  if (!dev || !dev.fpUuid) return null;
  try {
    const g = await eda.lib_Footprint.getGeometry(dev.fpUuid, dev.libraryUuid || LIB);
    const G = (g && g.value) ? g.value : g;
    if (!G) return { raw: g };
    return {
      body: r(G.bodyBBox), full: r(G.fullBBox),
      pads: (G.pads || []).map(p => ({ n: p.padNumber || p.number, x: +((p.x || 0) / M).toFixed(2), y: +((p.y || 0) / M).toFixed(2), w: +(((p.width || p.w || 0)) / M).toFixed(2), h: +(((p.height || p.h || 0)) / M).toFixed(2) }))
    };
  } catch (e) { return { error: String(e) }; }
};
out.ssGeom = await geom(ssD);
out.mwGeom = await geom(mwD);
return JSON.stringify(out);
