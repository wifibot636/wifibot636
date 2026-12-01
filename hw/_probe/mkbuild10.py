import re, io, sys

src = r"E:\6_harness\car-edc\hw\_probe\build9c.js"
dst = r"E:\6_harness\car-edc\hw\_probe\build10.js"
s = io.open(src, encoding="utf-8").read()

# 1) remove SW2/SW3/SW12/SW13 lines from REF_DEV
s = s.replace("  SW2: D.TACT, SW3: D.TACT, SW6: D.TACT, SW7: D.TACT, SW9: D.MICRO, SW10: D.MICRO, SW11: D.TOGGLE,\n  SW12: D.TACT, SW13: D.TACT,\n",
              "  SW6: D.TACT, SW7: D.TACT, SW9: D.MICRO, SW10: D.MICRO, SW11: D.TOGGLE,\n")
# 2) DNP: keep J3 out of BOM (physical header not fitted), SW11/J6 DNP
s = s.replace("const DNP = { SW2: 1, SW3: 1, SW11: 1, J6: 1, SW12: 1, SW13: 1 };",
              "const DNP = { SW11: 1, J6: 1, J3: 1 };")
# 3) NETS cleanup
s = s.replace("  BTN_TURN_L: ['U1:20', 'SW2:1'], BTN_TURN_R: ['U1:19', 'SW3:1'],\n", "")
s = s.replace("  BTN_THROTTLE: ['U1:21', 'SW9:2', 'C23:1', 'SW12:1'], BTN_BRAKE: ['U1:27', 'SW10:2', 'C24:1', 'SW13:1'],",
              "  BTN_THROTTLE: ['U1:21', 'SW9:2', 'C23:1'], BTN_BRAKE: ['U1:27', 'SW10:2', 'C24:1'],")
# 4) GNDPINS cleanup
s = s.replace("  'SW2:3', 'SW3:3', 'SW6:3', 'SW7:3', 'SW9:1', 'SW10:1', 'SW11:2', 'SW8:C', 'J3:1', 'SW12:3', 'SW13:3', 'SW1:1', 'SW1:4'];",
              "  'SW6:3', 'SW7:3', 'SW9:1', 'SW10:1', 'SW11:2', 'SW8:C', 'J3:1', 'SW1:1', 'SW1:4'];")

# sanity
for bad in ["SW2", "SW3", "SW12", "SW13"]:
    if bad in s:
        left = [ln for ln in s.splitlines() if bad in ln]
        raise SystemExit("leftover %s: %s" % (bad, left[:3]))

io.open(dst, "w", encoding="utf-8").write(s)
print("wrote", dst, len(s), "bytes")
