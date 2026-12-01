const MM = 39.3701;
const res = {};
async function step(n, f) { try { res[n] = await f(); } catch (e) { res[n] = 'ERR:' + (e && e.message ? e.message : String(e)); } }
const sleep = ms => new Promise(r => setTimeout(r, ms));
const pcb = (await eda.dmt_Pcb.getAllPcbsInfo())[0];
const tab = await eda.dmt_EditorControl.openDocument(pcb.uuid);
const tabId = (tab && tab.tabId) ? tab.tabId : tab;
try { await eda.dmt_EditorControl.activateDocument(tabId); } catch (e) { res.actErr = String(e); }
try { res.wait = await eda.dmt_EditorControl.waitForDocumentReady(tabId, 60000); } catch (e) { res.waitErr = String(e); }
await sleep(1000);
await step('comps', async () => {
  const a = await eda.pcb_PrimitiveComponent.getAll(); if (!a) return null;
  const l = a.map(c => ({ r: c.getState_Designator(), x: +(c.getState_X() / MM).toFixed(3), y: +(c.getState_Y() / MM).toFixed(3), rot: c.getState_Rotation() || 0, layer: c.getState_Layer() }));
  l.sort((p, q) => (p.r < q.r ? -1 : p.r > q.r ? 1 : 0));
  return l;
});
await step('polys', async () => {
  const a = await eda.pcb_PrimitivePolyline.getAll(); if (!a) return null;
  return a.map(p => ({ layer: p.getState_Layer(), id: p.getState_PrimitiveId(), poly: p.getState_Polygon() }));
});
await step('regions', async () => {
  const a = await eda.pcb_PrimitiveRegion.getAll(); if (!a) return null;
  return a.map(p => ({ layer: p.getState_Layer(), id: p.getState_PrimitiveId(), poly: p.getState_Polygon() }));
});
await step('padStats', async () => {
  const a = await eda.pcb_PrimitivePad.getAll(); if (!a) return null;
  const holes = [];
  let withNet = 0, noHole = 0;
  for (const p of a) {
    const hole = p.getState_Hole ? p.getState_Hole() : null;
    if (p.getState_Net && p.getState_Net()) withNet++;
    if (hole) holes.push({ id: p.getState_PrimitiveId(), num: p.getState_PadNumber(), x: +(p.getState_X() / MM).toFixed(3), y: +(p.getState_Y() / MM).toFixed(3), hole: JSON.stringify(hole), met: p.getState_Metallization ? p.getState_Metallization() : null, net: p.getState_Net ? p.getState_Net() : null });
  }
  return { count: a.length, withNet, holes };
});
await step('ratlines', async () => JSON.stringify(await eda.pcb_Document.getRatlines({})).slice(0, 1500));
await step('rules', async () => JSON.stringify(await eda.pcb_Drc.getCurrentRuleConfiguration()).slice(0, 12000));
res.pcbUuid = pcb.uuid;
res.tabId = tabId;
return res;
