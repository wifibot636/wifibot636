"""_patch_bmap4.py - fix DXF frames: proper BOARD_A outline (case coords),
openings inside the case, keepouts; move NOTES below the model."""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(HERE, "make_board_map.py")
s = io.open(p, encoding="utf-8").read()


def sub(old, new):
    global s
    assert old in s, "MISSING: " + old[:90]
    s = s.replace(old, new, 1)


# ---- new rounded-rect + board outline helpers (all points in CASE frame) ----
old_helpers = '''def board_outline_pts(notch_x):
    """Board outline in case frame (+y up) with the wheel notch."""
    x0, x1 = CX - BR_X, CX + BR_X
    y0, y1 = CY - BR_Y, CY + BR_Y
    y0n, y1n = CY + NOTCH_Y0, CY + NOTCH_Y1       # case 2.5 .. 17.5
    if notch_x is None:                            # plain 55 x 35 R2 board
        return rounded_rect_pts(CX, CY, BW, BH, BOARD_CORNER)
    pts = []
    # bottom-left corner -> bottom edge -> notch -> right edge -> top edge
    r = 0.6
    pts.append((x0 + BOARD_CORNER, y0))
    pts.append((notch_x + r, y0))
    pts.append((notch_x, y0 + r))
    pts.append((notch_x, y0n - r))
    pts.append((notch_x + r, y0n))
    pts.append((x1, y0n))
    pts.append((x1, y1))
    pts.append((x0, y1))
    return pts'''

new_helpers = '''def arc_pts(cx, cy, r, a0, a1, seg=6):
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
        return rounded_rect_pts(CX, CY, BW, BH, BOARD_CORNER) + \\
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
    return pts'''

sub(old_helpers, new_helpers)

# ---- new make_dxf: single case frame, openings inside the case ----
old_dxf_start = s.index("def make_dxf(path):")
old_dxf_end = s.index("def main():")
new_dxf = '''def make_dxf(path):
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


'''

s = s[:old_dxf_start] + new_dxf + s[old_dxf_end:]

# screen window needs plain case-frame numbers
sub('NOTCH_X_B = 47.0 - CX               # +17.0',
    'NOTCH_X_B = 47.0 - CX               # +17.0\n\n# screen window in case frame (centre 12.75 from the top edge)\nWIN_W, WIN_H = 34.5, 18.5\nSCR_CY = H - 12.75                  # 27.25')
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("patched", p)
