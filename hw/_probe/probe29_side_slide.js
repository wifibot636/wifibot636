const LIB = '0819f05c4eef4c71ace90d822a990e87';
const ids = ['C319026', 'C223850', 'C15127', 'C92661', 'C502343'];
const out = { devs: [], err: [] };
const KEY = (p, k) => (p && p[k] != null) ? p[k] : null;
const mm = (v) => (v == null) ? null : Math.round(v * 25.4 / 1000 * 100) / 100; // mil -> mm

let devs = [];
try { devs = await eda.lib_Device.getByLcscIds(ids, LIB); } catch (e) { out.err.push('get:' + e.message); }
for (const d of (devs || [])) {
  const p = d.otherProperty || {};
  const rec = {
    lcsc: d.supplierId, name: d.name, desc: d.description,
    fp: d.footprintName, fpUuid: d.footprintUuid, symUuid: d.symbolUuid,
    H: KEY(p, 'Switch Height'), cur: KEY(p, 'Current Rating'), L: KEY(p, 'Switch Length'), W: KEY(p, 'Switch Width'),
    life: KEY(p, 'Life'), travel: p['Travel Length'] || p['Switch Travel'] || null, mounts: KEY(p, 'Mounting Type'),
    props: Object.keys(p).filter(k => k !== 'Datasheet').slice(0, 40)
  };
  if (d.footprintUuid) {
    try {
      const g = await eda.lib_Footprint.getGeometry(d.footprintUuid, LIB);
      if (g) {
        rec.body = { x0: mm(g.bodyBBox.minX), y0: mm(g.bodyBBox.minY), x1: mm(g.bodyBBox.maxX), y1: mm(g.bodyBBox.maxY) };
        rec.pads = (g.pads || []).map(pd => ({ n: pd.number || pd.padNumber, x: mm(pd.x), y: mm(pd.y) }));
      } else rec.body = 'null-geometry';
    } catch (e) { rec.body = 'ERR:' + e.message; }
  }
  out.devs.push(rec);
}
return out;
