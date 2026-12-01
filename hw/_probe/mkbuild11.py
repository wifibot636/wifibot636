import io
src = r"E:\6_harness\car-edc\hw\_probe\build10.js"
dst = r"E:\6_harness\car-edc\hw\_probe\build11.js"
s = io.open(src, encoding="utf-8").read()
pairs = [
    ("J1: D.USBC, J2: D.JST2, J3: D.HDR8, J4: D.JST2, J5: D.POGO5, J6: D.HDR2, JP1: D.HDR2, JP2: D.HDR2,",
     "J1: D.USBC, J2: D.JST2, J3: D.HDR8, J4: D.JST2, J5: D.POGO5, JP1: D.HDR2, JP2: D.HDR2,"),
    ("SW6: D.TACT, SW7: D.TACT, SW9: D.MICRO, SW10: D.MICRO, SW11: D.TOGGLE,",
     "SW6: D.TACT, SW7: D.TACT, SW9: D.MICRO, SW10: D.MICRO,"),
    ("const DNP = { SW11: 1, J6: 1, J3: 1 };", "const DNP = { J3: 1 };"),
    ("BTN_START: ['U1:2', 'SW6:1', 'C25:1'], BTN_MODE: ['U1:29', 'SW7:1', 'SW11:1'],",
     "BTN_START: ['U1:2', 'SW6:1', 'C25:1'], BTN_MODE: ['U1:29', 'SW7:1'],"),
    ("ENC_A: ['U1:16', 'SW8:A'], ENC_B: ['U1:17', 'SW8:B'], ENC_SW: ['U1:18', 'SW8:S', 'SW11:3'],",
     "ENC_A: ['U1:16', 'SW8:A'], ENC_B: ['U1:17', 'SW8:B'], ENC_SW: ['U1:18', 'SW8:S'],"),
    ("  HALL_PA4: ['U1:14', 'J6:1'], HALL_PA5: ['U1:15', 'J6:2']\n", ""),
    ("'SW6:3', 'SW7:3', 'SW9:1', 'SW10:1', 'SW11:2', 'SW8:C', 'J3:1', 'SW1:1', 'SW1:4'];",
     "'SW6:3', 'SW7:3', 'SW9:1', 'SW10:1', 'SW8:C', 'J3:1', 'SW1:1', 'SW1:4'];"),
    ("_v0.3", "_v0.3"),
]
for a, b in pairs:
    if a not in s:
        raise SystemExit("MISS: " + a[:60])
    s = s.replace(a, b)
# remove trailing comma if HALL removed before following line
s = s.replace("ENC_SW: ['U1:18', 'SW8:S'],\n", "ENC_SW: ['U1:18', 'SW8:S'],\n")
io.open(dst, "w", encoding="utf-8", newline="\n").write(s)
print("written", len(s))
