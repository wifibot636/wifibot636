# -*- coding: utf-8 -*-
import re, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

p = r"E:\6_harness\car-edc\hw\_pilot\pins.txt"
raw = open(p, encoding='utf-8').read()
for key in ("## D3 ", "## D4 ", "## JP2 "):
    i = raw.find(key)
    print("=== ", key, i)
    print(raw[i:i+700].replace('\n', '\\n'))
    print()
