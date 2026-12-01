import io
src = io.open(r"E:\6_harness\car-edc\hw\_probe\build13.js", encoding="utf-8").read()
marker = "  await sleep(2000);\n"
di = src.index("  if (out.placed >= 60 && out.wires >= 150) {")
mi = src.index(marker, di) + len(marker)
ins = """  try {
    await eda.dmt_EditorControl.openDocument(pageUuid);
    await sleep(1200);
    await eda.dmt_Schematic.modifySchematicPageName(pageUuid, 'P13');
    await sleep(1200);
    base.pageName = 'P13';
  } catch (e) { out.err.push('rename:' + ((e && e.message) || e)); }
"""
src = src[:mi] + ins + src[mi:]
io.open(r"E:\6_harness\car-edc\hw\_probe\build13d.js", "w", encoding="utf-8", newline="\n").write(src)
print("ok")