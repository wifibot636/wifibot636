const LIB = '0819f05c4eef4c71ace90d822a990e87';
const out = { sym: [], err: [] };
const mm = v => (v == null) ? null : Math.round(v * 25.4 / 1000 * 1000) / 1000;
const targets = [
  { name: 'SW1_new', lcsc: 'C92661', sym: '9a28107ff1714c81b7c2aed923fdb07b' },
  { name: 'Q2_pmos', lcsc: 'C15127', sym: '9efd8e56ba804afe99bfdfdb95cc4bad' },
];
for (const t of targets) {
  const rec = { name: t.name, lcsc: t.lcsc, pins: [] };
  try {
    const g = await eda.lib_Symbol.getGeometry(t.sym, LIB);
    if (!g) { rec.err = 'null-geometry'; }
    else {
      rec.bbox = g.bodyBBox ? { x0: mm(g.bodyBBox.minX), y0: mm(g.bodyBBox.minY), x1: mm(g.bodyBBox.maxX), y1: mm(g.bodyBBox.maxY) } : null;
      for (const p of (g.pins || [])) rec.pins.push({ n: p.pinNumber, nm: p.pinName, x: mm(p.x), y: mm(p.y), side: p.side, dir: p.direction });
    }
  } catch (e) { rec.err = e.message; }
  out.sym.push(rec);
}
return out;
