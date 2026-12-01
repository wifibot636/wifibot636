"""1:1 A4 template + opening DXF for the car-edc pocket case v0.3.1 (60 x 40 x 18).

v0.3.1 (user requirement 2026-11-25): thickness 15 -> 18 mm, the battery moves to
a second layer (903040 1000 mAh, 9 x 30 x 40, flat: 40 along width, 30 along height).
Front face (window / 5 button caps / RGB) unchanged.

Paper template is printed at 100 % (1:1, millimetres): cut it out, hold it, check
the grip and the screen/button positions before paying for a print.

Geometry source of truth: docs/interface-mech-hw.md "v0.3.1 加厚双层"
  60 x 40 x 18, corner R3
  PCB 55 x 35 x 1.6, double sided
  screen window 34.5 x 18.5 (R1), upper middle, module 40 x 22 x 2.5 behind it
  5 x dia 8.5 button caps, pitch 11, centre 28 from top
  dia 15 speaker in the back-cover right strip, 12 x dia 0.8 holes
  903040 battery (40 x 30 x 9.5) on the back-cover left side
  right side wall: USB-C 9.0 x 3.5 + power slider 13 x 6 (staggered)
  left side wall: 2 x dia 3.0 RGB light pipes
  back cover: dia 6 x 0.8 SWD pogo recess

Depth stack (back -> front, z = 0 at the back face):
  back shell 1.5 | battery 9.5 | wiring gap 0.6 | PCB 1.6 | screen 2.5 |
  foam gap 0.8 | front shell 1.5   ==  18.0 mm

Run:  python make_template_v031.py
Out:  exports/front_template_1to1_v031.pdf
      exports/front_template_1to1_v031.dxf
      exports/case_pocket_v031_openings.dxf
      probe/template_preview_v031.png
"""
import math
import os

import fitz  # PyMuPDF

HERE = os.path.dirname(os.path.abspath(__file__))
EXP = os.path.join(HERE, "exports")
PROBE = os.path.join(HERE, "probe")
os.makedirs(EXP, exist_ok=True)
os.makedirs(PROBE, exist_ok=True)

P = dict(
    W=60.0, H=40.0, R=3.0, D=18.0,
    # screen window (front face)
    SCR_W=34.5, SCR_H=18.5, SCR_R=1.0, SCR_CX=30.0, SCR_CY_TOP=12.75,
    # button caps
    BTN_D=8.5, BTN_PITCH=11.0, BTN_CY_TOP=28.0, BTN_N=5,
    # PCB reference
    PCB_W=55.0, PCB_H=35.0, PCB_R=3.0, PCB_T=1.6, PCB_HOLE_D=2.2, PCB_HOLE_INSET=3.0,
    # 903040 battery (on the back cover, left half)
    BAT_W=40.0, BAT_H=30.0, BAT_T=9.5, BAT_X=2.0, BAT_Y=5.0,
    # dia 15 speaker (back cover, right strip) + grille
    SPK_D=15.0, SPK_CX=50.0, SPK_CY=20.0, GR_HOLE_D=0.8, GR_N=12,
    # side-wall openings
    RGB_D=3.0, RGB_Y=(28.0, 33.0), RGB_DEPTH_C=15.0,
    USBC_W=9.0, USBC_H=3.5, USBC_CY=6.0, USBC_DEPTH_C=15.0,
    SW_W=13.0, SW_H=6.0, SW_CY=26.0, SW_DEPTH_C=9.5,
    SWD_D=6.0, SWD_CX=52.0, SWD_CY=7.0,
    # depth stack, back -> front: (name, thickness)
)
STACK = [("back shell", 1.5), ("battery 903040", 9.5), ("wiring gap", 0.6),
         ("PCB 1.6", 1.6), ("screen module", 2.5), ("foam gap", 0.8),
         ("front shell", 1.5)]
STACK_NAMES_CN = ["后壳", "电池 903040", "走线间隙", "PCB", "屏模块", "泡棉间隙", "前壳"]

