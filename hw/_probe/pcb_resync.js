const LIB = '0819f05c4eef4c71ace90d822a990e87';
const out = { steps: [] };
const pcb = (await eda.dmt_Pcb.getAllPcbsInfo())[0];
const tab = await eda.dmt_EditorControl.openDocument(pcb.uuid);
const tabId = tab.tabId || tab;
await eda.dmt_EditorControl.activateDocument(tabId);
await eda.dmt_EditorControl.waitForDocumentReady(tabId, 60000);
const sch = (await eda.dmt_Schematic.getAllSchematicsInfo())[0];
let all = await eda.pcb_PrimitiveComponent.getAll() || [];
out.before = all.length;
const u1a = all.filter(c => c.getState_Designator() === 'U1')[0];
out.u1Before = u1a ? [u1a.getState_X(), u1a.getState_Y()] : null;
const imp = await eda.pcb_Document.importChanges(sch.uuid, false);
await new Promise(r => setTimeout(r, 3000));
all = await eda.pcb_PrimitiveComponent.getAll() || [];
out.imported = imp;
out.after = all.length;
out.desigs = all.map(c => c.getState_Designator()).sort();
const u1b = all.filter(c => c.getState_Designator() === 'U1')[0];
out.u1After = u1b ? [u1b.getState_X(), u1b.getState_Y()] : null;
// J3 footprint pads
const j3d = (await eda.lib_Device.getByLcscIds(['C9900018349'], LIB))[0];
if (j3d) {
  out.j3 = { name: j3d.name, uuid: j3d.uuid, fp: j3d.footprintUuid, fpname: j3d.footprintName };
  const g = await eda.lib_Footprint.getGeometry(j3d.footprintUuid, LIB);
  if (g) {
    out.j3body = g.bodyBBox;
    out.j3pads = (g.pads || []).map(p => ({ n: p.padNumber || p.number || p.name, x: p.x, y: p.y, w: p.width, h: p.height, hole: p.holeDiameter }));
  }
}
out.save = await eda.pcb_Document.save();
return out;
