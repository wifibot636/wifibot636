const LIB = '0819f05c4eef4c71ace90d822a990e87';
const FP = 'a6cb50c41e3346558a408351bf668a71';
const g0 = await eda.lib_Footprint.getGeometry(FP, LIB);
const g = (g0 && g0.value) ? g0.value : g0;
const M = 39.3701;
const r = (v) => +(v / M).toFixed(2);
const out = { bodyBBox: g.bodyBBox, fullBBox: g.fullBBox, padN: (g.pads||[]).length, pads: (g.pads || []).map(p => ({
  n: p.padNumber || p.number, x: r(p.x||0), y: r(p.y||0), w: r(p.width||0), h: r(p.height||0),
  rot: p.rotation, shape: p.shape || p.padShape || null, type: p.type || null, hole: p.holeSize || p.holeDiameter || null
})) };
return JSON.stringify(out);
