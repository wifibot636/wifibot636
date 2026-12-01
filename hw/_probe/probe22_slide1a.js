const LIB = '0819f05c4eef4c71ace90d822a990e87';
try { await eda.lib_Device.search('拨动开关', LIB); } catch (e) { await new Promise(r => setTimeout(r, 2500)); }
const kws = ['滑动开关 1A', '拨动开关 1A', 'SS-12D07', 'MSK-12C02', 'SK-12D07', 'SS12D07', '滑动开关 SPDT', '拨动开关 SPDT 1A', 'SS-12F', 'MSK12C02'];
const out = { results: {} };
for (const q of kws) {
  try {
    const r = await eda.lib_Device.search(q, LIB, undefined, undefined, undefined, 1);
    out.results[q] = (r || []).slice(0, 12).map(d => ({
      name: d.name, lcsc: d.supplierId, fp: (d.footprint && d.footprint.displayTitle) || d.footprintName,
      desc: d.description ? String(d.description).slice(0, 120) : '', mfr: d.manufacturer || ''
    }));
  } catch (e) { out.results[q] = 'ERR ' + e.message; }
}
// detailed dims for a few known candidates
const ids = ['C50377147', 'C318884'];
for (const extra of ['C136722', 'C136723', 'C136721', 'C907377', 'C2828096']) ids.push(extra);
out.detail = {};
for (const id of ids) {
  try {
    const arr = await eda.lib_Device.getByLcscIds([id], LIB);
    const d = Array.isArray(arr) ? arr[0] : (arr && arr.uuid ? arr : null);
    if (!d) { out.detail[id] = null; continue; }
    let fpGeom = null;
    if (d.footprintUuid) {
      try {
        const g = await eda.lib_Footprint.getGeometry(d.footprintUuid, LIB);
        const G = (g && g.value) ? g.value : g;
        if (G && G.bodyBBox) {
          const M = 39.3701;
          fpGeom = {
            body: [+(G.bodyBBox.minX / M).toFixed(2), +(G.bodyBBox.minY / M).toFixed(2), +(G.bodyBBox.maxX / M).toFixed(2), +(G.bodyBBox.maxY / M).toFixed(2)],
            full: G.fullBBox ? [+(G.fullBBox.minX / M).toFixed(2), +(G.fullBBox.minY / M).toFixed(2), +(G.fullBBox.maxX / M).toFixed(2), +(G.fullBBox.maxY / M).toFixed(2)] : null,
            padN: (G.pads || []).length,
            pads: (G.pads || []).map(p => ({ n: p.padNumber || p.number, x: +(((p.x || 0)) / M).toFixed(2), y: +(((p.y || 0)) / M).toFixed(2), w: +(((p.width || 0)) / M).toFixed(2), h: +(((p.height || 0)) / M).toFixed(2) }))
          };
        }
      } catch (e) { fpGeom = { error: String(e) }; }
    }
    out.detail[id] = { name: d.name, uuid: d.uuid, lcsc: d.supplierId, fp: (d.footprint && d.footprint.displayTitle), fpUuid: d.footprintUuid, desc: d.description || '', props: d.otherProperty || null, geom: fpGeom };
  } catch (e) { out.detail[id] = 'ERR ' + e.message; }
}
return JSON.stringify(out);
