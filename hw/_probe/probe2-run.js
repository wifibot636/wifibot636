const LIB = '0819f05c4eef4c71ace90d822a990e87';
const base = { projectId: 4bc1227258b0b072be0a03b0cf6d9939ff22a37126bf5765a2d8c971d02932ed, schematicName: 'Schematic2', pageName: 'P1' };
const out = { queries: {}, props: null, placed: null, err: null };
const list = ['2.54-8P','XH1.25-2P','6*6*5','RGB 0805','SS12D00','pogo 5P','25MHz 5032','20pF 0402','10k 0402','330R 0402','1k 0402','5.1k 0402','100k 0402','2.4k 0402','100nF 0402','1uF 0402','10uF 0603','4.7uF 0603','LED 0805 red','LED 0805 green','1.27-5P','JST 1.25'];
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

