const out = { errs: [], byPad: [] };
const MM = 39.3701;
const pcb = (await eda.dmt_Pcb.getAllPcbsInfo())[0];
const tab = await eda.dmt_EditorControl.openDocument(pcb.uuid);
const tabId = tab.tabId || tab;
await eda.dmt_EditorControl.activateDocument(tabId);
await eda.dmt_EditorControl.waitForDocumentReady(tabId, 60000);

const pads = await eda.pcb_PrimitivePad.getAll() || [];
const padInfo = [];
for (const p of pads) {
  let id = '';
  try { id = p.getState_PrimitiveId ? p.getState_PrimitiveId() : ''; } catch (e) { }
  padInfo.push({
    id: id,
    x: p.getState_X(), y: p.getState_Y(),
    net: (p.getState_Net ? p.getState_Net() : '') || ''
  });
}
out.padCount = padInfo.length;

const d = await eda.pcb_Drc.check(true, false, true) || [];
const flat = [];
function collect(list) {
  for (const e of list || []) {
    if (Array.isArray(e)) collect(e);
    else if (e && Array.isArray(e.list)) collect(e.list);
    else if (e && e.errorObjType) flat.push(e);
  }
}
collect(d);
// board half extents in mil (55x35 mm)
const HX = 27.5 * MM, HY = 17.5 * MM;
function edgeDist(x, y) {
  return Math.min(HX - Math.abs(x), HY - Math.abs(y));
}
const border = flat.filter(e => String(e.errorObjType).indexOf('Board Outline') >= 0);
out.borderCount = border.length;
for (const e of border) {
  const o2 = e.obj2 || {};
  const suf = o2.suffix || '';
  let pad = padInfo.find(p => p.id && suf && p.id.endsWith(suf)) ||
    padInfo.find(p => p.net === (o2.netName || '') && Math.abs(p.x - (o2.x || 0)) < 1);
  out.errs.push({
    type: e.errorObjType,
    suffix: suf,
    net: o2.netName || '',
    x: pad ? +pad.x.toFixed(2) : (o2.x || null),
    y: pad ? +pad.y.toFixed(2) : (o2.y || null),
    edgeDistMil: pad ? +edgeDist(pad.x, pad.y).toFixed(2) : null,
    edgeDistMM: pad ? +(edgeDist(pad.x, pad.y) / MM).toFixed(3) : null
  });
}
out.errs.sort((a, b) => (a.edgeDistMil || 0) - (b.edgeDistMil || 0));
return out;
