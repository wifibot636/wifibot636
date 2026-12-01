const lib = '0819f05c4eef4c71ace90d822a990e87';
const names = [
  'SIQ-02FVS3', 'USB-TYPE_C16P沉', 'SS12D00G3_C50377147', 'TS-1187A-B-A-B',
  'HX DM1-3P 1A', 'TH2.54_8P_0.6', '5P-2.54PH', 'WT125AL_1.25MMX2PIN',
  'XH2.54-2P 直插', 'NX5032GA-25MHZ-STD-CSK-4', 'LM66100DCKR', 'DW01A_C18164398',
  'FS8205A', 'TP4056_C382139', 'SS14_C53058726', 'STM32F411CEU6',
  'MAX98357AETE+T', 'AP2112K-3.3TRG1'
];
const out = {};
const bbox = b => b ? [b.minX, b.minY, b.maxX, b.maxY].map(v => Math.round(v * 100) / 100) : null;
for (const name of names) {
  try {
    const r = await eda.lib_Device.search(name, lib, undefined, undefined, 1, 1);
    const items = (r && r.value) ? r.value : (Array.isArray(r) ? r : []);
    if (!items.length) { out[name] = { found: false }; continue; }
    const it = items[0];
    const fpUuid = it.footprintUuid || (it.footprint && it.footprint.uuid);
    const rec = { name: it.name, supplierId: it.supplierId, fp: it.footprintName, fpUuid: fpUuid, symBBox: null, pads: null };
    if (it.symbolUuid) {
      try {
        const sg = await eda.lib_Symbol.getGeometry(it.symbolUuid, lib);
        const s = (sg && sg.value) ? sg.value : sg;
        rec.symBBox = bbox(s && s.bodyBBox);
      } catch (e) { rec.symBBox = 'err'; }
    }
    if (fpUuid) {
      const g = await eda.lib_Footprint.getGeometry(fpUuid, lib);
      if (g) {
        rec.body = bbox(g.bodyBBox); rec.full = bbox(g.fullBBox); rec.courtyard = bbox(g.courtyardBBox);
        rec.padCount = (g.pads || []).length;
        rec.pads = (g.pads || []).slice(0, 6).map(p => [p.padNumber, p.layer, Math.round(p.x * 100) / 100, Math.round(p.y * 100) / 100]);
      } else rec.geo = 'undefined';
    }
    out[name] = rec;
  } catch (e) { out[name] = { error: (e && e.message) || String(e) }; }
}
return out;