W, H, D = P["W"], P["H"], P["D"]
MM = 72.0 / 25.4
PAGE_W, PAGE_H = 297.0, 210.0

C_OUT = (0, 0, 0)
C_HOLE = (0.05, 0.05, 0.05)
C_REF = (0.60, 0.60, 0.60)
C_PCB = (0.25, 0.25, 0.80)
C_DIM = (0.72, 0.10, 0.10)
C_TXT = (0.12, 0.12, 0.12)
C_BADGE = (0.75, 0.10, 0.10)


def rounded_rect(x0, y0, x1, y1, r):
    lines = [(x0 + r, y0, x1 - r, y0), (x1, y0 + r, x1, y1 - r),
             (x1 - r, y1, x0 + r, y1), (x0, y1 - r, x0, y0 + r)]
    arcs = [(x0 + r, y0 + r, r, 180.0, 270.0), (x1 - r, y0 + r, r, 270.0, 360.0),
            (x1 - r, y1 - r, r, 0.0, 90.0), (x0 + r, y1 - r, r, 90.0, 180.0)]
    return lines, arcs


def arc_points(cx, cy, r, a0, a1, n=14):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def grille(cx, cy, hole_d, n=12):
    """n holes in 3 rings (1 centre + 5 + 6), all well inside dia 15/2."""
    holes = [(cx, cy, hole_d / 2.0)]
    for i in range(5):
        a = 2 * math.pi * i / 5 + 0.35
        holes.append((cx + 2.6 * math.cos(a), cy + 2.6 * math.sin(a), hole_d / 2.0))
    for i in range(6):
        a = 2 * math.pi * i / 6 + 0.9
        holes.append((cx + 5.2 * math.cos(a), cy + 5.2 * math.sin(a), hole_d / 2.0))
    return holes[:n]


def ytop(v):
    return H - v


# ---------------------------------------------------------------- front view
FG = dict(lines=[], arcs=[], circles=[])
ln, ar = rounded_rect(0, 0, W, H, P["R"])
FG["lines"] += [(a, b, c, d, "outline") for (a, b, c, d) in ln]
FG["arcs"] += [(cx, cy, r, a0, a1, "outline") for (cx, cy, r, a0, a1) in ar]

sx0 = P["SCR_CX"] - P["SCR_W"] / 2.0
sx1 = sx0 + P["SCR_W"]
sy0 = ytop(P["SCR_CY_TOP"]) - P["SCR_H"] / 2.0
sy1 = sy0 + P["SCR_H"]
ln, ar = rounded_rect(sx0, sy0, sx1, sy1, P["SCR_R"])
FG["lines"] += [(a, b, c, d, "hole") for (a, b, c, d) in ln]
FG["arcs"] += [(cx, cy, r, a0, a1, "hole") for (cx, cy, r, a0, a1) in ar]
# screen module outline (hidden, dashed ref)
ln, ar = rounded_rect(P["SCR_CX"] - 20.0, ytop(P["SCR_CY_TOP"]) - 11.0,
                      P["SCR_CX"] + 20.0, ytop(P["SCR_CY_TOP"]) + 11.0, 1.0)
FG["lines"] += [(a, b, c, d, "ref") for (a, b, c, d) in ln]
FG["arcs"] += [(cx, cy, r, a0, a1, "ref") for (cx, cy, r, a0, a1) in ar]

btn_y = ytop(P["BTN_CY_TOP"])
btn_cx = [W / 2.0 + (i - (P["BTN_N"] - 1) / 2.0) * P["BTN_PITCH"] for i in range(P["BTN_N"])]
for cx in btn_cx:
    FG["circles"].append((cx, btn_y, P["BTN_D"] / 2.0, "hole"))
    FG["lines"].append((cx - 1.2, btn_y, cx + 1.2, btn_y, "center"))
    FG["lines"].append((cx, btn_y - 1.2, cx, btn_y + 1.2, "center"))

