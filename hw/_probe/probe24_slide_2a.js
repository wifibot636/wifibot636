const LIB = '0819f05c4eef4c71ace90d822a990e87';
try { await eda.lib_Device.search('拨动开关', LIB); } catch (e) { await new Promise(r => setTimeout(r, 2500)); }
const kws = ['SS-22D07', 'SS-22F', 'SS-12D08', 'SS-12D10', 'SS-12D28', 'SK-22D07', 'SK-22D02', 'SK-12D02', 'SS-12F15', 'MSK-22', '滑动开关 2A', '滑动开关 3A', '拨动开关 2A', '拨动开关 3A', '大电流 滑动开关', 'SS-22D02', 'SS-12D00', 'SS-12D01'];
const ids = new Set();
for (const q of kws) {
  for (const pg of [1, 2]) {
    try {
      const r = await eda.lib_Device.search(q, LIB, undefined, undefined, undefined, pg);
      if (!r || !r.length) break;
      for (const d of r) if (d && d.supplierId) ids.add(d.supplierId);
    } catch (e) { break; }
  }
}
ids.add('C2930976');
const idArr = [...ids].slice(0, 120);
const curOf = (p) => {
  if (!p) return '';
  for (const k of ['Current Rating', '额定电流', 'Current Rating (DC)', '额定电流(DC)', 'Contact Current', '触点电流', 'Current']) {
    if (p[k] != null && p[k] !== '' && p[k] !== '-') return String(p[k]);
  }
  return '';
};
const out = { total: idArr.length, rated: [], candidates: [] };
for (const id of idArr) {
  try {
    const arr = await eda.lib_Device.getByLcscIds([id], LIB);
    const d = Array.isArray(arr) ? arr[0] : (arr && arr.uuid ? arr : null);
    if (!d) continue;
    const p = d.otherProperty || {};
    const cur = curOf(p);
    let body = null, padN = 0, pads = [];
    try {
      const g0 = await eda.lib_Footprint.getGeometry(d.footprintUuid, LIB);
      const g = (g0 && g0.value) ? g0.value : g0;
      if (g && g.bodyBBox) {
        const M = 39.3701;
        body = { w: +(((g.bodyBBox.maxX - g.bodyBBox.minX) / M).toFixed(2)), h: +(((g.bodyBBox.maxY - g.bodyBBox.minY) / M).toFixed(2)), x0: +(g.bodyBBox.minX / M).toFixed(2), x1: +(g.bodyBBox.maxX / M).toFixed(2), y0: +(g.bodyBBox.minY / M).toFixed(2), y1: +(g.bodyBBox.maxY / M).toFixed(2) };
        padN = (g.pads || []).length;
        pads = (g.pads || []).map(pp => ({ n: pp.padNumber || pp.number, x: +((pp.x || 0) / M).toFixed(2), y: +((pp.y || 0) / M).toFixed(2) }));
      }
    } catch (e) { }
    const row = {
      id, name: d.name, mfr: p.Manufacturer || d.manufacturer, cur,
      len: p.Length, wid: p.Width, hgt: p['Switch Height'] || p['SwitchHeight'], mount: p['Mounting Type'] || p['Mounting Style'],
      term: p['Termination Style'] || p['Pin Style'], circuit: p.Circuit, life: p.Life || p['Mechanical Life'],
      ds: p.Datasheet, fp: (d.footprint && d.footprint.displayTitle) || '', body, padN, pads
    };
    out.rated.push(row);
    if (cur && /(^|[^0-9.])[1-9](\.\d+)?\s*A/i.test(cur)) out.candidates.push(row);
  } catch (e) { }
}
return JSON.stringify(out);
