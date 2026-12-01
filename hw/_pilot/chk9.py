# -*- coding: utf-8 -*-
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
p = r"E:\6_harness\car-edc\hw\_pilot\pins.txt"
raw = open(p, encoding='utf-8').read()
for key in ("## D1 ", "## D2 ", "## R16 ", "## R21 ", "## Q3 ", "## SW1 ", "## SW6 ", "## Y1 ", "## C15 ", "## J5 ", "## JP1 ", "## J2 ", "## J4 "):
    i = raw.find(key)
    j = raw.find("## ", i + 5)
    print("=== " + key.strip())
    print(raw[i:j if j > 0 else i+1500].strip())
    print()
