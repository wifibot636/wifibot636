const MM = 39.3701;
const T = [["D3", 5.7, -15.35], ["D4", 4.8, -13.1], ["D5", 11.1, -9.5], ["C1", -25.35, 12.1], ["C10", 7.05, 14.35], ["C11", 21.45, 12.1], ["C12", 18.75, 9.4], ["C13", 22.8, 8.05], ["C14", 25.05, 10.75], ["C15", -13.65, 0.4], ["C16", 0.75, 14.35], ["C17", -20.4, -5.0], ["C18", 12.45, -7.25], ["C19", 25.05, 5.8], ["C2", 25.05, -3.65], ["C20", 25.05, -6.35], ["C21", 17.4, 14.35], ["C22", 9.75, 12.1], ["C23", 25.05, -9.05], ["C24", 13.8, -5.0], ["C25", 25.05, -11.3], ["C26", 25.05, -14.0], ["C27", -15.0, -2.3], ["C28", 13.8, 14.35], ["C3", 15.15, -9.5], ["C4", 3.45, 12.55], ["C5", -0.6, 1.3], ["C6", 4.8, 1.3], ["C7", 7.5, 9.85], ["C8", -11.4, 4.9], ["C9", 10.2, 8.95], ["D1", -16.8, 4.9], ["D2", -14.1, 4.9], ["D6", 21.45, 14.35], ["R1", -16.8, 3.1], ["R10", -20.4, -0.05], ["R11", -20.85, -8.15], ["R12", -19.05, -3.2], ["R13", -20.4, 3.1], ["R14", -17.7, 1.3], ["R15", -11.85, 3.1], ["R16", 13.8, -2.3], ["R17", -10.95, 1.3], ["R18", -8.25, 0.4], ["R19", -12.3, -1.4], ["R2", -16.8, -0.5], ["R20", -5.55, 0.4], ["R3", -0.6, 12.55], ["R4", 3.45, 14.35], ["R5", 2.1, 1.75], ["R6", 8.85, 7.15], ["R7", 11.1, 13.9], ["R8", -19.95, -15.8], ["R9", 6.15, 12.55], ["J1", -27.15, -13.5]];
const out = { moved: 0, steps: [] };
const pcb = (await eda.dmt_Pcb.getAllPcbsInfo())[0];
const tab = await eda.dmt_EditorControl.openDocument(pcb.uuid);
const tabId = tab.tabId || tab;
await eda.dmt_EditorControl.activateDocument(tabId);
await eda.dmt_EditorControl.waitForDocumentReady(tabId, 60000);
let all = await eda.pcb_PrimitiveComponent.getAll() || [];
const bd = {}; all.forEach(c => { bd[c.getState_Designator()] = c; });
for (const t of T) {
  const c = bd[t[0]];
  if (!c) { out.steps.push('missing ' + t[0]); continue; }
  await eda.pcb_PrimitiveComponent.modify(c, { x: t[1] * MM, y: t[2] * MM });
  out.moved++;
}
await new Promise(r => setTimeout(r, 800));
out.save = await eda.pcb_Document.save();
const d = await eda.pcb_Drc.check(true, false, true) || [];
function collect(errs, list) {
  for (const e of errs || []) {
    if (Array.isArray(e)) { collect(e, list); continue; }
    if (e && Array.isArray(e.list)) { collect(e.list, list); continue; }
    if (e && e.errorObjType) list.push(e);
  }
  return list;
}
const f = collect(d, []);
out.byType = {}; f.forEach(e => { out.byType[e.errorObjType] = (out.byType[e.errorObjType] || 0) + 1; });
const bo = f.filter(e => e.errorObjType === 'Board Outline to SMD Pad').map(e => (e.obj1 && e.obj1.suffix) || (e.obj2 && e.obj2.suffix));
out.borderObjs = bo.slice(0, 40);
const sm = f.filter(e => e.errorObjType === 'SMD Pad to SMD Pad').map(e => [(e.obj1 && e.obj1.suffix), (e.obj2 && e.obj2.suffix)].join('<>'));
out.smdPairs = sm;
return out;
