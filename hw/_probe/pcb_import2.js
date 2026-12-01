const out = { steps: [] };
const log = (k, v) => out.steps.push([k, v]);
try {
  const pi = await eda.dmt_Project.getCurrentProjectInfo();
  out.project = pi.uuid;
  const schematics = await eda.dmt_Schematic.getAllSchematicsInfo();
  out.schematics = (schematics || []).map(s => ({ uuid: s.uuid, name: s.name }));
  const pcb = (await eda.dmt_Pcb.getAllPcbsInfo())[0];
  out.pcb = { uuid: pcb.uuid, name: pcb.name };
  const tab = await eda.dmt_EditorControl.openDocument(pcb.uuid);
  const tabId = tab.tabId || tab;
  await eda.dmt_EditorControl.activateDocument(tabId);
  await eda.dmt_EditorControl.waitForDocumentReady(tabId, 60000);
  log('ready', true);

  // clear test component(s) left from previous probe
  let comps = await eda.pcb_PrimitiveComponent.getAll() || [];
  log('before', comps.length);
  if (comps.length) {
    const ids = comps.map(c => c.getState_PrimitiveId());
    try { log('deleted', await eda.pcb_PrimitiveComponent.delete(ids)); } catch (e) { log('delErr', String(e)); }
  }

  const schUuid = (schematics && schematics[0]) ? schematics[0].uuid : undefined;
  try { out.imported = await eda.pcb_Document.importChanges(schUuid, true); } catch (e) { out.importErr = String(e); }
  const counts = [];
  for (let i = 0; i < 15; i++) {
    await new Promise(r => setTimeout(r, 1500));
    let n = null;
    try { const a = await eda.pcb_PrimitiveComponent.getAll(); n = a ? a.length : null; comps = a || []; } catch (e) { n = 'ERR:' + e; }
    counts.push(n);
    if (typeof n === 'number' && n > 0) break;
  }
  out.counts = counts;
  out.designators = (comps || []).slice(0, 10).map(c => c.getState_Designator ? c.getState_Designator() : '?');
  try { out.save = await eda.pcb_Document.save(); } catch (e) { out.saveErr = String(e); }
  out.done = true;
} catch (e) { out.fatal = String(e); }
return out;
