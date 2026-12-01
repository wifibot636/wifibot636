const MM = 39.3701;
const res = {};
async function step(n, f) { try { res[n] = await f(); } catch (e) { res[n] = 'ERR:' + (e && e.message ? e.message : String(e)); } }
const mm = v => +(v / MM).toFixed(3);
function bboxOf(g) {
  if (!g || !g.bodyBBox) return null;
  return { x0: mm(g.bodyBBox.minX), y0: mm(g.bodyBBox.minY), x1: mm(g.bodyBBox.maxX), y1: mm(g.bodyBBox.maxY) };
}
function xform(ax, ay, r, isBottom, lx, ly) {
  const c = Math.cos(r * Math.PI / 180), s = Math.sin(r * Math.PI / 180);
  const y = isBottom ? -ly : ly;
  return [ax + lx * c - y * s, ay + lx * s + y * c];
}
function boardBBox(ax, ay, r, isBottom, bb) {
  const pts = [];
  for (const lx of [bb.x0, bb.x1]) for (const ly of [bb.y0, bb.y1]) pts.push(xform(ax, ay, r, isBottom, lx, ly));
  const xs = pts.map(p => p[0]), ys = pts.map(p => p[1]);
  return { x0: +Math.min(...xs).toFixed(3), x1: +Math.max(...xs).toFixed(3), y0: +Math.min(...ys).toFixed(3), y1: +Math.max(...ys).toFixed(3) };
}
await step('main', async () => {
  const comps = await eda.pcb_PrimitiveComponent.getAll();
  const cache = {};
  const rows = [];
  for (const c of comps) {
    const d = c.getState_Designator();
    const fp = c.getState_Footprint();
    const layer = c.getState_Layer();
    const rot = c.getState_Rotation();
    const ax = c.getState_X(), ay = c.getState_Y();
    const isBottom = layer === 2;
    const key = (fp && fp.name) + '@' + (fp && fp.uuid);
    let ent = cache[key];
    if (!ent) {
      let g = null;
      try { g = await eda.lib_Footprint.getGeometry(fp.uuid, 'project'); } catch (e) { g = null; }
      if (!g || !g.bodyBBox) { try { const g2 = await eda.lib_Footprint.getGeometry(fp.uuid, '0819f05c4eef4c71ace90d822a990e87'); if (g2 && g2.bodyBBox) g = g2; } catch (e) { } }
      ent = {
        ok: !!(g && g.bodyBBox), body: bboxOf(g),
        full: g && g.fullBBox ? { x0: mm(g.fullBBox.minX), y0: mm(g.fullBBox.minY), x1: mm(g.fullBBox.maxX), y1: mm(g.fullBBox.maxY) } : null,
        model: g && g.model3DBBox ? { x0: mm(g.model3DBBox.minX), y0: mm(g.model3DBBox.minY), z0: mm(g.model3DBBox.minZ), x1: mm(g.model3DBBox.maxX), y1: mm(g.model3DBBox.maxY), z1: mm(g.model3DBBox.maxZ) } : null,
        npads: g && g.pads ? g.pads.length : 0
      };
      cache[key] = ent;
    }
    const row = { d, name: fp && fp.name, fp: fp && fp.uuid, layer, rot, ax: +mm(ax).toFixed(3), by: +mm(ay).toFixed(3), geo: ent.ok, npads: ent.npads };
    if (ent.body) row.bb = boardBBox(mm(ax), mm(ay), rot, isBottom, ent.body);
    if (ent.full) row.fb = boardBBox(mm(ax), mm(ay), rot, isBottom, ent.full);
    if (ent.model) row.mz = ent.model;
    rows.push(row);
  }
  return { n: comps.length, rows, cache };
});
return res;
