const LIB = '0819f05c4eef4c71ace90d822a990e87';
const ids = ['C502335', 'C431540', 'C502343'];
const out = { devs: [], err: [] };
const mm = v => (v == null) ? null : Math.round(v * 25.4 / 1000 * 1000) / 1000;
const KEY = (p, k) => (p && p[k] != null) ? p[k] : null;
let devs = [];
try { devs = await eda.lib_Device.getByLcscIds(ids, LIB); } catch (e) { out.err.push('get:' + e.message); }
for (const d of (devs || [])) {
  const p = d.otherProperty || {};
  const rec = {
    lcsc: d.supplierId, name: d.name, desc: d.description, mfr: d.manufacturer,
    H: KEY(p, 'Switch Height'), cur: KEY(p, 'Current Rating'), mounts: KEY(p, 'Mounting Type'), life: KEY(p, 'Life'),
    fpUuid: d.footprintUuid, symUuid: d.symbolUuid, fp: d.footprintName
  };
  if (d.footprintUuid) {
    try {
      const g = await eda.lib_Footprint.getGeometry(d.footprintUuid, LIB);
      if (g) {
        rec.body = { x0: mm(g.bodyBBox.minX), y0: mm(g.bodyBBox.minY), x1: mm(g.bodyBBox.maxX), y1: mm(g.bodyBBox.maxY) };
        rec.pads = (g.pads || []).map(pd => ({ n: pd.number || pd.padNumber, x: mm(pd.x), y: mm(pd.y), w: mm(pd.width || pd.w), h: mm(pd.height || pd.h) }));
      } else rec.body = 'null';
    } catch (e) { rec.body = 'ERR'; }
  }
  if (d.symbolUuid) {
    try {
      const s = await eda.lib_Symbol.getGeometry(d.symbolUuid, LIB);
      rec.sym = s ? (s.pins || []).map(pn => ({ n: pn.pinNumber, nm: pn.pinName, x: mm(pn.x), y: mm(pn.y), side: pn.side })) : 'null';
    } catch (e) { rec.sym = 'ERR'; }
  }
  out.devs.push(rec);
}
return out;
