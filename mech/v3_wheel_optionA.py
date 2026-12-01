"""v3_wheel_optionA.py - paper check of "dial on the deck front face" (option A).

Assume the SIQ-02FVS3 encoder is mounted on the PCB FRONT (deck surface):
  body 11.1 x 10 (worst case) at z 18..20, dial disc dia 14.5 x 2.0 at z 20..22.
We look for a body position inside the open deck area that clears the other
deck components, then check the disc (which may overhang the 1.5 mm deck rim
because the rim only reaches z 19.5 in that area).
"""
from shapely.geometry import box, Point
from shapely.ops import unary_union

DECK = box(2.5, 2.5, 57.5, 16.5)
MSW = [box(14 - 6.4, 7 - 2.9, 14 + 6.4, 7 + 2.9),
       box(46 - 6.4, 7 - 2.9, 46 + 6.4, 7 + 2.9)]
TACT = [box(24 - 2.55, 10.0, 24 + 2.55, 15.1),
        box(36 - 2.55, 10.0, 36 + 2.55, 15.1)]
OBST = unary_union(MSW + TACT)
R_DIAL = 7.25

print("deck opening: x 2.5..57.5 (55)  y 2.5..16.5 (14)")
print("obstacle bbox:", OBST.bounds)
free_right = box(52.4, 2.5, 57.5, 16.5)
print("free strip right of the brake switch: 5.1 mm wide -> encoder body 11.1/10 does NOT fit")
for name, (bx, by) in (("body 11.1 along x", (11.1, 10.0)),
                       ("body 10 along x", (10.0, 11.1))):
    need = box(0, 0, bx, by)
    ok_inside_deck = DECK.contains(box(57.5 - bx, 16.5 - by, 57.5, 16.5))
    print("%-18s needs %.1f x %.1f mm; fits at the deck top-right corner: %s"
          % (name, bx, by, ok_inside_deck))
best = (57.5 - 5.55, 3.25 + 5.0)     # body inner end = 46.4, centred y = 8.25
body = box(best[0] - 5.55, best[1] - 5.0, best[0] + 5.55, best[1] + 5.0)
print("\ncandidate encoder body  : x %.2f..%.2f  y %.2f..%.2f"
      % (body.bounds[0], body.bounds[2], body.bounds[1], body.bounds[3]))
print("  overlaps brake switch  : %s" % body.intersects(MSW[1]))
print("  overlaps throttle sw   : %s" % body.intersects(MSW[0]))
print("  overlaps tacts         : %s" % body.intersects(unary_union(TACT)))
disc = Point(best).buffer(R_DIAL, quad_segs=48)
print("dial disc (z20..22)     : x %.2f..%.2f  y %.2f..%.2f"
      % (disc.bounds[0], disc.bounds[2], disc.bounds[1], disc.bounds[3]))
print("  disc inside 60 mm body width : %s (x_max %.2f <= 60)"
      % (disc.bounds[2] <= 60.0, disc.bounds[2]))
print("  disc over deck opening       : x +%.2f / y +%.2f (overhang is above the "
      "1.5 mm rim, rim top z19.5 < disc bottom z20 -> no shell cut needed)"
      % (max(0.0, disc.bounds[2] - 57.5), max(0.0, disc.bounds[3] - 16.5)))
print("  disc vs screen module (x10..50, y>=16.25): %s"
      % ("OK" if disc.bounds[3] < 16.25 or disc.bounds[0] > 50.0 else "CHECK"))

print("\nhand layout needed on the PCB front:")
print("  throttle sw  case(14, 7)  = board(-16,-13)   stays")
print("  brake sw     case(46, 7)  = board(16,-13)    MUST MOVE (encoder body)")
print("    -> e.g. case(34, 6) = board(4,-14), lever swing to y 9 still clear of the tacts")
print("  start/mode   case(24,12.5)/(36,12.5)         stay")
print("  encoder      case(51.95, 8.25) = board(21.95,-11.75), body x46.4..57.5")
print("               dial centre case(51.95, 8.25), board(21.95,-11.75)")
