const MM = 39.3701;
const res = {};
async function step(n, f) { try { res[n] = await f(); } catch (e) { res[n] = 'ERR:' + (e && e.message ? e.message : String(e)); } }
const mm = v => +(v / MM).toFixed(4);
const sleep = ms => new Promise(r => setTimeout(r, ms));
const pcb = (await eda.dmt_Pcb.getAllPcbsInfo())[0];
const tab = await eda.dmt_EditorControl.openDocument(pcb.uuid);
const tabId = (tab && tab.tabId) ? tab.tabId : tab;
try { await eda.dmt_EditorControl.activateDocument(tabId); } catch (e) { res.actErr = String(e); }
try { res.wait = await eda.dmt_EditorControl.waitForDocumentReady(tabId, 60000); } catch (e) { res.waitErr = String(e); }
await sleep(1200);

const geoCache = {};
async function geoOf(fp) {
  const k = fp.uuid;
  if (k in geoCache) return geoCache[k];
  let g = null;
  try { g = await eda.lib_Footprint.getGeometry(fp.uuid, 'project'); } catch (e) { }
  if (!g || !g.bodyBBox) { try { g = await eda.lib_Footprint.getGeometry(fp.uuid, '0819f05c4eef4c71ace90d822a990e87'); } catch (e) { } }
  const o = null;
  geoCache[k] = g ? {
    body: { x0: mm(g.bodyBBox.minX), y0: mm(g.bodyBBox.minY), x1: mm(g.bodyBBox.maxX), y1: mm(g.bodyBBox.maxY) },
    full: g.fullBBox ? { x0: mm(g.fullBBox.minX), y0: mm(g.fullBBox.minY), x1: mm(g.fullBBox.maxX), y1: mm(g.fullBBox.maxY) } : null,
    court: g.courtyardBBox ? { x0: mm(g.courtyardBBox.minX), y0: mm(g.courtyardBBox.minY), x1: mm(g.courtyardBBox.maxX), y1: mm(g.courtyardBBox.maxY) } : null,
    model: g.model3DBBox ? { z0: mm(g.model3DBBox.minZ), z1: mm(g.model3DBBox.maxZ) } : null,
    pads: (g.pads || []).map(p => ({ n: p.padNumber, t: p.type, x: mm(p.x), y: mm(p.y), w: mm(p.width), h: mm(p.height), r: p.rotation || 0, ly: p.layerIds }))
  } : null;
  return geoCache[k];
}

await step('comps', async () => {
  const comps = await eda.pcb_PrimitiveComponent.getAll();
  const out = [];
  for (const c of comps) {
    const fp = c.getState_Footprint();
    const g = await geoOf(fp);
    out.push({
      d: c.getState_Designator(), pid: c.getState_PrimitiveId(),
      x: mm(c.getState_X()), y: mm(c.getState_Y()), rot: c.getState_Rotation() || 0, layer: c.getState_Layer(),
      fp: { name: fp && fp.name, uuid: fp && fp.uuid, lib: fp && fp.libraryUuid },
      geo: g
    });
  }
  return out;
});
await step('pinsSample', async () => {
  const comps = await eda.pcb_PrimitiveComponent.getAll();
  const out = {};
  for (const c of comps) {
    const d = c.getState_Designator();
    if (!['FPC1', 'Q3', 'R21', 'C29', 'U3', 'JP2', 'J4'].includes(d)) continue;
    try {
      const pins = await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(c.getState_PrimitiveId());
      out[d] = (pins || []).map(p => ({ n: p.getState_PadNumber(), x: mm(p.getState_X()), y: mm(p.getState_Y()), r: p.getState_Rotation ? p.getState_Rotation() : null, layer: p.getState_Layer ? p.getState_Layer() : null }));
    } catch (e) { out[d] = 'ERR:' + e.message; }
  }
  return out;
});
await step('padsAll', async () => {
  const a = await eda.pcb_PrimitivePad.getAll();
  return { n: a.length, holes: a.filter(p => p.getState_Hole && p.getState_Hole()).map(p => ({ n: p.getState_PadNumber(), x: mm(p.getState_X()), y: mm(p.getState_Y()), hole: p.getState_Hole(), met: p.getState_Metallization ? p.getState_Metallization() : null })) };
});
await step('polys', async () => {
  const a = await eda.pcb_PrimitivePolyline.getAll();
  return a.map(p => ({ layer: p.getState_Layer(), id: p.getState_PrimitiveId(), pts: (p.getState_Polygon() || []).length }));
});
await step('rat', async () => { const r = await eda.pcb_Document.getRatlines({}); return { total: r && r.total, n: (r && r.items || []).length }; });
await step('ruleCfg', async () => JSON.stringify(await eda.pcb_Drc.getCurrentRuleConfiguration()).slice(0, 200));
return res;
