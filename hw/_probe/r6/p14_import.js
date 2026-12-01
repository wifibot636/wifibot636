const MM = 39.3701;
const res = {};
async function step(n, f) { try { res[n] = await f(); } catch (e) { res[n] = 'ERR:' + (e && e.message ? e.message : String(e)); } }
const sleep = ms => new Promise(r => setTimeout(r, ms));
const pcb = (await eda.dmt_Pcb.getAllPcbsInfo())[0];
const tab = await eda.dmt_EditorControl.openDocument(pcb.uuid);
const tabId = (tab && tab.tabId) ? tab.tabId : tab;
try { await eda.dmt_EditorControl.activateDocument(tabId); } catch (e) { res.actErr = String(e); }
try { res.wait = await eda.dmt_EditorControl.waitForDocumentReady(tabId, 60000); } catch (e) { res.waitErr = String(e); }
await sleep(1500);
const designators = async () => {
  const a = await eda.pcb_PrimitiveComponent.getAll(); if (!a) return null;
  return a.map(c => c.getState_Designator()).sort();
};
res.before = await designators();
await step('import', async () => {
  const r = await eda.pcb_Document.importChanges('12ed5522a3996984', true);
  return JSON.stringify(r).slice(0, 4000);
});
await sleep(4000);
await step('after', async () => {
  const a = await eda.pcb_PrimitiveComponent.getAll(); if (!a) return null;
  const l = a.map(c => ({ r: c.getState_Designator(), x: +(c.getState_X() / MM).toFixed(3), y: +(c.getState_Y() / MM).toFixed(3), rot: c.getState_Rotation() || 0, layer: c.getState_Layer(), fp: (c.getState_Footprint() || {}).name }));
  l.sort((p, q) => (p.r < q.r ? -1 : p.r > q.r ? 1 : 0));
  return l;
});
await step('rat', async () => { const r = await eda.pcb_Document.getRatlines({}); return r && r.total; });
return res;
