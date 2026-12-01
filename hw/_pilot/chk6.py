# -*- coding: utf-8 -*-
import re, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

p = r"E:\6_harness\car-edc\hw\_pilot\pins.txt"
lines = open(p, encoding='utf-8').read().split(" | ")
cur = None
want = {"D1","D3","D4","D5","D6","U2","U4","U6","U5","Q3","Q2","JP2","SW8","J1","FPC1","Y1","U3","SW1","J5"}
for ln in lines:
    ln = ln.strip()
    m = re.match(r"## (\S+) device=(\S*) fp=.*pins=(\d+)", ln)
    if m:
        cur = m.group(1)
        if cur in want:
            print("\n## %-5s fp=%s" % (cur, "?"))
        continue
    m2 = re.match(r"^(\S+)\s+(\S+)?\s*\s*net=(\S+) nc=(\w+)", ln)
    if m2 and cur in want:
        print("   pin %-4s name=%-14s net=%-12s nc=%s" % (m2.group(1), (m2.group(2) or "?"), m2.group(3), m2.group(4)))
