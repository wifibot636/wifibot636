const MM = 39.3701;
const res = {};
async function step(n, f) { try { res[n] = await f(); } catch (e) { res[n] = 'ERR:' + (e && e.message ? e.message : String(e)); } }
const mm = v => +(v / MM).toFixed(3);
await step('pads', async () => {
  const comps = await eda.pcb_PrimitiveComponent.getAll();
  const want = ['J4', 'JP1', 'JP2', 'U3', 'Q3', 'R21', 'C29', 'FPC1', 'SW9', 'SW10'];
  const out = {};
  for (const c of comps) {
    const d = c.getState_Designator();
    if (!want.includes(d)) continue;
    const fp = c.getState_Footprint();
    const g = await eda.lib_Footprint.getGeometry(fp.uuid, 'project');
    const ax = c.getState_X(), ay = c.getState_Y(), rot = c.getState_Rotation(), layer = c.getState_Layer();
    const isB = layer === 2;
    const cR = Math.cos(rot * Math.PI / 180), sR = Math.sin(rot * Math.PI / 180);
    const pads = (g && g.pads ? g.pads : []).map(p => {
      let lx = mm(p.x), ly = mm(p.y);
      if (isB) ly = -ly;
      return { n: p.padNumber, t: p.type, x: +(mm(ax) + lx * cR - ly * sR).toFixed(3), y: +(mm(ay) + lx * sR + ly * cR).toFixed(3), w: mm(p.width), h: mm(p.height), layerIds: p.layerIds };
    });
    out[d] = { fp: fp && fp.name, layer, rot, ax: mm(ax), by: mm(ay), pads };
  }
  return out;
});
return res;
