const MM = 39.3701;
const res = {};
async function step(n, f) { try { res[n] = await f(); } catch (e) { res[n] = 'ERR:' + (e && e.message ? e.message : String(e)); } }
const mm = v => +(v / MM).toFixed(3);
const r2d = 180 / Math.PI;
function bboxOf(g) {
  if (!g || !g.bodyBBox) return null;
  const mmv = mm;
  return { x0: mmv(g.bodyBBox.minX), y0: mmv(g.bodyBBox.minY), x1: mmv(g.bodyBBox.maxX), y1: mmv(g.bodyBBox.maxY) };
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
  const projLib = await eda.lib_LibrariesList.getProjectLibraryUuid();
  const sysLib = await eda.lib_LibrariesList.getSystemLibraryUuid();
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
    let bb = null, h = null;
    if (!(fp in cache)) {
      let g = null;
      try { g = await eda.lib_Footprint.getGeometry(fp, projLib); } catch (e) { g = null; }
      if (!g) { try { g = await eda.lib_Footprint.getGeometry(fp, sysLib); } catch (e) { g = null; } }
      cache[fp] = { ok: !!g, body: bboxOf(g), model: g && g.model3DBBox ? { x0: mm(g.model3DBBox.minX), y0: mm(g.model3DBBox.minY), z0: mm(g.model3DBBox.minZ), x1: mm(g.model3DBBox.maxX), y1: mm(g.model3DBBox.maxY), z1: mm(g.model3DBBox.maxZ) } : null };
    }
    const ent = cache[fp];
    bb = ent.body; h = ent.model;
    const row = { d, fp, layer, rot, ax: +mm(ax).toFixed(3), by: +mm(ay).toFixed(3), geo: ent.ok };
    if (bb) row.bb = boardBBox(mm(ax), mm(ay), rot, isBottom, bb);
    if (h) row.mz = h;
    rows.push(row);
  }
  return { projLib, sysLib, n: comps.length, rows, cache };
});
return res;
