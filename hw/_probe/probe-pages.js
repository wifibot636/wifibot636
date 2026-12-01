const sleep = ms => new Promise(r => setTimeout(r, ms));
const SCH = '663dc2865143a1e5';
const out = {};
async function pages() {
  const p = await eda.dmt_Schematic.getAllSchematicPagesInfo();
  const v = p.value !== undefined ? p.value : p;
  const a = Array.isArray(v) ? v : (v && v.items) || [];
  return a.map(x => [x.uuid, x.name]);
}
out.p0 = await pages();
if (out.p0.length === 0) {
  const np = await eda.dmt_Schematic.createSchematicPage(SCH);
  out.created = typeof np === 'string' ? np : (np && (np.value !== undefined ? np.value : np));
  for (let i = 0; i < 12; i++) { await sleep(1000); const ps = await pages(); out['p' + (i + 1)] = ps; if (ps.length) break; }
}
out.pfinal = await pages();
return out;
