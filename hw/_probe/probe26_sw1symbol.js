const LIB = '0819f05c4eef4c71ace90d822a990e87';
const out = {};
const proj = await eda.dmt_Project.getCurrentProjectInfo();
out.proj = proj ? { uuid: proj.uuid, name: proj.friendlyName } : null;
try { out.pages = (await eda.dmt_Schematic.getAllSchematicPagesInfo()).map(p => ({ name: p.name, uuid: p.uuid })); } catch (e) { out.pages = 'ERR ' + e.message; }
try { out.sches = (await eda.dmt_Schematic.getAllSchematicsInfo()).map(s => s.name); } catch (e) { out.sches = 'ERR ' + e.message; }
const arr = await eda.lib_Device.getByLcscIds(['C319013', 'C50377147'], LIB);
out.devices = (arr || []).map(d => ({ name: d.name, uuid: d.uuid, fp: d.footprintUuid, sym: d.otherProperty && d.otherProperty.Symbol, ds: d.otherProperty && d.otherProperty.Datasheet, mfr: d.otherProperty && d.otherProperty.Manufacturer }));
out.symPins = {};
for (const d of (arr || [])) {
  const sym = d.otherProperty && d.otherProperty.Symbol;
  if (!sym) continue;
  try {
    const g0 = await eda.lib_Symbol.getGeometry(sym, LIB);
    const g = (g0 && g0.value) ? g0.value : g0;
    const M = 39.3701;
    out.symPins[d.name] = (g.pins || []).map(p => ({ n: p.pinNumber || p.number, name: p.pinName || p.name, side: p.side, x: +((p.x || 0) / M).toFixed(2), y: +((p.y || 0) / M).toFixed(2) }));
  } catch (e) { out.symPins[d.name] = 'ERR ' + (e && e.message); }
}
if (out.proj && out.pages && out.pages.length) {
  const page = out.pages[0];
  const base = { projectId: out.proj.uuid, schematicName: out.sches && typeof out.sches !== 'string' ? out.sches[0] : 'Schematic1', pageName: page.name };
  try {
    const c = await eda.sch_SourcePrimitiveComponent.get(Object.assign({}, base, { designator: 'SW1' }));
    const v = (c && c.value) ? c.value : c;
    out.sw1 = { primitiveId: v && v.primitiveId, designator: v && v.designator, x: v && v.x, y: v && v.y, rotation: v && v.rotation, pins: (v && v.pins || []).map(p => ({ n: p.pinNumber, name: p.pinName, net: p.net })) };
  } catch (e) { out.sw1 = 'ERR ' + (e && e.message); }
  try {
    const nl = await eda.sch_Netlist.getNetlist('JLCEDA');
    const txt = typeof nl === 'string' ? nl : JSON.stringify(nl);
    const m = txt.match(/SW1[^]{0,400}/);
    out.netlistSNIP = m ? m[0].slice(0, 400) : 'no SW1 in netlist text';
  } catch (e) { out.netlistSNIP = 'ERR ' + (e && e.message); }
}
return JSON.stringify(out);
