const lib = '0819f05c4eef4c71ace90d822a990e87';
const out = { hits: [] };
const qs = ['47uF 0805', '47uF 1206', '100uF 1206', 'CL21A476', 'CL31A107'];
for (const q of qs) {
  try {
    const r = await eda.lib_Device.search(q, lib);
    const v = r && (r.value !== undefined ? r.value : r);
    const list = Array.isArray(v) ? v : (v && v.items) || [];
    out.hits.push(q + ' -> ' + list.length);
    for (const it of list.slice(0, 6)) {
      out.hits.push('   ' + it.name + ' | ' + (it.supplierId || '') + ' | ' + JSON.stringify(it.footprint && it.footprint.displayTitle));
    }
  } catch (e) { out.hits.push(q + ' ERR ' + ((e && e.message) || e)); }
}
return out;
