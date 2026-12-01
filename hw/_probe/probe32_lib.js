const out = { err: [] };
const SYS = '0819f05c4eef4c71ace90d822a990e87';
try {
  const lib = await eda.lib_LibrariesList.getPersonalLibraryUuid();
  out.personal = lib;
  const ds = await eda.lib_Device.search('XH2.54-2P', SYS, [], undefined, 1, 10);
  const list = (ds && ds.value !== undefined) ? ds.value : ds;
  out.found = (list || []).map(d => ({ name: d.name, uuid: d.uuid, symbolUuid: d.symbolUuid, footprintUuid: d.footprintUuid, lib: d.libraryUuid }));
  const base = (list || [])[0];
  if (!base) throw new Error('base device not found');
  const symName = 'SolderJumper_2P_' + Date.now();
  const fpName = 'SolderJumper_2P_1.0x1.5_' + Date.now();
  const symUuid = await eda.lib_Symbol.copy(base.symbolUuid, base.libraryUuid, lib, [], symName);
  const fpUuid = await eda.lib_Footprint.copy(base.footprintUuid, base.libraryUuid, lib, [], fpName);
  out.symUuid = symUuid; out.fpUuid = fpUuid; out.symName = symName; out.fpName = fpName;
  const src = await eda.lib_Footprint.getDocumentSource(fpUuid, lib);
  out.fpSrcLen = src ? String(src).length : 0;
  out.fpSrcHead = src ? String(src).slice(0, 1500) : null;
} catch (e) { out.err.push('fatal:' + String(e)); }
return out;
