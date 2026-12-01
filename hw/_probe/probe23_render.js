const LIB = '0819f05c4eef4c71ace90d822a990e87';
const FP = 'a6cb50c41e3346558a408351bf668a71';
const MODEL = 'c5606cc3eb36400ba3fb1fb208f596df';
const out = {};
const tryf = async (name, fn) => { try { out[name] = await fn(); } catch (e) { out[name + '_err'] = String(e); } };
await tryf('render', async () => {
  const blob = await eda.lib_Footprint.getRenderImage({ footprintUuid: FP, libraryUuid: LIB });
  if (!blob) return 'undefined';
  const dir = 'E:/6_harness/car-edc/hw/_probe/';
  const f = new File([blob], 'siq_fp_render.png', { type: blob.type || 'image/png' });
  const ok = await eda.sys_FileSystem.saveFileToFileSystem(dir, f, 'siq_fp_render.png');
  return { size: blob.size, type: blob.type, saved: ok };
});
await tryf('modelGetObj', async () => await eda.lib_3DModel.get({ uuid: MODEL, libraryUuid: LIB }));
await tryf('modelGet2', async () => await eda.lib_3DModel.get(MODEL));
await tryf('modelSearch', async () => await eda.lib_3DModel.search('SIQ', LIB, undefined, 1, 5));
return out;
