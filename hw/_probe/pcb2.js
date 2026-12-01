const out = { steps: [], err: [], counts: [] };
const PCB = '0e47198e43ae9b4b';
const SCH = '663dc2865143a1e5';
try {
  const tab = await eda.dmt_EditorControl.openDocument(PCB);
  const tabId = tab.value !== undefined ? tab.value : tab;
  const act = await eda.dmt_EditorControl.activateDocument(tabId);
  out.steps.push('activate=' + JSON.stringify(act && (act.value !== undefined ? act.value : act)));
  const ready = await eda.dmt_EditorControl.waitForDocumentReady(tabId, 60000);
  out.steps.push('ready=' + JSON.stringify(ready && (ready.value !== undefined ? ready.value : ready)));
  await new Promise(r => setTimeout(r, 1500));
  try { const imp = await eda.pcb_Document.importChanges(); out.steps.push('imp1=' + JSON.stringify(imp && (imp.value !== undefined ? imp.value : imp))); } catch (e) { out.err.push('imp1:' + ((e && e.message) || e)); }
  await new Promise(r => setTimeout(r, 2500));
  try { const imp2 = await eda.pcb_Document.importChanges(SCH, true); out.steps.push('imp2=' + JSON.stringify(imp2 && (imp2.value !== undefined ? imp2.value : imp2))); } catch (e) { out.err.push('imp2:' + ((e && e.message) || e)); }
  for (let i = 0; i < 6; i++) {
    await new Promise(r => setTimeout(r, 1500));
    try {
      const ids = await eda.pcb_PrimitiveComponent.getAll();
      const iv = ids && (ids.value !== undefined ? ids.value : ids);
      const list = Array.isArray(iv) ? iv : [];
      out.counts.push(list.length);
      if (list.length && !out.comps) {
        out.comps = list.map(c => { try { return [c.getState_Designator(), Math.round(c.getState_X()), Math.round(c.getState_Y()), c.getState_Layer()].join('|'); } catch (e) { return 'ERR'; } });
      }
    } catch (e) { out.err.push('getAll:' + ((e && e.message) || e)); }
  }
} catch (e) { out.err.push('openpcb:' + ((e && e.message) || e)); }
return out;
