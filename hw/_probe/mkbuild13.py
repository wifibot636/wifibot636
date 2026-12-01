# -*- coding: utf-8 -*-
import io, re

src = io.open(r"E:\6_harness\car-edc\hw\_probe\build12.js", encoding="utf-8").read()
n = 0
def rep(old, new, cnt=1):
    global src, n
    assert src.count(old) >= 1, "MISSING: " + old[:80]
    src = src.replace(old, new, cnt); n += 1

# 1) device table additions
rep("  DW01: 'DW01A_C18164398', FET: 'FS8205A', LM66: 'LM66100DCKR', SS14: 'SS14_C53058726',",
    "  DW01: 'DW01A_C18164398', FET: 'FS8205A', LM66: 'LM66100DCKR', SS14: 'SS14_C53058726',\n"
    "  FPC: 'HC-FPC-0.5-8P-FH20', PNP: 'SS8550H', R10R: 'QR0603J10R0P05Z',")

# 2) REF_DEV: J3 -> FPC1, add Q3/R21/C29/C30/C31, R16 value 1k
rep("  J1: D.USBC, J2: D.JST2, J3: D.HDR8, J4: D.JST2, J5: D.POGO5, JP1: D.HDR2, JP2: D.HDR2,",
    "  J1: D.USBC, J2: D.JST2, FPC1: D.FPC, J4: D.JST2, J5: D.POGO5, JP1: D.HDR2, JP2: D.HDR2,")
rep("  U1: D.MCU, U2: D.TPC, U3: D.LDO, U4: D.MAX, U5: D.DW01, U6: D.LM66, Q1: D.FET, Q2: D.PMOS,",
    "  U1: D.MCU, U2: D.TPC, U3: D.LDO, U4: D.MAX, U5: D.DW01, U6: D.LM66, Q1: D.FET, Q2: D.PMOS, Q3: D.PNP,")
rep("  R11: D.R51K, R12: D.R51K, R13: D.R100, R14: D.R2K, R15: D.R100K, R16: D.R100, R17: D.R100K, R18: D.R100K, R19: D.R100K, R20: D.R100K,",
    "  R11: D.R51K, R12: D.R51K, R13: D.R100, R14: D.R2K, R15: D.R100K, R16: D.R1K, R17: D.R100K, R18: D.R100K, R19: D.R100K, R20: D.R100K, R21: D.R10R,")
rep("  C25: D.C100N, C26: D.C100N, C27: D.C100N, C28: D.C10U",
    "  C25: D.C100N, C26: D.C100N, C27: D.C100N, C28: D.C10U, C29: D.C1U, C30: D.C100N, C31: D.C100N")

# 3) DNP empty
rep("const DNP = { J3: 1 };", "const DNP = {};")

# 4) FIXED: replace J3 spot with FPC1 and add Q3/R21/C29/C30/C31
rep("J3: [1078, 620],", "FPC1: [1040, 470], Q3: [930, 500], R21: [930, 560], C29: [1080, 400], C30: [1110, 400], C31: [980, 400],")

# 5) 3V3: FPC1 pin7 + decoupling + Q3 emitter
rep("'C12:1', 'C13:1', 'C14:1', 'R6:1', 'JP1:1', 'J3:2', 'J5:1', 'U4:4', 'D3:A', 'D4:A', 'D5:A'],",
    "'C12:1', 'C13:1', 'C14:1', 'R6:1', 'JP1:1', 'J5:1', 'U4:4', 'D3:A', 'D4:A', 'D5:A',\n"
    "    'FPC1:7', 'C29:1', 'C30:1', 'Q3:2'],")

# 6) LCD nets rewrite
rep("  LCD_SCK: ['U1:39', 'J3:3'], LCD_MOSI: ['U1:41', 'J3:4'], LCD_RST: ['U1:42', 'J3:5'], LCD_DC: ['U1:40', 'J3:6'],\n  LCD_CS: ['U1:38', 'J3:7'], LCD_BL: ['U1:43', 'R16:1'], LCD_BLK: ['R16:2', 'J3:8'],",
    "  LCD_SCK: ['U1:39', 'FPC1:6'], LCD_MOSI: ['U1:41', 'FPC1:5'], LCD_RST: ['U1:42', 'FPC1:3', 'C31:1'], LCD_DC: ['U1:40', 'FPC1:4'],\n"
    "  LCD_CS: ['U1:38', 'FPC1:8'], LCD_PWR: ['U1:43', 'R16:1'], LCD_BSW: ['R16:2', 'Q3:1'],\n"
    "  LCD_LEDA: ['Q3:3', 'R21:1'], LCD_LEDP: ['R21:2', 'FPC1:1'],")