# PCB reference (hidden)
px0, py0 = (W - P["PCB_W"]) / 2.0, (H - P["PCB_H"]) / 2.0
px1, py1 = px0 + P["PCB_W"], py0 + P["PCB_H"]
ln, ar = rounded_rect(px0, py0, px1, py1, P["PCB_R"])
FG["lines"] += [(a, b, c, d, "pcb") for (a, b, c, d) in ln]
FG["arcs"] += [(cx, cy, r, a0, a1, "pcb") for (cx, cy, r, a0, a1) in ar]
pcb_holes = []
for hx in (px0 + P["PCB_HOLE_INSET"], px1 - P["PCB_HOLE_INSET"]):
    for hy in (py0 + P["PCB_HOLE_INSET"], py1 - P["PCB_HOLE_INSET"]):
        pcb_holes.append((hx, hy))
        FG["circles"].append((hx, hy, P["PCB_HOLE_D"] / 2.0, "pcb"))

# back-cover features shown as hidden lines on the front view
FG["circles"].append((P["SPK_CX"], P["SPK_CY"], P["SPK_D"] / 2.0, "ref"))
for hx, hy, hr in grille(P["SPK_CX"], P["SPK_CY"], P["GR_HOLE_D"], P["GR_N"]):
    FG["circles"].append((hx, hy, hr, "refhole"))
FG["lines"] += [
    (P["BAT_X"], P["BAT_Y"], P["BAT_X"] + P["BAT_W"], P["BAT_Y"], "ref"),
    (P["BAT_X"] + P["BAT_W"], P["BAT_Y"],
     P["BAT_X"] + P["BAT_W"], P["BAT_Y"] + P["BAT_H"], "ref"),
    (P["BAT_X"] + P["BAT_W"], P["BAT_Y"] + P["BAT_H"],
     P["BAT_X"], P["BAT_Y"] + P["BAT_H"], "ref"),
    (P["BAT_X"], P["BAT_Y"] + P["BAT_H"], P["BAT_X"], P["BAT_Y"], "ref"),
]
FG["circles"].append((P["SWD_CX"], P["SWD_CY"], P["SWD_D"] / 2.0, "ref"))

# ---------------------------------------------------------------- right side view
# x = depth z (0 = back face, 18 = front face), y = device height
SG = dict(lines=[], circles=[])
SG["lines"] = [(0.0, 0.0, D, 0.0), (D, 0.0, D, H), (D, H, 0.0, H), (0.0, H, 0.0, 0.0)]
z0 = 0.0
for _name, t in STACK:
    z0 += t
    if 0.0 < z0 < D:
        SG["lines"].append((z0, 0.0, z0, H))          # layer boundary (hidden)
SG["lines"] += [
    (P["USBC_DEPTH_C"] - P["USBC_H"] / 2.0, P["USBC_CY"] - P["USBC_W"] / 2.0,
     P["USBC_DEPTH_C"] + P["USBC_H"] / 2.0, P["USBC_CY"] - P["USBC_W"] / 2.0),
    (P["USBC_DEPTH_C"] + P["USBC_H"] / 2.0, P["USBC_CY"] - P["USBC_W"] / 2.0,
     P["USBC_DEPTH_C"] + P["USBC_H"] / 2.0, P["USBC_CY"] + P["USBC_W"] / 2.0),
    (P["USBC_DEPTH_C"] + P["USBC_H"] / 2.0, P["USBC_CY"] + P["USBC_W"] / 2.0,
     P["USBC_DEPTH_C"] - P["USBC_H"] / 2.0, P["USBC_CY"] + P["USBC_W"] / 2.0),
    (P["USBC_DEPTH_C"] - P["USBC_H"] / 2.0, P["USBC_CY"] + P["USBC_W"] / 2.0,
     P["USBC_DEPTH_C"] - P["USBC_H"] / 2.0, P["USBC_CY"] - P["USBC_W"] / 2.0),
    (P["SW_DEPTH_C"] - P["SW_H"] / 2.0, P["SW_CY"] - P["SW_W"] / 2.0,
     P["SW_DEPTH_C"] + P["SW_H"] / 2.0, P["SW_CY"] - P["SW_W"] / 2.0),
    (P["SW_DEPTH_C"] + P["SW_H"] / 2.0, P["SW_CY"] - P["SW_W"] / 2.0,
     P["SW_DEPTH_C"] + P["SW_H"] / 2.0, P["SW_CY"] + P["SW_W"] / 2.0),
    (P["SW_DEPTH_C"] + P["SW_H"] / 2.0, P["SW_CY"] + P["SW_W"] / 2.0,
     P["SW_DEPTH_C"] - P["SW_H"] / 2.0, P["SW_CY"] + P["SW_W"] / 2.0),
    (P["SW_DEPTH_C"] - P["SW_H"] / 2.0, P["SW_CY"] + P["SW_W"] / 2.0,
     P["SW_DEPTH_C"] - P["SW_H"] / 2.0, P["SW_CY"] - P["SW_W"] / 2.0),
]
for y in P["RGB_Y"]:
    SG["circles"].append((P["RGB_DEPTH_C"], y, P["RGB_D"] / 2.0))

