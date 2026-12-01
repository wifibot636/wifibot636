const res = {};
const sleep = ms => new Promise(r => setTimeout(r, ms));
async function step(n, f) { try { res[n] = await f(); } catch (e) { res[n] = 'ERR:' + (e && e.message ? e.message : String(e)); } }
const pcb = (await eda.dmt_Pcb.getAllPcbsInfo())[0];
res.pcb = pcb ? { name: pcb.name, uuid: pcb.uuid, keys: Object.keys(pcb) } : null;
await step('pid', async () => JSON.stringify(await eda.pcb_PrimitiveComponent.getAllPrimitiveId()));
await step('open', async () => { const tab = await eda.dmt_EditorControl.openDocument(pcb.uuid); return tab; });
await sleep(3000);
await step('tabs', async () => JSON.stringify(await eda.dmt_EditorControl.getSplitScreenTree()).slice(0, 2000));
await step('ids', async () => { const ids = await eda.pcb_PrimitiveComponent.getAllPrimitiveId(); return JSON.stringify(ids).slice(0, 500); });
await step('ready', async () => JSON.stringify(await eda.dmt_EditorControl.getDocumentReadyState()));
return res;
