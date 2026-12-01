// 器件选型探测：按关键词搜索离线系统库，打印候选（含封装信息）
const sleep = ms => new Promise(r => setTimeout(r, ms));
const out = {};
// 等库可用
for (let i = 0; i < 15; i++) {
  try { const r = await eda.lib_Device.search('0402', undefined, undefined, undefined, 1, 1); if (r) break; } catch (e) { }
  await sleep(1000);
}

const words = [
  'STM32F411CEU6',
  'TP4056',
  'MAX98357A',
  'AP2112K-3.3',
  'EC11',
  'TYPE-C-16',
  '6*6*5',
  'RGB',
];

out.searches = {};
for (const w of words) {
  try {
    const r = await eda.lib_Device.search(w, undefined, undefined, undefined, 8, 1);
    out.searches[w] = (r || []).map(d => {
      const o = { name: d.name, uuid: d.uuid, supplierId: d.supplierId, libraryType: d.libraryType, keys: Object.keys(d) };
      if (d.symbol) o.symbol = d.symbol.displayTitle || d.symbol.name;
      if (d.footprint) o.footprint = d.footprint.displayTitle || d.footprint.name;
      return o;
    });
  } catch (e) { out.searches[w] = { err: String(e && e.message || e) }; }
}

// 取一个器件看详情结构
try {
  const hit = await eda.lib_Device.search('STM32F411CEU6', undefined, undefined, undefined, 1, 1);
  if (hit && hit[0]) {
    out.detailKeys = Object.keys(hit[0]);
    out.detailRaw = hit[0];
    try { out.get = await eda.lib_Device.get(hit[0].uuid); } catch (e) { out.getErr = String(e && e.message || e); }
  }
} catch (e) { out.detailErr = String(e && e.message || e); }

return out;