# 7) GND pins: J3 -> FPC1 2/9/10 + decoupling + RST cap
rep("'SW6:3', 'SW7:3', 'SW9:1', 'SW10:1', 'SW8:C', 'J3:1', 'SW1:1', 'SW1:4'];",
    "'SW6:3', 'SW7:3', 'SW9:1', 'SW10:1', 'SW8:C', 'SW1:1', 'SW1:4',\n"
    "  'FPC1:2', 'FPC1:9', 'FPC1:10', 'C29:2', 'C30:2', 'C31:2'];")

# 8) block frames: insert after wiring loops, before sleep(3000)/delete pages
anchor = "  for (const e of GNDPINS) { const i = e.indexOf(':'); await stub(e.slice(0, i), e.slice(i + 1), 'GND', false); }\n"
blocks = r'''  const BLOCKS = [
    ['LCD + 背光 BACKLIGHT', ['FPC1', 'Q3', 'R21', 'R16', 'C29', 'C30', 'C31']],
    ['MCU STM32F411CEU6', ['U1', 'Y1', 'C4', 'C5', 'C6', 'C7', 'C8', 'C9', 'C10', 'C11', 'C12', 'C13', 'C14', 'C15', 'C16', 'R6', 'R7']],
    ['电源与充电 POWER & CHARGE', ['U2', 'U3', 'U6', 'Q2', 'SW1', 'R3', 'R4', 'R5', 'R13', 'R15', 'R17', 'R18', 'R19', 'C1', 'C2', 'C3', 'C19', 'C20', 'C21', 'C22', 'C27', 'C28', 'D1', 'D2']],
    ['电池保护 BATTERY PROTECT', ['U5', 'Q1', 'J2', 'R14', 'C26', 'R1', 'R2']],
    ['USB / TYPE-C', ['J1', 'R11', 'R12']],
    ['音频 AUDIO', ['U4', 'J4', 'JP2', 'C17', 'C18']],
    ['按键 KEY / INPUT', ['SW6', 'SW7', 'SW9', 'SW10', 'SW8', 'C23', 'C24', 'C25']],
    ['调试 DEBUG', ['J5', 'JP1']]
  ];
  out.blockRects = [];
  for (const bt of BLOCKS) {
    const title = bt[0], refs = bt[1];
    let box = null;
    for (const r of refs) { const q = out.rects[r]; if (!q) continue; box = box ? [Math.min(box[0], q[0]), Math.min(box[1], q[1]), Math.max(box[2], q[2]), Math.max(box[3], q[3])] : q.slice(); }
    if (!box) continue;
    const x0 = Math.max(22, box[0] - 14), y0 = Math.max(22, box[1] - 26), x1 = Math.min(1150, box[2] + 14), y1 = Math.min(800, box[3] + 14);
    try { await eda.sch_SourcePrimitiveRectangle.add(Object.assign({}, base, { x: x0, y: y0, width: x1 - x0, height: y1 - y0 })); } catch (e) { out.err.push('rect:' + title + ':' + ((e && e.message) || e)); }
    try { await eda.sch_SourcePrimitiveText.add(Object.assign({}, base, { text: title, x: x0 + 8, y: y1 - 16 })); } catch (e) { out.err.push('text:' + title + ':' + ((e && e.message) || e)); }
    out.blockRects.push([title, x0, y0, x1, y1]);
  }
  await sleep(1500);
'''
src = src.replace(anchor, anchor + blocks, 1); n += 1

# 9) export names v0.3 -> rev6
src = src.replace("_sch_v0.3", "_sch_rev6").replace("_netlist_v0.3", "_netlist_rev6").replace("_BOM_v0.3", "_BOM_rev6")
n += 1

io.open(r"E:\6_harness\car-edc\hw\_probe\build13.js", "w", encoding="utf-8", newline="\n").write(src)
print("build13.js written, replacements:", n, "bytes:", len(src))
print("sanity J3 left:", src.count("J3:"), "J3 ref count:", src.count("'J3"))
