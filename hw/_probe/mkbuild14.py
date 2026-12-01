# -*- coding: utf-8 -*-
src = open(r"E:\6_harness\car-edc\hw\_probe\build13d.js", encoding="utf-8").read()
s = src
s = s.replace("JP1: D.HDR2, JP2: D.HDR2,", "R22: D.R10K, R23: D.R10K,")
s = s.replace("'JP1:1'", "'R22:2'")
s = s.replace("'JP1:2'", "'R22:1'")
s = s.replace("'JP2:1'", "'R23:1'")
s = s.replace("['U4', 'J4', 'JP2', 'C17', 'C18']", "['U4', 'J4', 'R23', 'C17', 'C18']")
s = s.replace("['J5', 'JP1']", "['J5', 'R22']")
s = s.replace("const DNP = {};", "const DNP = { R22: 1, R23: 1 };")
s = s.replace("'Add into BOM': 'no'", "'Add into BOM': 'no'")
s = s.replace("'P13'", "'P14'")
# add R23 ground pin
s = s.replace("const GNDPINS = [", "const GNDPINS = ['R23:2', ")
open(r"E:\6_harness\car-edc\hw\_probe\build14.js", "w", encoding="utf-8", newline="\n").write(s)
print("JP1 left:", s.count("JP1"), "JP2 left:", s.count("JP2"), "R22:", s.count("R22"), "R23:", s.count("R23"))
