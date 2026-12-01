import io, re, sys

src = r'E:\6_harness\car-edc\hw\_probe\build9b.js'
dst = r'E:\6_harness\car-edc\hw\_probe\build9c.js'
s = io.open(src, encoding='utf-8').read()

def rep(old, new, count=1):
    global s
    if old not in s:
        print('MISS:', old[:70]); sys.exit(1)
    s = s.replace(old, new, count)

# 1) device table: new SW1 + PMOS
rep("SLIDE: 'SS12D00G3_C50377147'", "SLIDE: 'MSK12C02', PMOS: 'AO3401A_P'")
# 2) REF_DEV: add Q2
rep("U6: D.LM66, Q1: D.FET,", "U6: D.LM66, Q1: D.FET, Q2: D.PMOS,")
# 3) add R20
rep("R19: D.R100K,", "R19: D.R100K, R20: D.R100K,")
# 4) VSYS: remove SW1:3 -> Q2:2 + R20:2
rep("'U6:6', 'SW1:3',", "'U6:6', 'Q2:2', 'R20:2',")
# 5) SYS: SW1:1 -> Q2:3
rep("SYS: ['SW1:1', 'U3:1'", "SYS: ['Q2:3', 'U3:1'")
# 6) new GATE net after SYS line
rep("'C19:1', 'C20:1'],", "'C19:1', 'C20:1'],\n  GATE: ['SW1:2', 'Q2:1', 'R20:1'],")
# 7) GND pins: SW1 throw + mounting leg
rep("'SW8:C', 'J3:1', 'SW12:3', 'SW13:3'];", "'SW8:C', 'J3:1', 'SW12:3', 'SW13:3', 'SW1:1', 'SW1:4'];")

io.open(dst, 'w', encoding='utf-8', newline='').write(s)
print('written', dst, len(s))
