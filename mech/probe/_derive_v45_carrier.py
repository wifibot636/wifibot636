# -*- coding: utf-8 -*-
"""_derive_v45_carrier.py - build_carrier_v4_4.py -> build_carrier_v4_5.py.

v4.5 carrier: outer 36.6 x 19.7, 0.9 thick (z18.20-19.10), 0.3 deep foam
recess (z18.80-19.10) so a 0.3 compressed foam ring sits proud at 19.10-19.40.
"""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = os.path.join(HERE, "build_carrier_v4_4.py")
dst = os.path.join(HERE, "build_carrier_v4_5.py")
s = io.open(src, encoding="utf-8").read()


def sub(old, new, count=1):
    global s
    assert old in s, "NOT FOUND: " + old[:70]
    s = s.replace(old, new, count)


sub("W, H = 36.4, 19.5", "W, H = 36.6, 19.7")
sub("Z0, Z1 = 18.2, 19.40", "Z0, Z1 = 18.2, 19.10")
sub("RECESS_Z0 = 18.9      # foam recess floor",
    "RECESS_Z0 = 18.80     # foam recess floor (0.30 deep)")
sub('"draft_carrier_v4_4.STL"', '"draft_carrier_v4_5.STL"')
sub('EXP = os.path.join(HERE, "exports", "_draft_v4_4")',
    'EXP = os.path.join(HERE, "exports", "_draft_v4_5")')
sub('draft_build_v4_4_carrier_report.json',
    'draft_build_v4_5_carrier_report.json')
sub('"version": "v4.4-carrier-frame"', '"version": "v4.5-carrier-frame-0.9"')
sub('"screw": "M2x3.5 self-tapping from below; CB dia3.6x0.5, hole dia2.2, post pilot dia1.6"',
    '"screw": "M2x4 self-tapping from below; CB dia3.6x0.5, hole dia2.2, post pilot dia1.6"')

io.open(dst, "w", encoding="utf-8", newline="\n").write(s)
print("wrote", dst, len(s), "chars")
