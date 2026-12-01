const sleep = ms => new Promise(r => setTimeout(r, ms));
const out = {};
const pageUuid = '9915079242c97731';
try {
  const before = await eda.dmt_Schematic.getSchematicPageInfo(pageUuid);
  const b = before.value !== undefined ? before.value : before;
  out.beforeKeys = Object.keys((b && b.titleBlockData) || {});
  out.beforeSizes = out.beforeKeys.map(k => [k, b.titleBlockData[k] && b.titleBlockData[k].value]);
  const r = await eda.dmt_Schematic.modifySchematicPageTitleBlock(true, { 'Page Size': { showTitle: true, showValue: true, value: 'A3' } });
  out.modified = r && (r.value !== undefined ? r.value : r);
  await sleep(1500);
  const after = await eda.dmt_Schematic.getSchematicPageInfo(pageUuid);
  const a = after.value !== undefined ? after.value : after;
  out.afterSizes = Object.keys((a && a.titleBlockData) || {}).map(k => [k, a.titleBlockData[k] && a.titleBlockData[k].value]);
} catch (e) { out.err = (e && e.message) || String(e); }
return out;
