"""v3_wheel_options.py - paper analysis of the two dial placements (no modelling).

Option B (current v3.1): dial flat UNDER the PCB, rim out through the RIGHT wall.
Option A (user hint "steering wheel, same plane as the switch"): dial flat ON the
PCB front (deck plane), axis z, total height 4 mm -> dial top at z 22.

For option A we check whether a 14.5 mm dial (plus 0.3 clearance) can be placed
inside the open deck area x2.5..57.5 / y2.5..16.5 without hitting the existing
deck components (2 microswitches, 2 tacts) and the screen module, and whether
the encoder body (11.1 x 10 worst case) still lands on the PCB.
"""
import numpy as np
from shapely.geometry import box, Point
from shapely.ops import unary_union

W, H = 60.0, 40.0
DECK = box(2.5, 2.5, 57.5, 16.5)              # open deck area (front shell)
PCB = box(2.5, 2.5, 57.5, 37.5)               # 55 x 35 board footprint
SCREEN = box(10.0, 16.25, 50.0, 38.25)        # screen module 40 x 22

MSW = [box(14 - 6.4, 7 - 2.9, 14 + 6.4, 7 + 2.9),
       box(46 - 6.4, 7 - 2.9, 46 + 6.4, 7 + 2.9)]
TACT = [box(24 - 2.55, 12.5 - 2.55, 24 + 2.55, 12.5 + 2.55),
        box(36 - 2.55, 12.5 - 2.55, 36 + 2.55, 12.5 + 2.55)]
LEVER = [box(14 - 1.5, 7 - 1.5, 14 + 1.5, 7 + 1.5),
         box(46 - 1.5, 7 - 1.5, 46 + 1.5, 7 + 1.5)]
OBST = unary_union(MSW + TACT + LEVER)

R_DIAL = 7.25
CLR = 0.30
R_KEEP = R_DIAL + CLR                          # dial + clearance radius
R_ENC = 0.5 * np.hypot(11.1, 10.0)             # half-diagonal of encoder body


def feasible_centers(region, r, step=0.25):
    out = []
    xs = np.arange(region.bounds[0] + r, region.bounds[2] - r + 1e-9, step)
    ys = np.arange(region.bounds[1] + r, region.bounds[3] - r + 1e-9, step)
    for x in xs:
        for y in ys:
            disc = Point(x, y).buffer(r, quad_segs=24)
            if region.contains(disc):
                out.append((round(float(x), 2), round(float(y), 2)))
    return out


def main():
    print("=== option A: dial on the PCB front (deck plane) ===")
    deck_keep = DECK.difference(OBST)
    cand = feasible_centers(deck_keep, R_KEEP)
    print("deck opening           : x %.2f..%.2f  y %.2f..%.2f  (%.1f x %.1f)"
          % (DECK.bounds[0], DECK.bounds[2], DECK.bounds[1], DECK.bounds[3],
             DECK.bounds[2] - DECK.bounds[0], DECK.bounds[3] - DECK.bounds[1]))
    print("dial keep-out radius   : %.2f (dial %.1f + %.1f)" % (R_KEEP, 2 * R_DIAL, CLR))
    print("candidate centres in the bare deck opening : %d" % len(cand))
    if cand:
        print("  x range %.2f..%.2f   y range %.2f..%.2f"
              % (min(c[0] for c in cand), max(c[0] for c in cand),
                 min(c[1] for c in cand), max(c[1] for c in cand)))
        print("  samples:", cand[:6])
    # how much would the deck opening have to grow?
    need_y = 2 * R_KEEP
    have_y = DECK.bounds[3] - DECK.bounds[1]
    print("deck opening needs      : %.1f mm clear height, has %.1f -> grow %.1f mm"
          % (need_y, have_y, max(0.0, need_y - have_y)))
    grown = box(DECK.bounds[0], DECK.bounds[1] - max(0.0, need_y - have_y), 
                DECK.bounds[2], DECK.bounds[3])
    cand_grown = feasible_centers(grown.difference(OBST), R_KEEP)
    print("if the deck opening grows downward by %.1f mm: %d candidate centres"
          % (max(0.0, need_y - have_y), len(cand_grown)))
    if cand_grown:
        print("  x range %.2f..%.2f   y range %.2f..%.2f"
              % (min(c[0] for c in cand_grown), max(c[0] for c in cand_grown),
                 min(c[1] for c in cand_grown), max(c[1] for c in cand_grown)))
        best = max(cand_grown, key=lambda c: c[0])
        print("  right-most candidate (thumb reach):", best)
    # encoder body must also fit on the PCB, clear of the deck obstacles
    pcb_keep = PCB.difference(OBST)
    enc = [c for c in cand_grown
           if pcb_keep.contains(Point(c).buffer(R_ENC, quad_segs=24))]
    print("candidates whose encoder body (half-diag %.1f) stays on the PCB: %d"
          % (R_ENC, len(enc)))
    if enc:
        print("  e.g.", enc[:6])
        best = max(enc, key=lambda c: c[0])
        pcb_x = 55.0 / 2
        print("  best centre case(%.2f,%.2f) = board(%.2f,%.2f)"
              % (best[0], best[1], best[0] - 30.0, best[1] - 20.0))
        print("  dial top z=22.0, dial disc z20..22, body z18..20")
        # dial y extents vs screen module
        print("  dial disc y %.2f..%.2f  (screen module starts y 16.25)"
              % (best[1] - R_DIAL, best[1] + R_DIAL))
    print()
    print("=== option B: current v3.1 (rim out through the right wall) ===")
    print("wall slot        : 2.6 mm high (z12.1..14.7) x 15.1 mm wide (y2.45..17.55)")
    print("local width      : 60 + 3 mm rim overhang = 63 mm on the right side")
    print("battery          : must stay clear of the rim (x_max 46.5, rim x_min 48.5)")
    print("PCB / hw         : no change (encoder stays on the board back side)")
    print("shell work left  : battery shift + report/doc only (geometry already built)")


if __name__ == "__main__":
    main()
