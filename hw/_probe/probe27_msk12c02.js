const LIB = '0819f05c4eef4c71ace90d822a990e87';
const out = { items: [] };
const ids = ['C431540', 'C502335'];
for (const id of ids) {
  const item = { id };
  try {
    const r = await eda.lib_Device.getByLcscIds([id], LIB);
    const d = Array.isArray(r) ? r[0] : r;
    item.device = d ? { name: d.name, uuid: d.uuid, supplierId: d.supplierId, description: d.description, otherProperty: d.otherProperty, footprintName: d.footprintName, footprintUuid: d.footprintUuid, symbolName: d.symbolName } : null;
    if (d && d.footprintUuid) {
      try {
        const g = await eda.lib_Footprint.getGeometry(d.footprintUuid, LIB);
        item.fp = g ? { keys: Object.keys(g), body: g.bodyBBox, full: g.fullBBox, courtyard: g.courtyardBBox, pads: (g.pads || []).map(p => ({ n: p.number, x: p.x, y: p.y, w: p.width, h: p.height })) } : null;
      } catch (e) { item.fpErr = String(e); }
    }
    if (d && d.uuid) {
      try {
        const dg = await eda.lib_Device.get({ uuid: d.uuid, libraryUuid: LIB });
        item.devKeys = dg ? Object.keys(dg) : null;
        item.devProps = dg ? dg.otherProperty : null;
        item.devDesc = dg ? dg.description : null;
      } catch (e) { item.devErr = String(e); }
    }
  } catch (e) { item.err = String(e); }
  out.items.push(item);
}
return out;
