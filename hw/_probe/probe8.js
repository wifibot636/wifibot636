const LIB = '0819f05c4eef4c71ace90d822a990e87';
const sleep = ms => new Promise(r => setTimeout(r, ms));
const out = { err: [], hits: {} };
await sleep(3000);
try {
  const cur = await eda.dmt_Project.getCurrentProjectInfo();
  const cv = cur.value !== undefined ? cur.value : cur;
  out.project = cv && cv.uuid;
  const qs = ['2.4k', '2.4K 0402', 'B5819W', 'SS14', 'BAT54', 'SS34'];
  for (const q of qs) {
    try {
      const r = await eda.lib_Device.search(q, LIB);
      const rv = r.value !== undefined ? r.value : r;
      const items = Array.isArray(rv) ? rv : (rv && (rv.items || rv.list)) || [];
      out.hits[q] = items.slice(0, 8).map(x => ({
        name: x.name, uuid: x.uuid, lcsc: x.supplierId,
        fp: (x.footprint && (x.footprint.displayTitle || x.footprintName)) || '',
        cls: x.classification
      }));
    } catch (e) { out.err.push('search ' + q + ': ' + ((e && e.message) || e)); }
  }
} catch (e) { out.err.push('main: ' + ((e && e.message) || e)); }
return out;
