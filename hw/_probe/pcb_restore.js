const MM = 39.3701;
const RESTORE = { U3: [-20, 9], U6: [-20, 5.5], Q2: [-13, 8] };
const out = { steps: [] };
const pcb = (await eda.dmt_Pcb.getAllPcbsInfo())[0];
const tab = await eda.dmt_EditorControl.openDocument(pcb.uuid);
const tabId = tab.tabId || tab;
await eda.dmt_EditorControl.activateDocument(tabId);
await eda.dmt_EditorControl.waitForDocumentReady(tabId, 60000);
const all = await eda.pcb_PrimitiveComponent.getAll() || [];
for (const c of all) {
  const d = c.getState_Designator();
  if (RESTORE[d]) {
    await eda.pcb_PrimitiveComponent.modify(c, { x: RESTORE[d][0] * MM, y: RESTORE[d][1] * MM });
    out.steps.push(d + ' -> ' + RESTORE[d].join(','));
  }
}
out.save = await eda.pcb_Document.save();
return out;
