const BOTTOM = ['J2', 'J4', 'J5'];
const out = { steps: [] };
const pcb = (await eda.dmt_Pcb.getAllPcbsInfo())[0];
const tab = await eda.dmt_EditorControl.openDocument(pcb.uuid);
const tabId = tab.tabId || tab;
await eda.dmt_EditorControl.activateDocument(tabId);
await eda.dmt_EditorControl.waitForDocumentReady(tabId, 60000);
const all = await eda.pcb_PrimitiveComponent.getAll() || [];
for (const c of all) {
  const d = c.getState_Designator();
  if (BOTTOM.indexOf(d) >= 0) {
    await eda.pcb_PrimitiveComponent.modify(c, { layer: 2 });
  }
}
await new Promise(r => setTimeout(r, 1500));
const all2 = await eda.pcb_PrimitiveComponent.getAll() || [];
const byLayer = {};
all2.forEach(c => { const L = c.getState_Layer(); byLayer[L] = (byLayer[L] || 0) + 1; });
out.byLayer = byLayer;
out.bottom = all2.filter(c => c.getState_Layer() === 2).map(c => [c.getState_Designator(), c.getState_Rotation ? c.getState_Rotation() : null]);
out.save = await eda.pcb_Document.save();
return out;
