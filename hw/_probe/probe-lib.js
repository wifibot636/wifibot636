// 总探针：库可用性 + 器件搜索（离线/在线两路）
const out = {};

try {
  out.libraries = await eda.lib_LibrariesList.getAllLibrariesList();
} catch (e) { out.librariesErr = String(e && e.message || e); }
try {
  out.ready = await eda.lib_LibrariesList.getLibrariesReadyState();
} catch (e) { out.readyErr = String(e && e.message || e); }
try {
  out.systemLib = await eda.lib_LibrariesList.getSystemLibraryUuid();
  out.personalLib = await eda.lib_LibrariesList.getPersonalLibraryUuid();
  out.projectLib = await eda.lib_LibrariesList.getProjectLibraryUuid();
} catch (e) { out.uuidErr = String(e && e.message || e); }

const words = ['STM32F411', 'TP4056', 'MAX98357', 'EC11', 'USB Type-C', 'AMS1117', 'AP2112', '0603 100nF', 'SWD'];
out.searches = {};
for (const w of words) {
  try {
    const r = await eda.lib_Device.search(w, undefined, undefined, undefined, 3, 1);
    out.searches[w] = (r || []).map(d => ({ name: d.name, uuid: d.uuid, supplierId: d.supplierId, libraryUuid: d.libraryUuid }));
  } catch (e) { out.searches[w] = { err: String(e && e.message || e) }; }
}

// 在线批量搜索（半离线模式可能可用）
try {
  out.batch = await eda.lib_Device.batchSearchDevices({
    queries: [{ wd: 'STM32F411CEU6', limit: 2 }, { wd: 'TP4056', limit: 2 }],
  });
  out.batchShapes = (out.batch || []).map(g => ({ wd: g.wd, total: g.total, n: (g.devices || []).length,
    first: (g.devices || [])[0] && { uuid: g.devices[0].uuid, title: g.devices[0].displayTitle,
      supplierId: g.devices[0].supplierId } }));
} catch (e) { out.batchErr = String(e && e.message || e); }

return out;
