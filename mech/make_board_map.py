"""make_board_map.py - case <-> board coordinate map + EDA hand-off files for V3.

Frames (canonical, this file is the single source of truth):

  CASE frame  (what build_v3.py / templates use)
      origin = case front-view bottom-left corner (x=0, y=0)
      +x = to the right            (60 mm total)
      +y = up, toward the screen   (40 mm total)
      +z = toward the front face   (22 mm total; z=0 is the outer back surface)

  BOARD frame (what mech publishes to hw-eda)
      origin = board centre = case (30.0, 20.0)
      +x = same as case +x                     board_x = case_x - 30.0
      +y = same as case +y (up, toward screen)  board_y = case_y - 20.0
      +z = toward the front face; PCB FRONT side faces +z
      NO 180 deg rotation, NO mirroring between the two frames.

  EDA frame (JLC EDA style canvas: origin board top-left, +y DOWN)
      eda_x = board_x + 27.5
      eda_y = 17.5 - board_y

Outputs:
  exports/v3_case_board_map.csv      device / hole table in all three frames
  exports/v3_board_fit_for_eda.dxf   case-frame overlay DXF for hw-eda:
                                     CASE_OUTLINE, BOARD_A, BOARD_B, OPENINGS,
                                     DEVICES, KEEPOUT layers

Run: python make_board_map.py
"""
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
EXP = os.path.join(HERE, "exports")
os.makedirs(EXP, exist_ok=True)

W, H = 60.0, 40.0
BW, BH = 55.0, 35.0
CX, CY = W / 2.0, H / 2.0          # 30, 20 = board centre in case frame
BR_X, BR_Y = BW / 2.0, BH / 2.0     # 27.5, 17.5
CORNER = 3.0
BOARD_CORNER = 2.0

# --- board outline with the wheel clearance notch -------------------------
# wheel disc: case x 57..63, y 2.75..17.25, z 6.75..21.25  (r 7.25, len 6)
# -> board right edge has to be pulled back to case x = 56.0 (board x = +26.0)
#    for board y = -17.5 .. -2.5  (i.e. case y 2.5 .. 17.5)
NOTCH_X = 56.0 - CX                 # +26.0 board x
NOTCH_Y0 = 2.5 - CY                 # -17.5
NOTCH_Y1 = 17.5 - CY                # -2.5

# fallback outline (if the encoder body is mounted straddling the board edge,
# per Lead's first estimate): right edge pulled back to case x = 47
NOTCH_X_B = 47.0 - CX               # +17.0

# screen window in case frame (centre 12.75 from the top edge)
WIN_W, WIN_H = 34.5, 18.5
SCR_CY = H - 12.75                  # 27.25


def b2c(bx, by):
    return bx + CX, by + CY


def dev_table():
    """(name, case_x, case_y, side, note, size) - centres only."""
    rows = [
        ("M2 screw hole L", 4.7, 36.0, "both", "M2 through, dia 2.2", ""),
        ("M2 screw hole R", 55.3, 36.0, "both", "M2 through, dia 2.2", ""),
        ("USB-C J1", 2.5, 6.5, "edge", "mid-mount 16P on board left edge, "
         "opening in case left wall y2.0-11.0 z16.0-19.5", ""),
        ("Power switch SW1", 2.5, 14.0, "edge", "13x6 slide switch on board "
         "left edge, case left wall y12-16 z15.5-19.5", ""),
        ("Wheel axis", 60.0, 10.0, "outside", "wheel disc y2.75-17.25 "
         "z6.75-21.25, axis along x, 3 mm proud of the right wall", ""),
        ("Encoder body", 54.0, 10.0, "back", "approx body case x50-58 y4-16 "
         "z7-16.4 (behind PCB); confirm with datasheet", ""),
        ("Micro switch SW9 throttle", 14.0, 7.0, "front", "DM1-3P 12.8x5.8, "
         "lever hole 6.4x5.8 in deck, lever 3x3x10 printed", "12.8x5.8"),
        ("Micro switch SW10 brake", 46.0, 7.0, "front", "same as SW9, "
         "32.0 mm centre pitch", "12.8x5.8"),
        ("Tact SW6 start", 24.0, 12.5, "front", "5.1x5.1, protrudes through "
         "dia 5.6 hole (no cap)", "5.1x5.1"),
        ("Tact SW7 mode", 36.0, 12.5, "front", "same as SW6", "5.1x5.1"),
        ("Speaker", 30.0, 13.0, "back", "dia 20 driver on the back plate, "
         "back side of PCB, wire pads recommended at board (14,-9)",
         "dia 20"),
        ("Battery 903040", 28.0, 20.0, "back", "40x30x9.5 on the back plate; "
         "projection board x -22..+18, y -15..+15", "40x30"),
        ("Screen module", 30.0, 27.25, "front", "40x22 module on the PCB "
         "front, window 34.5x18.5 at this centre", "40x22"),
        ("Speaker wire pads (rec.)", 44.0, 11.0, "back", "2 pin 2.0 mm, "
         "right of the battery, outside the encoder keepout", ""),
        ("Battery J6 (rec.)", 18.0, 36.5, "back", "JST 1.25 or 2 pin 2.0 mm "
         "on the PCB back side just above the battery; wire 8 mm", ""),
        ("Deck opening", 30.0, 9.5, "front", "case x1.5-58.5 y2.5-16.5: the "
         "PCB front side is exposed here (no part taller than 1.5 mm)", ""),
    ]
    return rows


