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
await step('drc', async () => {
  const r = await eda.pcb_Drc.check(true, false, true);
  if (!Array.isArray(r)) return { raw: String(r).slice(0, 500) };
  return r.map(g => {
    const vs = g.list || [];
    const agg = {};
    const off = [];
    for (const v of vs) {
      const k = v.errorType + '|' + v.ruleName + '|' + (v.obj1Type || '') + '/' + (v.obj2Type || '');
      agg[k] = (agg[k] || 0) + 1;
      const px = v.position ? v.position.x / MM : null, py = v.position ? v.position.y / MM : null;
      if (px !== null && (Math.abs(px) > 27.6 || Math.abs(py) > 17.6)) off.push({ x: +px.toFixed(2), y: +py.toFixed(2), t: v.errorType, o1: v.obj1Type, o2: v.obj2Type, d: v.minDistance });
    }
    return { name: g.name, title: g.title, count: g.count, n: vs.length, agg, offN: off.length, off: off.slice(0, 25) };
  });
});
return res;