# ---------------------------------------------------------------- PDF helpers
FX, FY = 20.0, 26.0
SX, SY = 104.0, 26.0
TX, TY = 190.0, 30.0
STACK_K = 4.0          # enlarged stack schematic factor


class Page:
    def __init__(self, page):
        self.p = page

    def seg(self, x1, y1, x2, y2, color, width=0.3, dashes=None):
        s = self.p.new_shape()
        s.draw_line(fitz.Point(x1 * MM, y1 * MM), fitz.Point(x2 * MM, y2 * MM))
        s.finish(color=color, width=width, dashes=dashes)
        s.commit()

    def circ(self, cx, cy, r, color, width=0.3, dashes=None, fill=None):
        s = self.p.new_shape()
        s.draw_circle(fitz.Point(cx * MM, cy * MM), r * MM)
        s.finish(color=color, width=width, dashes=dashes, fill=fill)
        s.commit()

    def rect(self, x0, y0, x1, y1, color, width=0.3, fill=None, dashes=None):
        s = self.p.new_shape()
        s.draw_rect(fitz.Rect(x0 * MM, y0 * MM, x1 * MM, y1 * MM))
        s.finish(color=color, width=width, fill=fill, dashes=dashes)
        s.commit()

    def txt(self, x, y, s, size=5.8, color=C_TXT):
        self.p.insert_text(fitz.Point(x * MM, y * MM), s, fontsize=size,
                           fontname="china-s", color=color)


def draw_view(pg, G, ox, oy, mirror=False):
    def X(x):
        return ox + (W - x if mirror else x)

    def Y(y):
        return oy + (H - y)

    for (x1, y1, x2, y2, st) in G["lines"]:
        if st == "outline":
            pg.seg(X(x1), Y(y1), X(x2), Y(y2), C_OUT)
        elif st in ("ref",):
            pg.seg(X(x1), Y(y1), X(x2), Y(y2), C_REF, 0.2, "[1.2 1.0] 0")
        elif st == "pcb":
            pg.seg(X(x1), Y(y1), X(x2), Y(y2), C_PCB, 0.25, "[1.6 1.2] 0")
        elif st == "center":
            pg.seg(X(x1), Y(y1), X(x2), Y(y2), C_REF, 0.2)
        else:
            pg.seg(X(x1), Y(y1), X(x2), Y(y2), C_HOLE)
    for (cx, cy, r, a0, a1, st) in G["arcs"]:
        color = {"pcb": C_PCB, "ref": C_REF}.get(st, C_OUT)
        dash = "[1.6 1.2] 0" if st == "pcb" else ("[1.2 1.0] 0" if st == "ref" else None)
        pts = arc_points(cx, cy, r, a0, a1)
        for i in range(len(pts) - 1):
            pg.seg(X(pts[i][0]), Y(pts[i][1]), X(pts[i + 1][0]), Y(pts[i + 1][1]),
                   color, 0.28, dash)
    for (cx, cy, r, st) in G["circles"]:
        if st == "ref":
            pg.circ(X(cx), Y(cy), r, C_REF, 0.2, "[1.2 1.0] 0")
        elif st == "refhole":
            pg.circ(X(cx), Y(cy), r, C_REF, 0.2, "[1.2 1.0] 0")
        elif st == "pcb":
            pg.circ(X(cx), Y(cy), r, C_PCB, 0.25)
        else:
            pg.circ(X(cx), Y(cy), r, C_HOLE, 0.3)


