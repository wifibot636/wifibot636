const res = { ok: true, items: [] };
try {
  const pcb = await eda.dmt_EditorControl.openDocument('d35ae42e90f8c146');
  await eda.dmt_EditorControl.activateDocument(pcb.value !== undefined ? pcb.value : pcb);
  await eda.dmt_EditorControl.waitForDocumentReady(pcb.value !== undefined ? pcb.value : pcb, 30000);
  const all = await eda.pcb_PrimitiveComponent.getAll();
  const arr = (all.value !== undefined ? all.value : all) || [];
  const out = [];
  for (const c of arr) {
    const x = c.getState_X ? c.getState_X() : 0, y = c.getState_Y ? c.getState_Y() : 0;
    const d = c.getState_Designator ? c.getState_Designator() : '';
    const layer = c.getState_Layer ? c.getState_Layer() : '';
    // board mm: mil/39.3701
    const mmx = x / 39.3701, mmy = y / 39.3701;
    if (mmx > 16 && mmy > -8 && mmy < 15) out.push([d, Math.round(mmx * 100) / 100, Math.round(mmy * 100) / 100, layer, (() => { try { return c.getState_Rotation ? c.getState_Rotation() : ''; } catch (e) { return ''; } })()]);
  }
  res.items = out;
  res.count = arr.length;
} catch (e) { res.err = String(e); }
return res;
