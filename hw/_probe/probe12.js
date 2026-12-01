const LIB = '0819f05c4eef4c71ace90d822a990e87';
const out = { search: {}, lcsc: {}, err: [] };
const pick = r => {
  const v = r && r.value !== undefined ? r.value : r;
  const a = Array.isArray(v) ? v : (v && v.items) || [];
  return a.map(x => ({ name: x.name, uuid: x.uuid, lcsc: x.supplierId, sym: x.symbolName, fp: x.footprintName, fpUuid: x.footprintUuid, symUuid: x.symbolUuid })).slice(0, 4);
};
const terms = ['SIQ-02FVS3-360', 'SIQ-02FVS3', 'SIQ02', 'DM1-3P', 'MT-0-123', 'LM66100', 'AO3401', 'PW8205A', 'DW01A', 'FS8205A', 'USBLC6-2SC6', 'SS14', 'TP4056'];
for (const t of terms) {
  try { out.search[t] = pick(await eda.lib_Device.search(t, LIB)); } catch (e) { out.search[t] = 'ERR ' + ((e && e.message) || e); }
  await new Promise(r => setTimeout(r, 350));
}
const ids = ['C25168851', 'C382139', 'C53058726', 'C18164398', 'C2830320', 'C7519', 'C325545', 'C2943878'];
for (const id of ids) {
  try { out.lcsc[id] = pick(await eda.lib_Device.getByLcscIds([id], LIB)); } catch (e) { out.lcsc[id] = 'ERR ' + ((e && e.message) || e); }
  await new Promise(r => setTimeout(r, 350));
}
return out;
