const sleep = ms => new Promise(r => setTimeout(r, ms));
const out = { tries: 0 };
let info = null;
for (let i = 0; i < 30; i++) {
  out.tries = i;
  try {
    const r = await eda.dmt_Project.getCurrentProjectInfo();
    info = r && (r.value !== undefined ? r.value : r);
  } catch (e) { out.err = String((e && e.message) || e); }
  if (info && info.uuid) break;
  await sleep(1000);
}
if (info && info.uuid) {
  try { out.ready = await eda.dmt_Project.waitForReady(info.uuid, 60000); } catch (e) { out.readyErr = String((e && e.message) || e); }
  const pgs = await eda.dmt_Schematic.getAllSchematicPagesInfo();
  out.pages = pgs && (pgs.value !== undefined ? pgs.value : pgs);
}
out.info = info;
return out;
