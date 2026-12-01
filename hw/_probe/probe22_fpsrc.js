const LIB = '0819f05c4eef4c71ace90d822a990e87';
const FP = 'a6cb50c41e3346558a408351bf668a71';
const src = await eda.lib_Footprint.getDocumentSource(FP, LIB);
const s = typeof src === 'string' ? src : JSON.stringify(src);
const lines = s.split('\n');
const hits = [];
for (const ln of lines) {
  if (/3D|MODEL|model|HEIGHT|height|BODY|body|OUTLINE|outline/i.test(ln) && hits.length < 80) hits.push(ln.slice(0, 600));
}
return { totalLines: lines.length, hitCount: hits.length, hits };
