const out = { steps: [] };
const log = (k, v) => { out.steps.push([k, v]); };
try {
  const pi = await eda.dmt_Project.getCurrentProjectInfo();
  out.project = pi && pi.uuid;
  const rdy = await eda.dmt_Project.waitForReady(pi && pi.uuid, 20000);
  log('projectReady', rdy);
  const pcbs = await eda.dmt_Pcb.getAllPcbsInfo();
  out.pcbs = (pcbs || []).map(p => ({ uuid: p.uuid, name: p.name }));
  const pcb = out.pcbs[0];
  if (!pcb) return out;
  const tab = await eda.dmt_EditorControl.openDocument(pcb.uuid);
  out.tab = tab;
  const tabId = (tab && tab.tabId) || tab;
  out.tabId = tabId;
  const ready = await eda.dmt_EditorControl.waitForDocumentReady(tabId, 60000);
  log('docReady', ready);
  let before = null;
  try { const a = await eda.pcb_PrimitiveComponent.getAll(); before = a ? a.length : null; } catch (e) { log('getAllBefore', String(e)); }
  log('countBefore', before);
  try { out.import = await eda.pcb_Document.importChanges(); } catch (e) { out.importErr = String(e); }
  const counts = [];
  for (let i = 0; i < 10; i++) {
    await new Promise(r => setTimeout(r, 1200));
    let n = null;
    try { const a = await eda.pcb_PrimitiveComponent.getAll(); n = a ? a.length : null; } catch (e) { n = 'ERR:' + e; }
    counts.push(n);
    if (typeof n === 'number' && n > 0) break;
  }
  out.counts = counts;
  try { out.save = await eda.pcb_Document.save(); } catch (e) { out.saveErr = String(e); }
  let after = null;
  try { const a = await eda.pcb_PrimitiveComponent.getAll(); after = a ? a.length : null; } catch (e) {}
  log('countAfter', after);
  out.done = true;
} catch (e) {
  out.fatal = String(e);
}
return out;
