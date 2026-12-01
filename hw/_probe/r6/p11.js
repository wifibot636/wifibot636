const res = {};
async function step(n, f) { try { res[n] = await f(); } catch (e) { res[n] = 'ERR:' + (e && e.message ? e.message : String(e)); } }
await step('libsApi', async () => {
  const o = {};
  const L = eda.lib_LibrariesList;
  o.methods = Object.getOwnPropertyNames(Object.getPrototypeOf(L)).filter(k => k !== 'constructor');
  return o;
});
await step('allLibs', async () => {
  const out = [];
  for (const fn of ['getAllLibraries', 'getLibraries', 'getLibraryList']) {
    if (typeof eda.lib_LibrariesList[fn] === 'function') {
      try { const r = await eda.lib_LibrariesList[fn](); out.push({ fn, type: typeof r, val: r }); } catch (e) { out.push({ fn, err: String(e) }); }
    }
  }
  return out;
});
await step('fpSample', async () => {
  const comps = await eda.pcb_PrimitiveComponent.getAll();
  const pick = ['C10', 'U3', 'FPC1', 'J3', 'SW9'];
  const rows = [];
  for (const c of comps) {
    const d = c.getState_Designator();
    if (!pick.includes(d)) continue;
    const fp = c.getState_Footprint();
    const att = {};
    const g1 = await (async () => { try { return await eda.lib_Footprint.getGeometry(fp.uuid, 'project'); } catch (e) { return 'ERR' + String(e); } })();
    const g2 = await (async () => { try { return await eda.lib_Footprint.getGeometry(fp.uuid, '0819f05c4eef4c71ace90d822a990e87'); } catch (e) { return 'ERR' + String(e); } })();
    const g3 = await (async () => { try { return await eda.lib_Footprint.getGeometry(fp.uuid); } catch (e) { return 'ERR' + String(e); } })();
    rows.push({ d, fp, project: g1 && g1.bodyBBox ? 'OK' : String(g1).slice(0, 200), sys: g2 && g2.bodyBBox ? 'OK' : String(g2).slice(0, 200), bare: g3 && g3.bodyBBox ? 'OK' : String(g3).slice(0, 200) });
  }
  return rows;
});
return res;
