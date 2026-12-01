# -*- coding: utf-8 -*-
import io
base = io.open(r"E:\6_harness\car-edc\hw\_probe\build13.js", encoding="utf-8").read()
s = base

# 1) margins tighter
s = s.replace("const MARGIN = 20, STUB = 16;", "const MARGIN = 12, STUB = 16;", 1)

# 2) reserved title-block area: only bottom-right corner
s = s.replace("const BLOCK = { x0: 360, y0: 0, x1: 1175, y1: 175 };",
              "const BLOCK = { x0: 855, y0: 0, x1: 1160, y1: 200 };", 1)

# 3) zones declaration after PAGE
zones = """const ZONES = [
  ['MCU STM32F411CEU6', ['U1','Y1','C4','C5','C6','C7','C8','C9','C10','C11','C12','C13','C14','C15','C16','R6','R7','R1','R2'], [25,420,300,800]],
  ['POWER & CHARGE', ['U2','U3','U6','Q2','SW1','R3','R4','R5','R15','R17','R18','R19','C1','C2','C3','C19','C20','C21','C22','C27','C28','D1','D2'], [320,420,720,800]],
  ['LCD + BACKLIGHT', ['FPC1','Q3','R21','R16','C29','C30','C31'], [740,620,1145,800]],
  ['USB / TYPE-C', ['J1','R11','R12'], [740,420,1145,600]],
  ['KEY / INPUT', ['SW6','SW7','SW9','SW10','SW8','C23','C24','C25','D3','D4','D5','R8','R9','R10'], [25,220,830,400]],
  ['AUDIO', ['U4','J4','JP2','C17','C18'], [25,25,430,200]],
  ['BATTERY PROTECT', ['U5','Q1','J2','R13','R14','C26'], [450,25,690,200]],
  ['DEBUG', ['J5','JP1'], [700,25,850,200]]
];
"""
anchor = "const PAGE = { x0: 25, y0: 25, x1: 1165, y1: 800 };"
assert anchor in s
s = s.replace(anchor, anchor + "\n" + zones, 1)

# 4) replace fixed+scan placement with zone placement
start = s.index("  // fixed")
end = s.index("  await sleep(2000);\n  geo = {};")
new_place = """  // zone-based placement (each block in its own fixed zone, largest first)
  for (const zb of ZONES) {
    const title = zb[0], list = zb[1], Z = zb[2];
    const arr = list.filter(r => REF_DEV[r] && rel[REF_DEV[r]]).sort((a, c) => (rel[REF_DEV[c]].w * rel[REF_DEV[c]].h) - (rel[REF_DEV[a]].w * rel[REF_DEV[a]].h));
    for (const ref of arr) {
      const R = rel[REF_DEV[ref]];
      let spot = null;
      for (let y = Z[1]; y <= Z[3] - R.h && !spot; y += 6) {
        for (let x = Z[0]; x <= Z[2] - R.w; x += 6) {
          const r = { x0: x, y0: y, x1: x + R.w, y1: y + R.h };
          if (okRect(r)) { spot = { x: x, y: y, r: r }; break; }
        }
      }
      if (!spot) { out.err.push('no-room ' + ref + ' ' + title); continue; }
      const ax = spot.x - R.x0, ay = spot.y - R.y0;
      if (await place(ref, ax, ay)) { rects.push(spot.r); out.rects[ref] = [Math.round(spot.r.x0), Math.round(spot.r.y0), Math.round(spot.r.x1), Math.round(spot.r.y1)]; }
    }
  }
"""
s = s[:start] + new_place + s[end:]

# 5) remove old in-try BLOCKS decl (2nd occurrence) and frames loop -> replace with zone frames + rename
i2 = s.index("  const BLOCKS = [", s.index("const ZONES = ["))
e2 = s.index("  await sleep(1500);\n", i2)
old_frames = s[i2:e2]
assert "out.blockRects" in old_frames
s = s[:i2] + s[e2:]

# rename after page deletion, then draw zone frames
marker = "  await sleep(2000);\n"
di = s.index("  if (out.placed >= 60 && out.wires >= 150) {")
mi = s.index(marker, di) + len(marker)
insert = """  try {
    await eda.dmt_EditorControl.openDocument(pageUuid);
    await sleep(1200);
    await eda.dmt_Schematic.modifySchematicPageName(pageUuid, 'P13');
    await sleep(1200);
    const pl2 = await eda.dmt_Schematic.getAllSchematicPagesInfo();
    const pl2v = pl2.value !== undefined ? pl2.value : pl2;
    const pl2a = Array.isArray(pl2v) ? pl2v : (pl2v && pl2v.items) || [];
    out.pagesAfterRename = pl2a.map(x => [x.uuid, x.name]);
    base.pageName = 'P13';
  } catch (e) { out.err.push('rename:' + ((e && e.message) || e)); }
  out.blockRects = [];
  for (const zb of ZONES) {
    const title = zb[0], Z = zb[2];
    try { await eda.sch_SourcePrimitiveRectangle.add(Object.assign({}, base, { x: Z[0], y: Z[1], width: Z[2] - Z[0], height: Z[3] - Z[1] })); } catch (e) { out.err.push('rect:' + title + ':' + ((e && e.message) || e)); }
    try { await eda.sch_SourcePrimitiveText.add(Object.assign({}, base, { text: title, x: Z[0] + 6, y: Z[3] - 14 })); } catch (e) { out.err.push('text:' + title + ':' + ((e && e.message) || e)); }
    out.blockRects.push([title, Z[0], Z[1], Z[2], Z[3]]);
  }
"""
s = s[:mi] + insert + s[mi:]

io.open(r"E:\6_harness\car-edc\hw\_probe\build13c.js", "w", encoding="utf-8", newline="\n").write(s)
print("build13c.js bytes:", len(s), "ZONES:", s.count("const ZONES = ["), "sleep ok")
