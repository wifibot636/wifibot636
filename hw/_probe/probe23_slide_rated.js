const LIB = '0819f05c4eef4c71ace90d822a990e87';
try { await eda.lib_Device.search('拨动开关', LIB); } catch (e) { await new Promise(r => setTimeout(r, 2500)); }
const kws = ['SS-12D07', 'SK-12D07', 'SS12D07', 'MSK12C02', 'SK-12D02', 'SS-12F', 'SS-22', '滑动开关', '拨动开关', 'SS12D00', 'SS-12D10', 'SS-12D06'];
const ids = new Set();
const nameHits = {};
for (const q of kws) {
  for (const pg of [1, 2, 3]) {
    try {
      const r = await eda.lib_Device.search(q, LIB, undefined, undefined, undefined, pg);
      if (!r || !r.length) break;
      for (const d of r) {
        if (!d || !d.supplierId) continue;
        const n = String(d.name || '');
        if (!/SS-?12|SK-?12|MSK|SS-?22|滑动|拨动|slide|Slide/i.test(n)) continue;
        ids.add(d.supplierId);
        nameHits[d.supplierId] = n;
      }
    } catch (e) { break; }
  }
}
const idArr = [...ids].slice(0, 80);
const out = { searched: kws, total: idArr.length, rated1A: [], all: [] };
const curOf = (props) => {
  if (!props) return '';
  const keys = ['Current Rating', '额定电流', 'Current Rating (DC)', '额定电流(DC)', 'Current', 'Contact Current', '触点电流'];
  for (const k of keys) if (props[k] != null && props[k] !== '') return String(props[k]);
  return '';
};
for (const id of idArr) {
  try {
    const arr = await eda.lib_Device.getByLcscIds([id], LIB);
    const d = Array.isArray(arr) ? arr[0] : (arr && arr.uuid ? arr : null);
    if (!d) { out.all.push({ id, missing: true }); continue; }
    const cur = curOf(d.otherProperty);
    const item = { id, name: d.name, fp: (d.footprint && d.footprint.displayTitle) || '', cur, desc: String(d.description || '').slice(0, 100), mfr: d.manufacturer || '', props: d.otherProperty || null };
    out.all.push(item);
    const hit = /(^|[^0-9.])1(\.0+)?\s*A/i.test(cur) || /(^|[^0-9.])1000\s*mA/i.test(cur) || /1A/i.test(String(d.description || ''));
    if (hit) out.rated1A.push(item);
  } catch (e) { out.all.push({ id, err: String(e).slice(0, 80) }); }
}
return JSON.stringify(out);