def badge(pg, n, x, y):
    pg.circ(x, y, 2.0, C_BADGE, 0.3, None, (1, 1, 1))
    pg.txt(x - 0.8, y + 1.1, str(n), 4.2, C_BADGE)


def build_pdf():
    doc = fitz.open()
    page = doc.new_page(width=PAGE_W * MM, height=PAGE_H * MM)
    pg = Page(page)
    page.draw_rect(fitz.Rect(8 * MM, 8 * MM, (PAGE_W - 8) * MM, (PAGE_H - 8) * MM),
                   color=(0.85, 0.85, 0.85), width=0.2)
    pg.txt(20, 13, "car-edc  口袋双表仪表  外壳 v0.3.1 (60x40x18)   1:1 模板   2026-11-25", 8.4)
    pg.txt(20, 18.5, "打印设置：A4 横向 / 缩放 100%（实际大小）/ 勿选“适合页面”；" +
           "下方 60mm 校核尺确认后再剪", 5.8, (0.65, 0.1, 0.1))

    # ---- front view
    draw_view(pg, FG, FX, FY)
    pg.txt(FX, FY + H + 10.5, "前视 1:1（正面：屏窗 / 5 键帽 / RGB）", 6.0)

    def dimh(x1, x2, y, text, ox=FX, dy=0.0):
        pg.seg(ox + x1, FY + (H - y) + dy, ox + x2, FY + (H - y) + dy, C_DIM, 0.25)
        for xx in (x1, x2):
            pg.seg(ox + xx, FY + (H - y) + dy - 1.0, ox + xx, FY + (H - y) + dy + 1.0,
                   C_DIM, 0.25)
        pg.txt(ox + (x1 + x2) / 2.0 - 3.0, FY + (H - y) + dy - 1.2, text, 5.2, C_DIM)

    def dimv(y1, y2, x, text, left=True):
        pg.seg(FX + x, FY + (H - y2), FX + x, FY + (H - y1), C_DIM, 0.25)
        for yy in (y1, y2):
            pg.seg(FX + x - 1.0, FY + (H - yy), FX + x + 1.0, FY + (H - yy), C_DIM, 0.25)
        tx = FX + x - 8.0 if left else FX + x + 1.2
        pg.txt(tx, FY + (H - (y1 + y2) / 2.0) - 1.0, text, 5.2, C_DIM)

    dimh(0.0, W, -8.0, "60.0")
    dimv(0.0, H, -6.0, "40.0")
    dimh(sx0, sx1, sy1 + 4.0, "34.5")
    dimv(sy0, sy1, sx1 + 4.0, "18.5", left=False)
    dimh(btn_cx[0], btn_cx[1], btn_y - 8.0, "11")

    badge(pg, 1, 35.0, 45.5)                       # screen window (inside the window)
    badge(pg, 2, 50.0, 54.0)                       # button caps (centre of cap 3)
    badge(pg, 3, 23.0, 33.0)                       # RGB light pipes (left wall)
    badge(pg, 4, 74.0, 30.0)                       # dia 15 speaker (hidden, back)
    badge(pg, 5, 57.0, 45.5)                       # battery (hidden, back)
    badge(pg, 6, 24.0, 62.0)                       # PCB outline (hidden)
    badge(pg, 7, FX + W + 13.0, 60.0)              # USB-C
    badge(pg, 8, FX + W + 13.0, 40.0)              # power slider

    # ---- right side view (1:1): depth x height
    def SXp(z):
        return SX + z

    def SYp(y):
        return SY + (H - y)

    for (z1, y1, z2, y2) in SG["lines"]:
        hidden = abs(z1 - z2) < 1e-9 and z1 > 0.5 and z1 < D - 0.5
        pg.seg(SXp(z1), SYp(y1), SXp(z2), SYp(y2),
               C_REF if hidden else C_OUT, 0.22 if hidden else 0.3,
               "[1.2 1.0] 0" if hidden else None)
    for (z, y, r) in SG["circles"]:
        pg.circ(SXp(z), SYp(y), r, C_REF, 0.22, "[1.2 1.0] 0")
    pg.txt(SX, SY + H + 6.0, "右视 1:1（厚 18，含叠层）", 6.0)
    # 18 mm dimension
    dimz_y = SY + H + 3.0
    pg.seg(SXp(0.0), dimz_y, SXp(D), dimz_y, C_DIM, 0.25)
    for z in (0.0, D):
        pg.seg(SXp(z), dimz_y - 1.0, SXp(z), dimz_y + 1.0, C_DIM, 0.25)
    pg.txt(SXp(0.0) + 5.5, dimz_y - 1.2, "18.0", 5.2, C_DIM)
    # layer names next to the side view
    z = 0.0
    yy = SY + 2.0
    pg.txt(SX + D + 4.0, yy - 2.0, "深度叠层（后→前）", 5.6)
    for i, ((name, t), cn) in enumerate(zip(STACK, STACK_NAMES_CN)):
        pg.txt(SX + D + 4.0, yy + 2.0 + i * 3.4, "%d. %s %.1f" % (i + 1, cn, t), 5.2)
    pg.txt(SX + D + 4.0, yy + 2.0 + len(STACK) * 3.4,
           "合计 18.0（含 1.4 间隙）", 5.2, C_DIM)

    # ---- enlarged stack schematic (not to scale)
    k = STACK_K
    total_w = D * k
    z = 0.0
    for i, (name, t) in enumerate(STACK):
        w = t * k
        fill = (0.93, 0.93, 0.93) if i % 2 == 0 else (0.86, 0.89, 0.94)
        pg.rect(TX + z * k, TY, TX + (z + t) * k, TY + 11.0, (0.25, 0.25, 0.25), 0.25, fill)
        if w >= 4.0:
            badge(pg, i + 1, TX + (z + t / 2.0) * k, TY - 3.4)
        z += t
    pg.txt(TX, TY - 8.0, "叠层示意（放大 %.0f:1，仅示意，不用于测量）" % k, 5.6)
    pg.txt(TX + total_w + 2.0, TY + 6.0, "→ 前", 5.0)
    pg.txt(TX - 8.0, TY + 6.0, "后 ←", 5.0)

    # ---- legend
    legend = [
        (1, "屏窗 34.5x18.5 R1，中心 x=30、距顶 12.75"),
        (2, "5 x φ8.5 键帽，节距 11，中心距顶 28"),
        (3, "左侧壁 RGB 2 x φ3.0（距底 28、33）"),
        (4, "φ15 喇叭 + 12 x φ0.8 孔（后盖右侧，虚线）"),
        (5, "电池 903040 40x30x9.5（后盖左侧，第二层）"),
        (6, "PCB 55x35 R3（虚线），4 x φ2.2 螺孔内缩 3"),
        (7, "右侧壁 USB-C 9.0x3.5（深中心 15.0）"),
        (8, "右侧壁 电源开关 13x6（深中心 9.5，与 USB-C 错位）"),
    ]
    ly = 86.0
    pg.txt(20, ly - 4.0, "图例（1:1，可剪下试握）", 6.6)
    for n, s in legend:
        pg.txt(20, ly, "%d." % n, 5.4, C_BADGE)
        pg.txt(23.2, ly, s, 5.4)
        ly += 3.5

    # ---- text blocks
    def block(x, y, title_, lines_, dy=3.3, size=5.4):
        pg.txt(x, y, title_, 6.6)
        yy = y + 4.4
        for s in lines_:
            pg.txt(x, yy, s, size)
            yy += dy
        return yy

    block(20, 118, "打印与使用", [
        "1. A4 横向、100% 打印；先用 60mm 校核尺核对，再沿外轮廓剪。",
        "2. 剪屏窗与 5 个键帽孔，贴在屏/键帽实物上核对比例与键位。",
        "3. 前视对照屏窗、键帽中心；右视对照 18mm 厚度与侧壁开孔。",
        "4. 剪下外轮廓单手握住，确认 60x40 的握感与拇指可达 5 键。",
    ])
    block(100, 118, "关键尺寸（mm）", [
        "整机 60 x 40 x 18，四角 R3",
        "屏窗 34.5x18.5（中心 x=30 / 距顶 12.75）",
        "键帽 5 x φ8.5，节距 11，中心距顶 28",
        "PCB 55x35x1.6（虚线），4 x φ2.2 螺孔内缩 3",
        "电池 903040 40x30x9.5 后盖左侧（第二层）",
        "喇叭 φ15 后盖右侧条 16x30，12 x φ0.8 孔",
        "右壁 USB-C 9.0x3.5 / 开关 13x6（错位）",
    ])
    block(20, 146, "备选（打印公差合不上时）", [
        "A. 整机改 60 x 40 x 19：各层不变，后壳或电池仓加 1mm。",
        "B. 电池改 803040（8x30x40，约 950mAh）→ 总厚可回 17mm。",
        "C. 壁厚已按 ≥1.5 设计；电池仓四周留 1mm，螺丝柱避开电池。",
    ], dy=3.4)
    block(120, 150, "φ20 喇叭变体（若选 64 x 44 机身）坐标草图", [
        "机身 64 x 44 R3，壁 2；前脸规则不变：屏窗中心 x=32、距顶 12.75；",
        "键帽 5 x φ8.5 节距 11，中心 x=32、距顶 28。",
        "后盖左侧电池 40x30：左下角 x=2、距底 5（40 沿宽、30 沿高）。",
        "右侧 φ20 喇叭：圆心 x=52（距右 12）、距底 22；",
        "孔阵 12 x φ0.8 布置在 r≤7 的环上；后腔 ≥8cm³ 用密封圈围。",
        "侧壁开孔沿用：右壁 USB-C 深中心 15.0、开关深中心 9.5。",
    ], dy=3.3, size=5.2)
    block(225, 118, "注意", [
        "屏模块外形 40x22x2.5、喇叭 φ15、电池 903040",
        "均为假设值（待用户卡尺实测），内部已按",
        "1mm 余量建模；实测后修订模板与壳体。",
        "本模板只验证外轮廓 / 屏窗 / 键位 / 侧壁开孔。",
    ], dy=3.3, size=5.2)

    block(225, 146, "装配顺序（干装试拼）", [
        "1. 后壳：贴电池（双面胶）+ 喇叭（密封圈）",
        "2. PCB 4xM2 自攻固定到后壳螺柱",
        "3. 屏模块压入前壳窗框（0.5 泡棉）",
        "4. 排线/键帽装入 → 前壳扣到后壳",
        "5. 4xM2 螺丝从前面拧入 → 贴脚垫",
    ], dy=3.3, size=5.2)

    # ---- calibration ruler 60 mm
    rx, ry = 20.0, 197.0
    page.draw_line(fitz.Point(rx * MM, ry * MM), fitz.Point((rx + 60.0) * MM, ry * MM),
                   color=(0, 0, 0), width=0.3)
    for i in range(0, 61, 10):
        page.draw_line(fitz.Point((rx + i) * MM, ry * MM),
                       fitz.Point((rx + i) * MM, (ry - 2.0) * MM), color=(0, 0, 0), width=0.3)
        pg.txt(rx + i - 1.0, ry - 4.2, str(i), 4.5)
    pg.txt(rx + 64.0, ry, "mm 校核尺（这段应为 60mm）", 5.2)

    pdf_path = os.path.join(EXP, "front_template_1to1_v031.pdf")
    doc.save(pdf_path, deflate=True, garbage=3)
    pix = page.get_pixmap(dpi=120)
    png = os.path.join(PROBE, "template_preview_v031.png")
    pix.save(png)
    doc.close()
    return pdf_path, png


