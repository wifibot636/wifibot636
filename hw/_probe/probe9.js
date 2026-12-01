const LIB = '0819f05c4eef4c71ace90d822a990e87';
const sleep = ms => new Promise(r => setTimeout(r, ms));
const out = { err: [], dev: {} };
try {
  const cur = await eda.dmt_Project.getCurrentProjectInfo();
  const cv = cur.value !== undefined ? cur.value : cur;
  const P = cv && cv.uuid;
  const pl = await eda.dmt_Schematic.getAllSchematicPagesInfo();
  const plv = pl.value !== undefined ? pl.value : pl;
  const pla = Array.isArray(plv) ? plv : (plv && plv.items) || [];
  const page = pla[0];
  out.page = page && [page.uuid, page.name];
  const base = { projectId: P, schematicName: 'Schematic1', pageName: page.name };
  for (const name of ['B5819W', 'RMC04022.4K1%N']) {
    try {
      const add = await eda.sch_SourcePrimitiveComponent.add(Object.assign({}, base, { libraryUuid: LIB, name, x: 700, y: 700 }));
      const v = add.value || add;
      if (!v || !v.primitiveId) { out.err.push('add fail ' + name + ' ' + JSON.stringify(add).slice(0, 200)); continue; }
      const g = await eda.sch_SourcePin.getGeometry(Object.assign({}, base, { primitiveId: v.primitiveId }));
      const gv = g.value !== undefined ? g.value : g;
      out.dev[name] = (gv || []).map(p => ({ num: p.pinNumber, name: p.pinName, side: p.side }));
      await eda.sch_SourcePrimitiveComponent.remove(Object.assign({}, base, { primitiveId: v.primitiveId }));
    } catch (e) { out.err.push(name + ': ' + ((e && e.message) || e)); }
  }
} catch (e) { out.err.push('main: ' + ((e && e.message) || e)); }
return out;
