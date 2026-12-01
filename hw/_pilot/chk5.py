# -*- coding: utf-8 -*-
import json, re, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

p = r"E:\6_harness\car-edc\hw\_pilot\pins.txt"
s = open(p, encoding='utf-8').read()
print("LEN", len(s))
print(s[:300].replace("\n", " | "))
# try json
try:
    d = json.loads(s)
    print("JSON ok", type(d))
except Exception as e:
    print("not json:", e)
