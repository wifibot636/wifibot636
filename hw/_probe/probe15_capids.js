const lib = '0819f05c4eef4c71ace90d822a990e87';
const out = {};
for (const code of ['C15008', 'C377776', 'C52922']) {
  try {
    const r = await eda.lib_Device.getByLcscIds([code], lib);
    out[code] = r && (r.value !== undefined ? r.value : r);
  } catch (e) { out[code] = 'ERR ' + ((e && e.message) || e); }
}
return out;
