// 总探针 v2：等库初始化后搜索器件
const sleep = ms => new Promise(r => setTimeout(r, ms));
const out = {};

// 等库初始化（冷启动约 2s）
let libs = [];
for (let i = 0; i < 20; i++) {
  try { libs = await eda.lib_LibrariesList.getAllLibrariesList(); } catch (e) { libs = []; }
  if (libs && libs.length) break;
  await sleep(1000);
}
out.libsWaitSec = libs && libs.length ? 'got' : 'timeout';
out.libraries = libs;
out.systemLib = await eda.lib_LibrariesList.getSystemLibraryUuid();
out.personalLib = await eda.lib_LibrariesList.getPersonalLibraryUuid();
out.projectLib = await eda.lib_LibrariesList.getProjectLibraryUuid();

const words = ['STM32F411', 'TP4056', 'MAX98357', 'EC11', 'Type-C', 'AMS1117', 'AP2112', '100nF', 'SWD'];
out.searches = {};
for (const w of words) {
  for (let attempt = 0; attempt < 3; attempt++) {
    try {
      const r = await eda.lib_Device.search(w, undefined, undefined, undefined, 5, 1);
      out.searches[w] = (r || []).map(d => ({
        name: d.name, uuid: d.uuid, supplierId: d.supplierId,
        libraryUuid: d.libraryUuid, libraryType: d.libraryType,
      }));
      break;
    } catch (e) {
      out.searches[w] = { err: String(e && e.message || e) };
      await sleep(1500);
    }
  }
}

// 在线批量搜索（半离线模式是否可用）
try {
  const batch = await eda.lib_Device.batchSearchDevices({
    queries: [{ wd: 'STM32F411CEU6', limit: 3 }, { wd: 'TP4056', limit: 3 }],
  });
  out.batch = (batch || []).map(g => ({
    wd: g.wd, total: g.total,
    devices: (g.devices || []).map(d => ({ uuid: d.uuid, title: d.displayTitle, supplierId: d.supplierId,
      symbol: d.symbol && d.symbol.displayTitle, footprint: d.footprint && d.footprint.displayTitle })),
  }));
} catch (e) { out.batchErr = String(e && e.message || e); }

return out;
