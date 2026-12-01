# -*- coding: utf-8 -*-
"""build_slider_cap.py - printed slider cap for the MSK12C02 power switch.

v3.3e, measured in mm, case frame (same as the shells):
  x  -1.0 .. 2.0    (protrudes 1.0 mm outside the left wall; wall outer x=0)
  y  12.7 .. 17.7   (5.0 wide, centred on the 6.0 long wall opening y12.2..18.2)
  z  19.4 .. 21.9   (2.5 tall, sits on the switch body top z19.4, cap top <= 22)

The cap is a closed solid with a downward pocket (1.4 x 2.7 x 1.5 deep) that
clips over the switch knob; the pocket size/depth must be checked against the
real switch before printing.
"""
import os
import sys

import numpy as np

import meshgen as m
import meshutil as mu

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "exports")
PROBE = os.path.join(HERE, "probe")

X0, X1 = -1.0, 2.0
Y0, Y1 = 12.70, 17.70
Z0, Z1 = 19.4, 21.9
R = 0.6

POCKET_X0, POCKET_X1 = 0.35, 1.75
POCKET_Y0, POCKET_Y1 = 13.85, 16.55
POCKET_Z1 = 20.9           # pocket from the bottom (z19.4) up to 20.9 (1.5 deep)


def outer():
    cx, cy = (X0 + X1) / 2.0, (Y0 + Y1) / 2.0
    return m.rrect(cx, cy, X1 - X0, Y1 - Y0, R, quad=10)


def pocket():
    return m.rect(POCKET_X0, POCKET_Y0, POCKET_X1, POCKET_Y1)


def region(z):
    if z < POCKET_Z1:
        return m.d(outer(), pocket())
    return outer()


def main():
    os.makedirs(OUT, exist_ok=True)
    levels = [Z0, POCKET_Z1, Z1]
    tris = m.mesh_solid(levels, region)
    path = os.path.join(OUT, "case_v3_3e_slider_cap.STL")
    mu.write_stl(tris, path, header="car-edc v3.3e printed slider cap (MSK12C02)")
    lo, hi = mu.bbox(tris)
    st = mu.watertight_stats(tris)
    vol = mu.volume(tris)
    print("%-12s tris=%5d size=%.3f x %.3f x %.3f vol=%6.3f cm3 "
          "open=%d nonman=%d" % ("slider_cap", len(tris), hi[0] - lo[0],
                                 hi[1] - lo[1], hi[2] - lo[2], vol / 1000.0,
                                 st["open_edges"], st["nonmanifold_edges"]))
    print("bbox lo=%s hi=%s" % (np.round(lo, 3), np.round(hi, 3)))
    rep = dict(path=path, n_tri=int(len(tris)),
               size=[round(float(v), 3) for v in (hi - lo)],
               volume_cm3=round(vol / 1000.0, 3), watertight=st,
               outer={"x": [X0, X1], "y": [Y0, Y1], "z": [Z0, Z1], "corner_r": R},
               pocket={"x": [POCKET_X0, POCKET_X1], "y": [POCKET_Y0, POCKET_Y1],
                       "depth": round(POCKET_Z1 - Z0, 3), "open": "-z"},
               note="pocket clips over the MSK12C02 knob; knob height/travel "
                    "to be confirmed on the real switch before printing")
    import json
    with open(os.path.join(PROBE, "build_v3_3e_cap_report.json"), "w",
              encoding="utf-8") as f:
        json.dump(rep, f, ensure_ascii=False, indent=1)
    print("report ->", os.path.join(PROBE, "build_v3_3e_cap_report.json"))


if __name__ == "__main__":
    main()
