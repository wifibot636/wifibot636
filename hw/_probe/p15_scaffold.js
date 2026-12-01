const out = { err: [], pages: [] };
try {
  const info = await eda.dmt_Project.getCurrentProjectInfo();
  const p = (info && info.value !== undefined) ? info.value : info;
  await eda.dmt_Project.waitForReady(p.uuid, 20000);
  const schs = await eda.dmt_Schematic.getAllSchematicsInfo();
  const sl = (schs && schs.value !== undefined) ? schs.value : schs;
  const sch = sl[0];
  // delete experiment pages EXP1 / EXP2
  const pages0 = await eda.dmt_Schematic.getAllSchematicPagesInfo();
  const pl0 = (pages0 && pages0.value !== undefined) ? pages0.value : pages0;
  for (const pg of pl0) {
    if (pg.name === 'EXP1' || pg.name === 'EXP2' || pg.name === 'P14' || pg.name === 'P15') {
      try { await eda.dmt_Schematic.deleteSchematicPage(pg.uuid); out.err.push('deleted:' + pg.name); } catch (e) { out.err.push('delFail:' + pg.name + ':' + e); }
    }
  }
  for (const name of ['P1', 'P2', 'P3', 'P4']) {
    const r = await eda.dmt_Schematic.createSchematicPage(sch.uuid);
    const uuid = (r && r.value !== undefined) ? r.value : r;
    const pages = await eda.dmt_Schematic.getAllSchematicPagesInfo();
    const pl = (pages && pages.value !== undefined) ? pages.value : pages;
    const pg = pl[pl.length - 1];
    try { await eda.dmt_Schematic.modifySchematicPageName(pg.uuid, name); } catch (e) { out.err.push('rn:' + e); }
    try {
      await eda.dmt_Schematic.modifySchematicPageTitleBlock(true, {
        'Page Size': { type: 'select', value: 'A4' },
        'Version': { type: 'text', value: 'v0.4-draft' },
        'Title': { type: 'text', value: 'car-edc-hw-v1 schematic P15 ' + name },
        'Date': { type: 'text', value: '2026-11-30' },
      });
    } catch (e) { out.err.push('tb:' + name + ':' + e); }
    out.pages.push({ name: name, uuid: pg.uuid });
  }
  const pagesNow = await eda.dmt_Schematic.getAllSchematicPagesInfo();
  const pn = (pagesNow && pagesNow.value !== undefined) ? pagesNow.value : pagesNow;
  out.pagesNow = pn.map(x => x.name);
  out.save = await eda.dmt_Project.waitForReady(p.uuid, 20000);
} catch (e) { out.err.push('fatal:' + String(e)); }
return out;
