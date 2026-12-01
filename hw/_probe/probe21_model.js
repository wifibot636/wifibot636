const LIB = '0819f05c4eef4c71ace90d822a990e87';
const MODEL = 'c5606cc3eb36400ba3fb1fb208f596df';
const FP = 'a6cb50c41e3346558a408351bf668a71';
const out = {};
try { out.model3d = await eda.lib_3DModel.get(MODEL, LIB); } catch (e) { out.model3dErr = String(e); }
try { out.fpProps = await eda.lib_Footprint.get(FP, LIB); } catch (e) { out.fpErr = String(e); }
try {
  const src = await eda.lib_Footprint.getDocumentSource(FP, LIB);
  out.srcLen = src ? (src.length || JSON.stringify(src).length) : 0;
  const s = typeof src === 'string' ? src : JSON.stringify(src);
  out.srcHead = s.slice(0, 1500);
} catch (e) { out.srcErr = String(e); }
return out;
