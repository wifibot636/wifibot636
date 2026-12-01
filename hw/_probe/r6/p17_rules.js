const res = {};
async function step(n, f) { try { res[n] = await f(); } catch (e) { res[n] = 'ERR:' + (e && e.message ? e.message : String(e)); } }
const sleep = ms => new Promise(r => setTimeout(r, ms));
const pcb = (await eda.dmt_Pcb.getAllPcbsInfo())[0];
const tab = await eda.dmt_EditorControl.openDocument(pcb.uuid);
const tabId = (tab && tab.tabId) ? tab.tabId : tab;
try { await eda.dmt_EditorControl.activateDocument(tabId); } catch (e) { res.actErr = String(e); }
try { res.wait = await eda.dmt_EditorControl.waitForDocumentReady(tabId, 60000); } catch (e) { res.waitErr = String(e); }
await sleep(1200);
await step('rules', async () => JSON.stringify(await eda.pcb_Drc.getCurrentRuleConfiguration()));
await step('drcCounts', async () => {
  const r = await eda.pcb_Drc.check(true, false, true);
  const flat = [];
  const walk = (a) => { if (!a) return; if (Array.isArray(a)) { for (const x of a) walk(x); } else if (typeof a === 'object') { flat.push(a); } };
  walk(r);
  let failedItems = 0; for (const f of flat) failedItems += (f.failedItems || 0);
  return { top: flat.length, failedItems, keys: flat.length ? Object.keys(flat[0]) : [] };
});
return res;
