# -*- coding: utf-8 -*-
import io
p = r"E:\6_harness\car-edc\hw\_probe\build13b.js"
src = io.open(p, encoding="utf-8").read()

# cut frames loop
fs = src.index("  out.blockRects = [];")
fe = src.index("  await sleep(1500);\n", fs)
frames = src[fs:fe]
src = src[:fs] + src[fe:]

# locate deletion block end: the sleep(2000) after oldPages deletion
marker = "  await sleep(2000);\n"
di = src.index("  if (out.placed >= 60 && out.wires >= 150) {")
mi = src.index(marker, di) + len(marker)
insert = """
  // rename the new page to P13 (deliverable naming), then draw block frames
  try {
    await eda.dmt_EditorControl.openDocument(pageUuid);
    await sleep(1200);
    const rn = await eda.dmt_Schematic.modifySchematicPageName(pageUuid, 'P13');
    out.renamed = (rn && (rn.value !== undefined ? rn.value : rn));
    await sleep(1200);
    const pl2 = await eda.dmt_Schematic.getAllSchematicPagesInfo();
    const pl2v = pl2.value !== undefined ? pl2.value : pl2;
    const pl2a = Array.isArray(pl2v) ? pl2v : (pl2v && pl2v.items) || [];
    out.pagesAfterRename = pl2a.map(x => [x.uuid, x.name]);
    base.pageName = 'P13';
  } catch (e) { out.err.push('rename:' + ((e && e.message) || e)); }
"""
src = src[:mi] + insert + frames + src[mi:]
io.open(p, "w", encoding="utf-8", newline="\n").write(src)
print("patched bytes:", len(src))
print("order ok:", src.index("out.blockRects") > src.index("modifySchematicPageName"))
