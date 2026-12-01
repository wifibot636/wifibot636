const MM = 39.3701, LIB = '0819f05c4eef4c71ace90d822a990e87';
const res = {};
async function step(n, f) { try { res[n] = await f(); } catch (e) { res[n] = 'ERR:' + (e && e.message ? e.message : String(e)); } }
async function geom(uuid) {
  try {
    const g = await eda.lib_Footprint.getGeometry(uuid, LIB);
    if (!g) return 'null';
    const mm = v => +(v / MM).toFixed(3);
    return {
      body: { x0: mm(g.bodyBBox.minX), y0: mm(g.bodyBBox.minY), x1: mm(g.bodyBBox.maxX), y1: mm(g.bodyBBox.maxY) },
      full: { x0: mm(g.fullBBox.minX), y0: mm(g.fullBBox.minY), x1: mm(g.fullBBox.maxX), y1: mm(g.fullBBox.maxY) },
      court: g.courtyardBBox ? { x0: mm(g.courtyardBBox.minX), y0: mm(g.courtyardBBox.minY), x1: mm(g.courtyardBBox.maxX), y1: mm(g.courtyardBBox.maxY) } : null,
      pads: g.pads.map(p => ({ n: p.padNumber, t: p.type, pl: p.plated, x: mm(p.x), y: mm(p.y), w: mm(p.width), h: mm(p.height), r: p.rotation, ly: p.layerIds }))
    };
  } catch (e) { return 'ERR:' + String(e); }
}
const FP = { FPC_nl: '0513c6fd52991000', FPC_web: '8e5d3687436f4a56b1967938cb4fdbb4', U1: 'e61bbc68339c236b', J1: 'e9bf8565ffe768e8', SW9: '17d7bff6638d02ef', SW1: 'b5b396a31c3b8966', Q3: '9a973dfd35acabb3', R21: '0aecfecd2ee489ed', C29: '8c7d92822026acd7' };
await step('geoms', async () => {
  const o = {};
  for (const k in FP) { o[k] = await geom(FP[k]); }
  return o;
});
await step('absPads', async () => {
  const a = await eda.pcb_PrimitiveComponent.getAll();
  const o = {};
  for (const want of ['U1', 'J1', 'SW9', 'SW8', 'SW1', 'J5']) {
    const c = a.find(x => x.getState_Designator() === want);
    if (!c) { o[want] = 'missing'; continue; }
    const pins = await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(c.getState_PrimitiveId());
    o[want] = { comp: { x: +(c.getState_X() / MM).toFixed(3), y: +(c.getState_Y() / MM).toFixed(3), rot: c.getState_Rotation(), layer: c.getState_Layer() }, pads: pins.map(p => ({ n: p.getState_PadNumber(), x: +(p.getState_X() / MM).toFixed(3), y: +(p.getState_Y() / MM).toFixed(3), r: p.getState_Rotation ? p.getState_Rotation() : 0 })) };
  }
  return o;
});
return res;
