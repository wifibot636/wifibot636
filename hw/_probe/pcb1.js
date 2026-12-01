const out = { steps: [], err: [] };
try {
  const pcbs = await eda.dmt_Pcb.getAllPcbsInfo();
  out.steps.push('pcbs=' + JSON.stringify(pcbs).slice(0, 500));
  const boards = await eda.dmt_Board.getAllBoardsInfo();
  out.steps.push('boards=' + JSON.stringify(boards).slice(0, 800));
} catch (e) { out.err.push('info:' + ((e && e.message) || e)); }
let pcbUuid = null;
try {
  const pcbs = await eda.dmt_Pcb.getAllPcbsInfo();
  const pv = pcbs.value !== undefined ? pcbs.value : pcbs;
  const arr = Array.isArray(pv) ? pv : (pv && pv.items) || [];
  if (arr.length) pcbUuid = arr[0].uuid;
} catch (e) { out.err.push('pcbUuid:' + ((e && e.message) || e)); }
out.pcbUuid = pcbUuid;
if (pcbUuid) {
  try {
    const tab = await eda.dmt_EditorControl.openDocument(pcbUuid);
    const tabId = tab.value !== undefined ? tab.value : tab;
    out.steps.push('tab=' + JSON.stringify(tabId).slice(0, 120));
    const ready = await eda.dmt_EditorControl.waitForDocumentReady(tabId, 60000);
    out.steps.push('ready=' + JSON.stringify(ready && (ready.value !== undefined ? ready.value : ready)));
    await new Promise(r => setTimeout(r, 1200));
    try {
      const imp = await eda.pcb_Document.importChanges();
      out.imported = imp && (imp.value !== undefined ? imp.value : imp);
    } catch (e) { out.err.push('import:' + ((e && e.message) || e)); }
    await new Promise(r => setTimeout(r, 2000));
    try {
      const ids = await eda.pcb_PrimitiveComponent.getAll();
      const iv = ids && (ids.value !== undefined ? ids.value : ids);
      const list = Array.isArray(iv) ? iv : [];
      out.compCount = list.length;
      out.comps = list.slice(0, 70).map(c => {
        try { return c.getState_Designator ? [c.getState_Designator(), c.getState_X(), c.getState_Y(), c.getState_Layer && c.getState_Layer()].join('|') : JSON.stringify(c).slice(0, 80); } catch (e) { return 'ERR'; }
      });
    } catch (e) { out.err.push('getAll:' + ((e && e.message) || e)); }
  } catch (e) { out.err.push('openpcb:' + ((e && e.message) || e)); }
}
return out;
