const SRC = [-1003.938, -688.977, "L", 1003.938, -688.977, "L", 1003.938, -688.977, "L", 1016.255, -688.007, "L", 1028.27, -685.123, "L", 1039.685, -680.395, "L", 1050.22, -673.939, "L", 1059.615, -665.914, "L", 1067.64, -656.519, "L", 1074.096, -645.984, "L", 1078.824, -634.569, "L", 1081.708, -622.554, "L", 1082.678, -610.237, "L", 1082.678, 610.237, "L", 1082.678, 610.237, "L", 1081.708, 622.554, "L", 1078.824, 634.569, "L", 1074.096, 645.984, "L", 1067.64, 656.519, "L", 1059.615, 665.914, "L", 1050.22, 673.939, "L", 1039.685, 680.395, "L", 1028.27, 685.123, "L", 1016.255, 688.007, "L", 1003.938, 688.977, "L", -1003.938, 688.977, "L", -1003.938, 688.977, "L", -1016.255, 688.007, "L", -1028.27, 685.123, "L", -1039.685, 680.395, "L", -1050.22, 673.939, "L", -1059.615, 665.914, "L", -1067.64, 656.519, "L", -1074.096, 645.984, "L", -1078.824, 634.569, "L", -1081.708, 622.554, "L", -1082.678, 610.237, "L", -1082.678, -610.237, "L", -1082.678, -610.237, "L", -1081.708, -622.554, "L", -1078.824, -634.569, "L", -1074.096, -645.984, "L", -1067.64, -656.519, "L", -1059.615, -665.914, "L", -1050.22, -673.939, "L", -1039.685, -680.395, "L", -1028.27, -685.123, "L", -1016.255, -688.007, "L", -1003.938, -688.977, "L", -1003.938, -688.977];
const out = { steps: [], errs: [] };
try {
  const pcb = (await eda.dmt_Pcb.getAllPcbsInfo())[0];
  const tab = await eda.dmt_EditorControl.openDocument(pcb.uuid);
  const tabId = tab.tabId || tab;
  await eda.dmt_EditorControl.activateDocument(tabId);
  await eda.dmt_EditorControl.waitForDocumentReady(tabId, 60000);
  const poly = eda.pcb_MathPolygon.createPolygon(SRC);
  out.steps.push(['polygon', poly ? 'ok' : 'undefined', poly ? poly.getSource().length : 0]);
  if (poly) {
    try {
      const pl = await eda.pcb_PrimitivePolyline.create('', 11, poly, 6, false);
      out.steps.push(['polyline', pl ? pl.getState_PrimitiveId() : null]);
    } catch (e) { out.errs.push('polyline:' + e); }
  }
  out.save = await eda.pcb_Document.save();
  const all = await eda.pcb_PrimitiveComponent.getAll() || [];
  out.componentCount = all.length;
} catch (e) { out.fatal = String(e); }
return out;
