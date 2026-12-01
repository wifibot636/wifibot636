const res = {};
async function step(n, f) { try { res[n] = await f(); } catch (e) { res[n] = 'ERR:' + (e && e.message ? e.message : String(e)); } }
const pcb = (await eda.dmt_Pcb.getAllPcbsInfo())[0];
await step('open', async () => { const tab = await eda.dmt_EditorControl.openDocument(pcb.uuid); return tab; });
await step('tabs', async () => { const s = await eda.dmt_EditorControl.getSplitScreenTree(); return JSON.stringify(s).slice(0, 2000); });
await step('readyState', async () => { const ids = await eda.dmt_EditorControl.getTabsBySplitScreenId(0); return JSON.stringify(ids); });
return res;
