# -*- coding: utf-8 -*-
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
p = r"E:\6_harness\car-edc\hw\_pilot\pins.txt"
raw = open(p, encoding='utf-8').read()
for key in ("## U2 ", "## U4 ", "## U6 ", "## U5 ", "## FPC1 ", "## U3 ", "## SW8 ", "## J1 ", "## U1 "):
    i = raw.find(key)
    j = raw.find("## ", i + 5)
    print("=== " + key.strip())
    print(raw[i:j if j > 0 else i+2000])
    print()