def make_csv(path):
    lines = ["name,case_x,case_y,board_x,board_y,eda_x,eda_y,side,size,note"]
    for name, cx, cy, side, note, size in dev_table():
        bx, by = cx - CX, cy - CY
        ex, ey = bx + BR_X, BR_Y - by
        lines.append("%s,%.2f,%.2f,%.2f,%.2f,%.2f,%.2f,%s,%s,%s"
                     % (name, cx, cy, bx, by, ex, ey, side, size, note))
    # structural rows
    extra = [
        ("BOARD outline", BW, BH, "board 55.00 x 35.00 R2, centred at case (30,20)"),
        ("WHEEL NOTCH", NOTCH_X + CX, 0.0,
         "right edge x=%.1f (board %.1f) for board y %.1f..%.1f (case y 2.5..17.5)"
         % (NOTCH_X + CX, NOTCH_X, NOTCH_Y0, NOTCH_Y1)),
        ("ENCODER KEEPOUT (back side)", 52.75, 10.0,
         "board x 19.5..26.0, y -16..-4: no part > 0.3 mm on the PCB back side"),
        ("BOARD_A premise a", 56.0, 10.0,
         "encoder body+pins must not cross board x=+26.0 (case 56.0); "
         "2D envelope table TBD"),
        ("BOARD_A premise b", 48.0, 10.0,
         "battery x_max=48; body x_min=57.0-depth must be >=48.5 "
         "(depth<=8.5, v3.0=8.0 -> 2.0 mm clearance)"),
        ("MOUNTING", 0.0, 0.0,
         "2 x M2 self-tapping only; rear clips + dowel pins are in the shell, no holes"),
    ]
    for name, cx, cy, note in extra:
        lines.append("%s,%.2f,%.2f,,,,,,-,%s" % (name, cx, cy, note))
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines) + "\n")
    print("CSV :", path, os.path.getsize(path))


