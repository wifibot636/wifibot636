# -*- coding: utf-8 -*-
"""build_slider_cap_v33g.py - DRAFT printed slider cap + inner arm for MSK12C02.

Lead m03005 decision "A": cap body keeps the approved envelope, plus an
integrated inner arm that reaches the switch knob at case x=4.8.

case frame (mm), left wall outer face x = 0:
  cap body   x -1.0 .. 2.0   protrudes 1.0 outside the wall
  cap body   y 12.2 .. 16.2   (4.0 long -> 4.0 + 2.0 travel = 6.0 opening)
  cap body   z 19.4 .. 21.3   (1.9 tall, top wall above pocket = 0.50)
  root rib   x  2.0 .. 2.6    full height 19.4..21.3 (anti-snap gusset)
  arm        x  2.0 .. 3.6    z 19.4..20.6 (1.2 thick), y 12.95..15.45
  knob boss  x  3.6 .. 5.8    z 19.4..21.3, y 12.55..15.85, corner R0.3
  pocket     x 4.10 .. 5.30   y 12.85..15.55, depth 1.4 (z19.4..20.8)
             -> pocket depth / knob height still PENDING hw data

This is a DRAFT (pocket 1.4 is a placeholder until the real knob height,
cross-section and travel are confirmed).  The final v3.3g cap is released
together with the v3.3g shells once hw sends the data.
"""
import json
import os

import numpy as np

import meshgen as m
import meshutil as mu

HERE = os.path.dirname(os.path.abspath(__file__))
PROBE = os.path.join(HERE, "probe")

# cap body
CX0, CX1 = -1.0, 2.0
CY0, CY1 = 12.2, 16.2
CZ0, CZ1 = 19.4, 21.3
CR = 0.6

# root rib / arm / boss
RIB_X0, RIB_X1 = 2.0, 2.6
RIB_Y0, RIB_Y1 = 12.85, 15.55
ARM_X1 = 3.6
ARM_Y0, ARM_Y1 = 12.95, 15.45
ARM_Z1 = 20.6
BOSS_CX, BOSS_CY = 4.7, 14.2
BOSS_W, BOSS_H, BOSS_R = 2.2, 3.3, 0.3
POCKET_X0, POCKET_X1 = 4.10, 5.30
POCKET_Y0, POCKET_Y1 = 12.85, 15.55
POCKET_Z1 = 20.8        # 1.4 deep from CZ0 (pending real knob height)
Z_SPLIT_ARM = ARM_Z1


def cap():
    return m.rrect((CX0 + CX1) / 2.0, (CY0 + CY1) / 2.0,
                   CX1 - CX0, CY1 - CY0, CR, quad=10)


def rib():
    return m.rect(RIB_X0, RIB_Y0, RIB_X1, RIB_Y1)


def arm():
    return m.rect(RIB_X0, ARM_Y0, ARM_X1, ARM_Y1)


def boss():
    return m.rrect(BOSS_CX, BOSS_CY, BOSS_W, BOSS_H, BOSS_R, quad=8)


def pocket():
    return m.rect(POCKET_X0, POCKET_Y0, POCKET_X1, POCKET_Y1)


def region(z):
    body = m.u(cap(), rib(), boss())
    if z < Z_SPLIT_ARM:
        body = m.u(body, arm())
    if z < POCKET_Z1:
        body = m.d(body, pocket())
    return body


def main():
    levels = [CZ0, Z_SPLIT_ARM, POCKET_Z1, CZ1]
    tris = m.mesh_solid(levels, region)
    path = os.path.join(PROBE, "draft_v3_3g_slider_cap.STL")
    mu.write_stl(tris, path, header="car-edc v3.3g DRAFT slider cap + arm (MSK12C02)")
    lo, hi = mu.bbox(tris)
    st = mu.watertight_stats(tris)
    vol = mu.volume(tris)
    print("%-14s tris=%5d size=%.3f x %.3f x %.3f vol=%6.3f cm3 open=%d nonman=%d"
          % ("draft_cap", len(tris), hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2],
             vol / 1000.0, st["open_edges"], st["nonmanifold_edges"]))
    print("bbox lo=%s hi=%s" % (np.round(lo, 3), np.round(hi, 3)))
    rep = dict(
        path=path, status="DRAFT pending MSK12C02 knob data", n_tri=int(len(tris)),
        size=[round(float(v), 3) for v in (hi - lo)],
        volume_cm3=round(vol / 1000.0, 3), watertight=st,
        cap_body=dict(x=[CX0, CX1], y=[CY0, CY1], z=[CZ0, CZ1], corner_r=CR,
                      protrude_x=1.0),
        root_rib=dict(x=[RIB_X0, RIB_X1], y=[RIB_Y0, RIB_Y1], z=[CZ0, CZ1],
                      note="anti-snap gusset behind the cap face (step, not a fillet)"),
        arm=dict(x=[RIB_X0, ARM_X1], y=[ARM_Y0, ARM_Y1], z=[CZ0, ARM_Z1],
                 thickness=round(ARM_Z1 - CZ0, 3)),
        knob_boss=dict(x=[BOSS_CX - BOSS_W / 2.0, BOSS_CX + BOSS_W / 2.0],
                       y=[BOSS_CY - BOSS_H / 2.0, BOSS_CY + BOSS_H / 2.0],
                       z=[CZ0, CZ1], corner_r=BOSS_R,
                       note="thickened around the pocket, top wall 0.50"),
        pocket=dict(x=[POCKET_X0, POCKET_X1], y=[POCKET_Y0, POCKET_Y1],
                    depth=round(POCKET_Z1 - CZ0, 3), wall_x=0.5, wall_y=0.3,
                    top_wall=round(CZ1 - POCKET_Z1, 3), opens="-z",
                    pending="depth 1.4 is a placeholder until knob height is measured"),
        print_orientation="cap top face (z=21.3) on the bed, pocket opens up",
        reach=dict(knob_center_x=4.8, cap_inner_end_x=CX1, arm_reach_x=ARM_X1,
                   boss_inner_x=BOSS_CX + BOSS_W / 2.0),
    )
    rp = os.path.join(PROBE, "build_v3_3g_cap_draft_report.json")
    with open(rp, "w", encoding="utf-8") as f:
        json.dump(rep, f, ensure_ascii=False, indent=1)
    print("report ->", rp)


if __name__ == "__main__":
    main()
