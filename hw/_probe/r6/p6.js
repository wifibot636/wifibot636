const MM = 39.3701;
const res = {};
async function step(n, f) { try { res[n] = await f(); } catch (e) { res[n] = 'ERR:' + (e && e.message ? e.message : String(e)); } }
await step('schs', async () => { const a = await eda.dmt_Schematic.getAllSchematicsInfo(); return a ? a.map(s => ({ name: s.name, uuid: s.uuid, keys: Object.keys(s) })) : null; });
await step('boards', async () => { const a = await eda.dmt_Board.getAllBoardsInfo(); return a ? JSON.stringify(a).slice(0, 3000) : null; });
await step('rulesLen', async () => { const r = await eda.pcb_Drc.getCurrentRuleConfiguration(); const s = JSON.stringify(r); res._rulesJson = s; return s.length; });
await step('outline', async () => {
  const a = await eda.pcb_PrimitivePolyline.getAll();
  if (!a) return null;
  return a.map(p => {
    const poly = p.getState_Polygon();
    return { layer: p.getState_Layer(), id: p.getState_PrimitiveId(), raw: JSON.stringify(poly).length, pts: poly && poly.polygon ? poly.polygon.map(v => typeof v === 'number' ? +(v / MM).toFixed(4) : v) : null };
  });
});
return res;