# --- minimal R12 DXF writer (case frame, y up) ----------------------------
class Dxf:
    def __init__(self):
        self.out = ["0", "SECTION", "2", "HEADER", "9", "$ACADVER", "1", "AC1009",
                    "9", "$INSUNITS", "70", "4", "9", "$MEASUREMENT", "70", "1",
                    "0", "ENDSEC", "0", "SECTION", "2", "TABLES", "0", "TABLE",
                    "2", "LAYER", "70", "7"]
        for lay, col in (("CASE_OUTLINE", 7), ("BOARD_A", 5), ("BOARD_B", 1),
                         ("OPENINGS", 3), ("DEVICES", 2), ("KEEPOUT", 8),
                         ("NOTES", 7)):
            self.out += ["0", "LAYER", "2", lay, "70", "0", "62", str(col),
                         "6", "CONTINUOUS"]
        self.out += ["0", "ENDTAB", "0", "ENDSEC",
                     "0", "SECTION", "2", "ENTITIES"]

    def line(self, x1, y1, x2, y2, layer):
        self.out += ["0", "LINE", "8", layer, "10", "%.4f" % x1, "20", "%.4f" % y1,
                     "30", "0", "11", "%.4f" % x2, "21", "%.4f" % y2, "31", "0"]

    def circle(self, cx, cy, r, layer):
        self.out += ["0", "CIRCLE", "8", layer, "10", "%.4f" % cx,
                     "20", "%.4f" % cy, "30", "0", "40", "%.4f" % r]

    def poly(self, pts, layer, close=True):
        n = len(pts) - (0 if close else 1)
        for i in range(n):
            a = pts[i]
            b = pts[(i + 1) % len(pts)]
            self.line(a[0], a[1], b[0], b[1], layer)

    def rect(self, x0, y0, x1, y1, layer):
        self.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], layer)

    def text(self, x, y, txt, h, layer):
        self.out += ["0", "TEXT", "8", layer, "10", "%.4f" % x,
                     "20", "%.4f" % y, "30", "0", "40", "%.3f" % h,
                     "1", txt]

    def save(self, path):
        self.out += ["0", "ENDSEC", "0", "EOF"]
        with open(path, "w", encoding="ascii", newline="\n") as f:
            f.write("\n".join(self.out) + "\n")
        print("DXF :", path, os.path.getsize(path))


def rounded_rect_pts(cx, cy, w, h, r, seg=12):
    x0, y0, x1, y1 = cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2
    pts = []
    for (ax, ay, a0) in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0),
                         (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)):
        for i in range(seg + 1):
            a = math.radians(a0 + 90.0 * i / seg)
            pts.append((ax + r * math.cos(a), ay + r * math.sin(a)))
    return pts


def arc_pts(cx, cy, r, a0, a1, seg=6):
    """Points on a circular arc, angles in degrees (CCW from +x)."""
    out = []
    for i in range(seg + 1):
        a = math.radians(a0 + (a1 - a0) * i / float(seg))
        out.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return out


def board_outline_pts(notch_x):
    """Board outline in CASE frame (+y up). Notch = right edge recessed.

    notch_x is the CASE x of the recessed right edge (56.0 for BOARD_A,
    47.0 for BOARD_B); the notch runs from the bottom edge (case y 2.5) up to
    case y NOTCH_Y1 (17.5) and gets R0.6 corners.
    """
    x0, x1 = CX - BR_X, CX + BR_X                  # case 2.5 .. 57.5
    y0, y1 = CY - BR_Y, CY + BR_Y                  # case 2.5 .. 37.5
    yn = CY + NOTCH_Y1                             # case 17.5 from the bottom edge
    if notch_x is None:
        return rounded_rect_pts(CX, CY, BW, BH, BOARD_CORNER) + \
            [rounded_rect_pts(CX, CY, BW, BH, BOARD_CORNER)[0]]
    r = 0.6
    pts = [(x0 + BOARD_CORNER, y0)]
    pts.append((notch_x - r, y0))                  # bottom edge
    pts += arc_pts(notch_x - r, y0 + r, r, -90, 0)  # convex R0.6 corner
    pts.append((notch_x, yn - r))                  # up the notch wall
    pts += arc_pts(notch_x + r, yn - r, r, 180, 90)  # concave R0.6 fillet
    pts.append((x1, yn))                           # out to the board edge
    pts.append((x1, y1 - BOARD_CORNER))            # up the right edge
    pts += arc_pts(x1 - BOARD_CORNER, y1 - BOARD_CORNER, BOARD_CORNER, 0, 90)
    pts.append((x0 + BOARD_CORNER, y1))            # top edge
    pts += arc_pts(x0 + BOARD_CORNER, y1 - BOARD_CORNER, BOARD_CORNER, 90, 180)
    pts.append((x0, y0 + BOARD_CORNER))            # left edge
    pts += arc_pts(x0 + BOARD_CORNER, y0 + BOARD_CORNER, BOARD_CORNER, 180, 270)
    pts.append(pts[0])
    return pts


