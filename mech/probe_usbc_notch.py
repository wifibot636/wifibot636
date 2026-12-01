# -*- coding: utf-8 -*-
"""probe_usbc_notch.py - structural feasibility probe for the J1 board notch.

Checks the v3.3e back shell with ray casting at the locations that matter:
  * inside the 55x35 PCB pocket at the J1 area (should be VOID in z16.4..18)
  * the 1.5 mm pocket rim around the PCB (should be SOLID)
  * below the PCB pocket (cavity, should be VOID down to the back plate)
  * back plate (SOLID)
Also reports the minimum free height under the board at the notch area.
"""
import os

import numpy as np

import meshutil as mu

HERE = os.path.dirname(os.path.abspath(__file__))
BACK = os.path.join(HERE, "exports", "case_v3_3e_back_shell.STL")
FRONT = os.path.join(HERE, "exports", "case_v3_3e_front_shell.STL")

back = mu.read_stl(BACK)
front = mu.read_stl(FRONT)

points = [
    # (name, x, y, z, expected)
    ("pocket J1 area (inside PCB footprint)", 5.0, 6.5, 17.2, "void"),
    ("pocket J1 area upper (y=11.0)", 5.0, 11.0, 17.2, "void"),
    ("pocket rim left of PCB (x=2.0)", 2.0, 6.5, 17.2, "solid"),
    ("pocket rim below PCB (y=2.0)", 5.0, 2.0, 17.2, "solid"),
    ("cavity under J1 (z=15.0)", 5.0, 6.5, 15.0, "void"),
    ("cavity under J1 (z=12.0)", 5.0, 6.5, 12.0, "void"),
    ("cavity under J1 (z=8.0)", 5.0, 6.5, 8.0, "void"),
    ("cavity under J1 (z=4.0)", 5.0, 6.5, 4.0, "void"),
    ("cavity under J1 (z=2.2)", 5.0, 6.5, 2.2, "void"),
    ("back plate under J1 (z=0.7)", 5.0, 6.5, 0.7, "solid"),
    ("battery left edge x=8.2", 8.2, 20.0, 12.0, "void"),
    ("left wall inner face x=1.7", 1.7, 6.5, 17.2, "solid"),
    ("left wall outer x=0.5", 0.5, 6.5, 17.2, "solid"),
]

print("%-38s %-10s %-12s %s" % ("location", "x,y,z", "inside?", "expected"))
bad = 0
for name, x, y, z, exp in points:
    inside = mu.inside_point(back, (x, y, z))
    got = "solid" if inside else "void"
    ok = "OK" if got == exp else "** MISMATCH **"
    if got != exp:
        bad += 1
    print("%-38s %-10s %-12s %s %s" %
          (name, "%.1f,%.1f,%.1f" % (x, y, z), got, exp, ok))

# vertical free height under the board at the notch area: scan z down from 16.3
for (x, y) in [(5.0, 6.5), (7.0, 6.5), (4.0, 10.0)]:
    z = 16.3
    while z > 0.0 and not mu.inside_point(back, (x, y, z)):
        z -= 0.1
    print("free height under board at (%.1f,%.1f): from z16.3 down to z%.1f"
          % (x, y, z))

# front shell above the board in the deck area (should be open at y2.5..16.5)
print("\nfront shell above PCB (deck area, should be void):")
for (x, y, z) in [(5.0, 6.5, 18.6), (5.0, 6.5, 18.1), (30.0, 6.5, 18.6)]:
    print("  (%.1f,%.1f,%.1f) -> %s" % (x, y, z,
          "solid" if mu.inside_point(front, (x, y, z)) else "void"))

# report the PCB pocket bounds used by the shell
print("\nback shell bbox", np.round(mu.bbox(back)[0], 3), np.round(mu.bbox(back)[1], 3))
print("mismatches:", bad)
