const LIB = '0819f05c4eef4c71ace90d822a990e87';
const base = { projectId: eprj, schematicName: 'Schematic2', pageName: 'P1' };
const out = { queries: {}, props: null, placed: null, err: null };
const list = args.qs || [];
const norm = (it) => ({ n: it.name, u: it.uuid, c: it.supplierId, fp: (it.footprint && it.footprint.displayTitle) || it.footprintName, sym: (it.symbol && it.symbol.displayTitle) || it.symbolName, m: it.manufacturer });
for (const q of list) {
  try {
    const r = await eda.lib_Device.search(q, LIB, undefined, undefined, 1, 4);
    const items = (r && r.value && r.value.items) || (r && r.items) || r || [];
    out.queries[q] = (Array.isArray(items) ? items : []).slice(0, 3).map(norm);
  } catch (e) { out.queries[q] = 'ERR ' + (e && e.message || e); }
}
try {
  const d = await eda.sch_SourcePrimitiveComponent.get(Object.assign({}, base, { designator: 'U1' }));
  const v = d.value || d;
  out.props = { keys: Object.keys(v.properties || {}), properties: v.properties };
} catch (e) { out.err = String(e); }
return out;
