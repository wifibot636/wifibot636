# -*- coding: utf-8 -*-
# generate build13b.js: P13 rev6 with zone-based (per-block) placement + block frames
import io

src = io.open(r"E:\6_harness\car-edc\hw\_probe\build13.js", encoding="utf-8").read()

# ---- 1) add BLOCKS (title, refs, zone[x0,y0,x1,y1]) after GNDPINS ----
blocks_decl = """const BLOCKS = [
  ['LCD + BACKLIGHT', ['FPC1','Q3','R21','R16','C29','C30','C31'], [25,178,230,372]],
  ['MCU STM32F411CEU6', ['U1','Y1','C4','C5','C6','C7','C8','C9','C10','C11','C12','C13','C14','C15','C16','R6','R7','R1','R2'], [25,382,430,800]],
  ['POWER & CHARGE', ['U2','U3','U6','Q2','SW1','R3','R4','R5','R15','R17','R18','R19','C1','C2','C3','C19','C20','C21','C22','C27','C28','D1','D2'], [440,382,1150,800]],
  ['BATTERY PROTECT', ['U5','Q1','J2','R13','R14','C26'], [240,178,430,372]],
  ['USB / TYPE-C', ['J1','R11','R12'], [440,178,725,372]],
  ['AUDIO', ['U4','J4','JP2','C17','C18'], [735,178,935,372]],
  ['DEBUG', ['J5','JP1'], [945,178,1150,372]],
  ['KEY / INPUT', ['SW6','SW7','SW9','SW10','SW8','C23','C24','C25','D3','D4','D5','R8','R9','R10'], [25,22,840,172]]
];
const blockOf = {};
for (const b of BLOCKS) for (const r of b[1]) blockOf[r] = b[0];
"""
anchor = "const PAGE = { x0: 25, y0: 25, x1: 1165, y1: 800 };"
assert anchor in src
src = src.replace(anchor, anchor + "\n" + blocks_decl, 1)

# ---- 2) replace fixed/scan placement with zone placement ----
start = src.index("  // fixed")
end = src.index("  await sleep(2000);\n  geo = {};")
new_place = """  // zone-based placement: each block gets its own zone, biggest parts first
  for (const b of BLOCKS) {
    const title = b[0], list = b[1], Z = b[2];
    const arr = list.filter(r => REF_DEV[r] && rel[REF_DEV[r]]).sort((a, c) => (rel[REF_DEV[c]].w * rel[REF_DEV[c]].h) - (rel[REF_DEV[a]].w * rel[REF_DEV[a]].h));
    for (const ref of arr) {
      const R = rel[REF_DEV[ref]];
      let spot = null;
      for (let y = Z[1]; y <= Z[3] - R.h && !spot; y += 8) {
        for (let x = Z[0]; x <= Z[2] - R.w; x += 8) {
          const r = { x0: x, y0: y, x1: x + R.w, y1: y + R.h };
          if (okRect(r)) { spot = { x: x, y: y, r: r }; break; }
        }
      }
      if (!spot) { out.err.push('no-room ' + ref + ' in ' + title); continue; }
      const ax = spot.x - R.x0, ay = spot.y - R.y0;
      if (await place(ref, ax, ay)) { rects.push(spot.r); out.rects[ref] = [Math.round(spot.r.x0), Math.round(spot.r.y0), Math.round(spot.r.x1), Math.round(spot.r.y1)]; }
    }
  }
"""
src = src[:start] + new_place + src[end:]

# ---- 3) replace frames-from-bbox with frames = zones ----
fstart = src.index("  out.blockRects = [];")
fend = src.index("  await sleep(1500);\n", fstart)
new_frames = """  out.blockRects = [];
  for (const b of BLOCKS) {
    const title = b[0], Z = b[2];
    try { await eda.sch_SourcePrimitiveRectangle.add(Object.assign({}, base, { x: Z[0] - 6, y: Z[1] - 20, width: (Z[2] - Z[0]) + 12, height: (Z[3] - Z[1]) + 26 })); } catch (e) { out.err.push('rect:' + title + ':' + ((e && e.message) || e)); }
    try { await eda.sch_SourcePrimitiveText.add(Object.assign({}, base, { text: title, x: Z[0] + 2, y: Z[3] + 2 })); } catch (e) { out.err.push('text:' + title + ':' + ((e && e.message) || e)); }
    out.blockRects.push([title, Z[0], Z[1], Z[2], Z[3]]);
  }
"""
src = src[:fstart] + new_frames + src[fend:]

# ---- 4) export names rev6 -> rev6 (keep), output page name will be P13 ----
io.open(r"E:\6_harness\car-edc\hw\_probe\build13b.js", "w", encoding="utf-8", newline="\n").write(src)
print("build13b.js bytes:", len(src))
