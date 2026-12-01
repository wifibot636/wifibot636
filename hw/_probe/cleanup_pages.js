const keep = 'c66fcd68f589fd39';
const pl = await eda.dmt_Schematic.getAllSchematicPagesInfo();
const plv = pl.value !== undefined ? pl.value : pl;
const arr = Array.isArray(plv) ? plv : (plv && plv.items) || [];
const out = { before: arr.map(x => [x.uuid, x.name]), deleted: [] };
for (const it of arr) {
  if (it.uuid === keep) continue;
  try { await eda.dmt_Schematic.deleteSchematicPage(it.uuid); out.deleted.push(it.name); } catch (e) { out.err = out.err || []; out.err.push(String(e)); }
}
await new Promise(r => setTimeout(r, 1500));
const pl2 = await eda.dmt_Schematic.getAllSchematicPagesInfo();
const pl2v = pl2.value !== undefined ? pl2.value : pl2;
const arr2 = Array.isArray(pl2v) ? pl2v : (pl2v && pl2v.items) || [];
out.after = arr2.map(x => [x.uuid, x.name]);
return out;