def make_dxf(path):
    d = Dxf()
    # case outline 60 x 40 R3 (case frame: origin = front-face lower-left)
    outline = rounded_rect_pts(CX, CY, W, H, CORNER)
    d.poly(outline + [outline[0]], "CASE_OUTLINE")
    # board A (default): 55 x 35 R2, right edge recessed to case x=56.0 below y=17.5
    d.poly(board_outline_pts(CX + NOTCH_X), "BOARD_A")
    # board B (fallback): recessed to case x=47.0
    d.poly(board_outline_pts(CX + NOTCH_X_B), "BOARD_B")
    # --- openings, case frame ---
    d.rect(CX - WIN_W / 2, SCR_CY - WIN_H / 2, CX + WIN_W / 2,
           SCR_CY + WIN_H / 2, "OPENINGS")               # screen window
    d.rect(0.0, 2.0, 1.5, 11.0, "OPENINGS")              # USB-C slot (left wall)
    d.rect(0.0, 12.0, 1.5, 16.0, "OPENINGS")             # power switch (left wall)
    for mx, my in ((14.0, 7.0), (46.0, 7.0)):
        d.rect(mx - 3.2, my - 2.9, mx + 3.2, my + 2.9, "OPENINGS")  # lever hole
    for tx, ty in ((24.0, 12.5), (36.0, 12.5)):
        d.circle(tx, ty, 2.8, "OPENINGS")                # tact head hole
    d.rect(58.5, 2.5, 60.0, 17.5, "OPENINGS")            # wheel slot (right wall)
    d.rect(1.5, 2.5, 58.5, 16.5, "OPENINGS")             # open deck aperture
    # --- device centres ---
    for name, cx, cy, side, note, size in dev_table():
        d.circle(cx, cy, 0.35, "DEVICES")
    # --- keepouts ---
    d.rect(56.0, 2.75, 57.5, 17.25, "KEEPOUT")           # dial rim over-board part
    # encoder body envelope is NOT decided yet (dial axis pending the 2D):
    # worst case = body 14.75 deep against the wheel inner face (case x=57.0)
    d.rect(42.25, 2.65, 57.0, 17.35, "KEEPOUT")
    # --- notes below the model ---
    d.text(2.0, -3.0, "BOARD_A IS DEFAULT (Lead approved 2026-11-30); "
           "case frame: origin = front lower-left, +x right, +y up", 1.0, "NOTES")
    d.text(2.0, -4.6,
           "PREMISE a (encoder envelope): body+pins must not cross board x=+26.0 "
           "(case x=56.0) -- 2D envelope table pending", 0.9, "NOTES")
    d.text(2.0, -6.2,
           "PREMISE b (battery): battery case x8-48; body inner x_min = 57.0 - depth"
           " must be >= 48.5 (depth<=8.5 mm) -- UNDER REVIEW, see coord-check", 0.9,
           "NOTES")
    d.text(2.0, -7.8,
           "KEEPOUT big rect = worst-case body envelope (14.75 deep) if the dial "
           "axis is along x; if the dial lies flat (axis z) the body sits above "
           "PCB and this keepout shrinks", 0.9, "NOTES")
    d.save(path)


def main():
    make_csv(os.path.join(EXP, "v3_case_board_map.csv"))
    make_dxf(os.path.join(EXP, "v3_board_fit_for_eda.dxf"))
    print("\n%-28s %8s %8s %8s %8s %8s %8s" %
          ("device", "case_x", "case_y", "board_x", "board_y", "eda_x", "eda_y"))
    for name, cx, cy, side, note, size in dev_table():
        bx, by = cx - CX, cy - CY
        print("%-28s %8.2f %8.2f %8.2f %8.2f %8.2f %8.2f" %
              (name, cx, cy, bx, by, bx + BR_X, BR_Y - by))
    print("\nwheel notch: board x %.1f .. %.1f (case x %.1f .. %.1f), "
          "board y %.1f .. %.1f" % (NOTCH_X, BR_X, CX + NOTCH_X, CX + BR_X,
                                    NOTCH_Y0, NOTCH_Y1))


if __name__ == "__main__":
    main()
