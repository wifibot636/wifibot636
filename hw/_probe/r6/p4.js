const res = {};
const sleep = ms => new Promise(r => setTimeout(r, ms));
async function step(n, f) { try { res[n] = await f(); } catch (e) { res[n] = 'ERR:' + (e && e.message ? e.message : String(e)); } }
await step('pid0', async () => JSON.stringify(await eda.pcb_PrimitiveComponent.getAllPrimitiveId()).slice(0, 300));
await step('tabs0', async () => JSON.stringify(await eda.dmt_EditorControl.getSplitScreenTree()).slice(0, 800));
const pcb = (await eda.dmt_Pcb.getAllPcbsInfo())[0];
await step('open', async () => { const tab = await eda.dmt_EditorControl.openDocument(pcb.uuid); return tab; });
await sleep(5000);
await step('tabs1', async () => JSON.stringify(await eda.dmt_EditorControl.getSplitScreenTree()).slice(0, 1200));
await step('pid1', async () => JSON.stringify(await eda.pcb_PrimitiveComponent.getAllPrimitiveId()).slice(0, 300));
await step('comps', async () => { const a = await eda.pcb_PrimitiveComponent.getAll(); return a ? a.length : 'NULL'; });
return res;
