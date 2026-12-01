const MM = 39.3701, LIB = '0819f05c4eef4c71ace90d822a990e87';
const res = {};
async function step(name, fn) { try { res[name] = await fn(); } catch (e) { res[name] = 'ERR:' + (e && e.message ? e.message : String(e)); } }
await step('ready', async () => JSON.stringify(await eda.dmt_Project.getReadyState()));
await step('proj', async () => { const p = await eda.dmt_Project.getCurrentProjectInfo(); return p ? { name: p.name, uuid: p.uuid, keys: Object.keys(p) } : null; });
await step('pcbs', async () => { const p = await eda.dmt_Pcb.getAllPcbsInfo(); return p ? p.map(x => ({ n: x.name, u: x.uuid })) : null; });
let pcbUuid = null;
await step('pcbs2', async () => { const p = await eda.dmt_Pcb.getAllPcbsInfo(); pcbUuid = p[0].uuid; return pcbUuid; });
await step('open', async () => { const tab = await eda.dmt_EditorControl.openDocument(pcbUuid); const tabId = tab.tabId || tab; await eda.dmt_EditorControl.activateDocument(tabId); await eda.dmt_EditorControl.waitForDocumentReady(tabId, 60000); return tabId; });
await step('compCount', async () => { const a = await eda.pcb_PrimitiveComponent.getAll(); return { isNull: a === null, len: a ? a.length : -1 }; });
await step('polys', async () => { const a = await eda.pcb_PrimitivePolyline.getAll(); return { isNull: a === null, len: a ? a.length : -1 }; });
await step('pads', async () => { const a = await eda.pcb_PrimitivePad.getAll(); return { isNull: a === null, len: a ? a.length : -1 }; });
await step('regions', async () => { const a = await eda.pcb_PrimitiveRegion.getAll(); return { isNull: a === null, len: a ? a.length : -1 }; });
await step('vias', async () => { const a = await eda.pcb_PrimitiveVia.getAll(); return { isNull: a === null, len: a ? a.length : -1 }; });
await step('ratlines', async () => { const r = await eda.pcb_Document.getRatlines({}); return JSON.stringify(r).slice(0, 800); });
await step('fpcGeo', async () => { const g = await eda.lib_Footprint.getGeometry('8e5d3687436f4a56b1967938cb4fdbb4', LIB); return JSON.stringify(g).slice(0, 14000); });
return res;
