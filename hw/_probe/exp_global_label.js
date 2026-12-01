const out = { err: [] };
let SID = null;
const PRJ_PATH = 'E:/6_harness/car-edc/hw/car-edc-hw-v1-schclean/car-edc-hw-v1.eprj3';
try {
  const info = await eda.dmt_Project.getCurrentProjectInfo();
  const p = (info && info.value !== undefined) ? info.value : info;
  out.project = p && p.uuid;
  await eda.dmt_Project.waitForReady(p.uuid, 20000);
  const schs = await eda.dmt_Schematic.getAllSchematicsInfo();
  const sl = (schs && schs.value !== undefined) ? schs.value : schs;
  out.schematics = sl;
  const sch = sl[0];
  const mk = async (name) => {
    const r = await eda.dmt_Schematic.createSchematicPage(sch.uuid);
    const uuid = (r && r.value !== undefined) ? r.value : r;
    const pages = await eda.dmt_Schematic.getAllSchematicPagesInfo();
    const pl = (pages && pages.value !== undefined) ? pages.value : pages;
    const pg = pl[pl.length - 1];
    if (pg && pg.name !== name) { try { await eda.dmt_Schematic.modifySchematicPageName(pg.uuid, name); } catch (e) { out.err.push('rename:' + e); } }
    return { uuid: pg.uuid, pageName: pg.name };
  };
  const p1 = await mk('EXP1');
  const p2 = await mk('EXP2');
  out.pages = [p1, p2];
  const net = 'NETX_EXP';
  const mkR = async (pg, desig, x) => {
    const r = await eda.sch_SourcePrimitiveComponent.add({ projectId: p.uuid, schematicName: sch.name, pageName: pg.pageName, libraryUuid: '0819f05c4eef4c71ace90d822a990e87', name: '0402WGF1002TCE', x: x, y: 500, designator: desig });
    const v = (r && r.value !== undefined) ? r.value : r;
    const g = await eda.sch_SourcePin.getGeometry({ projectId: p.uuid, schematicName: sch.name, pageName: pg.pageName, primitiveId: v.primitiveId });
    const pins = (g && g.value !== undefined) ? g.value : g;
    const pin = pins[0];
    await eda.sch_SourcePrimitiveAttribute.addNetLabel({ projectId: p.uuid, schematicName: sch.name, pageName: pg.pageName, net: net, x: pin.x, y: pin.y });
    return { desig: v.designator, pin: pin.pinNumber, x: pin.x, y: pin.y };
  };
  out.r1 = await mkR(p1, 'R900', 300);
  out.r2 = await mkR(p2, 'R901', 300);
  await new Promise(r => setTimeout(r, 1500));
  const nl = await eda.sch_Netlist.getNetlist('Protel2');
  const text = (nl && nl.value !== undefined) ? nl.value : nl;
  const lines = String(text).split(/\r?\n/);
  out.netlistHit = lines.filter(l => l.indexOf(net) >= 0).slice(0, 10);
  out.netlistTotalLines = lines.length;
  out.wholeText = String(text).slice(0, 2500);
} catch (e) { out.err.push('fatal:' + String(e)); }
return out;
