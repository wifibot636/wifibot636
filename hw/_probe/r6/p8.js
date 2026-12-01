const MM = 39.3701;
const res = {};
async function step(n, f) { try { res[n] = await f(); } catch (e) { res[n] = 'ERR:' + (e && e.message ? e.message : String(e)); } }
const mm = v => +(v / MM).toFixed(3);
async function geom(uuid, lib) {
  try {
    const g = await eda.lib_Footprint.getGeometry(uuid, lib || 'project');
    if (!g) return 'null';
    return {
      body: { x0: mm(g.bodyBBox.minX), y0: mm(g.bodyBBox.minY), x1: mm(g.bodyBBox.maxX), y1: mm(g.bodyBBox.maxY) },
      full: { x0: mm(g.fullBBox.minX), y0: mm(g.fullBBox.minY), x1: mm(g.fullBBox.maxX), y1: mm(g.fullBBox.maxY) },
      court: g.courtyardBBox ? { x0: mm(g.courtyardBBox.minX), y0: mm(g.courtyardBBox.minY), x1: mm(g.courtyardBBox.maxX), y1: mm(g.courtyardBBox.maxY) } : null,
      pads: g.pads.map(p => ({ n: p.padNumber, t: p.type, pl: p.plated, x: mm(p.x), y: mm(p.y), w: mm(p.width), h: mm(p.height), r: p.rotation, ly: p.layerIds }))
    };
  } catch (e) { return 'ERR:' + String(e); }
}
const FP = { FPC: '0513c6fd52991000', U1: 'e61bbc68339c236b', J1: 'e9bf8565ffe768e8', SW9: '17d7bff6638d02ef', SW1: 'b5b396a31c3b8966', Q3: '9a973dfd35acabb3', R21: '0aecfecd2ee489ed', C29: '8c7d92822026acd7', J5: '17fb3e15d1b409fa' };
await step('geomsProj', async () => { const o = {}; for (const k in FP) o[k] = await geom(FP[k]); return o; });
await step('geomsSys', async () => { const o = {}; for (const k of ['FPC', 'U1', 'J1', 'SW9']) o[k] = await geom(FP[k], '0819f05c4eef4c71ace90d822a990e87'); return o; });
await step('libs', async () => {
  const L = {};
  for (const [k, fn] of [['sys', 'getSystemLibraryUuid'], ['proj', 'getProjectLibraryUuid'], ['pers', 'getPersonalLibraryUuid']]) { try { L[k] = await eda.lib_LibrariesList[fn](); } catch (e) { L[k] = 'ERR' + e; } }
  return L;
});
return res;