# ---------------------------------------------------------------- DXF (R12, ASCII)
LAYERS = [("OUTLINE", 7), ("HOLES", 1), ("PCB", 4), ("REF", 8), ("DIM", 3)]
LAYER_OF = dict(outline="OUTLINE", hole="HOLES", ref="REF", pcb="PCB",
                dim="DIM", center="REF", refhole="REF")


def build_dxf_all():
    path = os.path.join(EXP, "front_template_1to1_v031.dxf")
    out = ["0\nSECTION\n2\nHEADER\n9\n$ACADVER\n1\nAC1009\n"
           "9\n$INSUNITS\n70\n4\n9\n$MEASUREMENT\n70\n1\n0\nENDSEC\n"]
    out.append("0\nSECTION\n2\nTABLES\n0\nTABLE\n2\nLAYER\n70\n%d\n" % len(LAYERS))
    for name, color in LAYERS:
        out.append("0\nLAYER\n2\n%s\n70\n0\n62\n%d\n6\nCONTINUOUS\n" % (name, color))
    out.append("0\nENDTAB\n0\nENDSEC\n0\nSECTION\n2\nENTITIES\n")

    def line(x1, y1, x2, y2, layer):
        out.append("0\nLINE\n8\n%s\n10\n%.4f\n20\n%.4f\n11\n%.4f\n21\n%.4f\n"
                   % (layer, x1, y1, x2, y2))

    def circle(cx, cy, r, layer):
        out.append("0\nCIRCLE\n8\n%s\n10\n%.4f\n20\n%.4f\n40\n%.4f\n"
                   % (layer, cx, cy, r))

    def arc(cx, cy, r, a0, a1, layer):
        out.append("0\nARC\n8\n%s\n10\n%.4f\n20\n%.4f\n40\n%.4f\n50\n%.4f\n51\n%.4f\n"
                   % (layer, cx, cy, r, a0, a1))

    def emit(view, ox, oy=0.0):
        for (x1, y1, x2, y2, st) in view["lines"]:
            line(x1 + ox, y1 + oy, x2 + ox, y2 + oy, LAYER_OF.get(st, "OUTLINE"))
        for (cx, cy, r, a0, a1, st) in view.get("arcs", []):
            arc(cx + ox, cy + oy, r, a0, a1, LAYER_OF.get(st, "OUTLINE"))
        for (cx, cy, r, st) in view["circles"]:
            circle(cx + ox, cy + oy, r, LAYER_OF.get(st, "HOLES"))

    emit(FG, 0.0)
    # right side view offset to the right: x = depth, y = device height
    for (z1, y1, z2, y2) in SG["lines"]:
        hidden = abs(z1 - z2) < 1e-9 and 0.5 < z1 < D - 0.5
        line(z1 + 80.0, y1, z2 + 80.0, y2, "REF" if hidden else "OUTLINE")
    for (z, y, r) in SG["circles"]:
        circle(z + 80.0, y, r, "REF")
    out.append("0\nENDSEC\n0\nEOF\n")
    with open(path, "w", encoding="ascii") as f:
        f.write("".join(out))
    return path


if __name__ == "__main__":
    pdf, png = build_pdf()
    dxf = build_dxf_all()
    dxf2 = os.path.join(EXP, "case_pocket_v031_openings.dxf")
    with open(dxf, "rb") as f:
        data = f.read()
    with open(dxf2, "wb") as f:
        f.write(data)
    print("PDF :", pdf, os.path.getsize(pdf))
    print("PNG :", png, os.path.getsize(png))
    print("DXF :", dxf, os.path.getsize(dxf))
    print("DXF :", dxf2, os.path.getsize(dxf2))
