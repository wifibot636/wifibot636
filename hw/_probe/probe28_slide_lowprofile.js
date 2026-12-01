const LIB = '0819f05c4eef4c71ace90d822a990e87';
const out = { items: [], known: [], err: [] };
const num = (s) => { const m = String(s == null ? '' : s).match(/-?\d+(\.\d+)?/); return m ? parseFloat(m[0]) : null; };
const key = (p, k) => (p && p[k] != null) ? p[k] : null;

const seen = {};
async function grab(words, pages) {
  for (const w of words) {
    for (let page = 1; page <= (pages || 2); page++) {
      let res;
      try { res = await eda.lib_Device.search(w, LIB, undefined, undefined, 30, page); }
      catch (e) { out.err.push(w + '#' + page + ':' + e.message); continue; }
      const items = (res && res.items) || (Array.isArray(res) ? res : []) || [];
      if (!items.length) break;
      for (const it of items) {
        if (!it || !it.supplierId || seen[it.supplierId]) continue;
        seen[it.supplierId] = 1;
        const p = it.otherProperty || {};
        const h = num(key(p, 'Switch Height'));
        const cur = key(p, 'Current Rating');
        if (h != null && h <= 4.6) out.items.push({ lcsc: it.supplierId, name: it.name, H: h, cur: cur, L: key(p, 'Switch Length'), W: key(p, 'Switch Width'), life: key(p, 'Life') });
      }
    }
  }
}

await grab(['滑动开关', '滑动开关 薄', '拨动开关 小型', 'SS-12D00', 'SS-12D07', 'MSK12C02', 'SK-12D07', 'SS-12D08', 'SS-12D19'], 3);

const known = ['C15127', 'C50377147', 'C319013', 'C2930976'];
try {
  const devs = await eda.lib_Device.getByLcscIds(known, LIB);
  out.known = (devs || []).map(d => {
    const p = d.otherProperty || {};
    return { lcsc: d.supplierId, name: d.name, desc: d.description, H: key(p, 'Switch Height'), cur: key(p, 'Current Rating'), L: key(p, 'Switch Length'), W: key(p, 'Switch Width'), Rds: key(p, 'Drain Source On Resistance (RDS(on))'), Vds: key(p, 'Drain Source Voltage (Vdss)'), pkg: d.footprintName };
  });
} catch (e) { out.err.push('known:' + e.message); }

out.items.sort((a, b) => a.H - b.H);
out.items = out.items.slice(0, 30);
return out;
