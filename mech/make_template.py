"""1:1 A4 templates + opening DXF for the car-edc pocket case v0.3 (60x40x15).

v0.3 (user requirement 2026-11-25): pocket EDC 60 x 40 x 15 mm.
Prints exact (1:1, millimetre) paper templates: front view, back view, right
side view -- cut out and hold it to check size / grip / button reach.

Geometry source of truth: docs/interface-mech-hw.md "v0.3 小尺寸 EDC"
  60 x 40 x 15, corner R3
  PCB 55 x 35 x 1.0, double sided
  screen window 34.5 x 18.5 (R1), upper middle, module 40 x 22 x 2.5 behind it
  5 x dia 8.5 button caps, pitch 11, centre 28 from top
  dia 15 speaker in the back cover right strip (16 x 30), 12 x dia 0.8 holes
  403040 500 mAh battery (40 x 30 x 4) on the back cover left side
  right side wall: USB-C 9.0 x 3.5 + power slider 13 x 6, staggered
  left side wall: 2 x dia 3.0 RGB light pipes
  back cover: dia 6 x 0.8 SWD pogo recess

Run:  python make_template.py
Out:  exports/front_template_1to1_v03.pdf   (A4 landscape, 1:1)
      exports/front_template_1to1_v03.dxf
      exports/case_pocket_v03_openings.dxf  (same content, opening summary)
      probe/template_preview.png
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
    W=60.0, H=40.0, R=3.0, D=15.0,
    SCR_W=34.5, SCR_H=18.5, SCR_R=1.0, SCR_CX=30.0, SCR_CY_TOP=12.75,
    BTN_D=8.5, BTN_PITCH=11.0, BTN_CY_TOP=28.0, BTN_N=5,
    PCB_W=55.0, PCB_H=35.0, PCB_R=3.0, PCB_HOLE_D=2.2, PCB_HOLE_INSET=3.0,
    BAT_W=40.0, BAT_H=30.0,                 # 403040 battery footprint, on the back, left
    BAT_X=2.5, BAT_Y=5.0,
    SPK_D=15.0, SPK_CX=50.0, SPK_CY=20.0, GR_HOLE_D=0.8, GR_N=12,
    RGB_D=3.0, RGB_Y=(28.0, 33.0),          # left side wall, device y (bottom-up)
    USBC_W=9.0, USBC_D=3.5, USBC_CY=6.0, USBC_DEPTH_C=7.95,
    SW_W=13.0, SW_D=6.0, SW_CY=26.0, SW_DEPTH_C=8.0,
    SWD_D=6.0, SWD_CX=52.0, SWD_CY=7.0,
)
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


def grille(cx, cy, max_r, hole_d, n):
    """n holes evenly on a ring of radius max_r."""
    return [(cx + max_r * math.cos(2 * math.pi * i / n + math.pi / n),
             cy + max_r * math.sin(2 * math.pi * i / n + math.pi / n), hole_d / 2.0)
            for i in range(n)]


def ytop(v):
    return H - v


# ---------------------------------------------------------------- front geometry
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

btn_y = ytop(P["BTN_CY_TOP"])
btn_cx = [W / 2.0 + (i - (P["BTN_N"] - 1) / 2.0) * P["BTN_PITCH"] for i in range(P["BTN_N"])]
for cx in btn_cx:
    FG["circles"].append((cx, btn_y, P["BTN_D"] / 2.0, "hole"))
    FG["lines"].append((cx - 1.2, btn_y, cx + 1.2, btn_y, "center"))
    FG["lines"].append((cx, btn_y - 1.2, cx, btn_y + 1.2, "center"))

px0, py0 = (W - P["PCB_W"]) / 2.0, (H - P["PCB_H"]) / 2.0
px1, py1 = px0 + P["PCB_W"], py0 + P["PCB_H"]
ln, ar = rounded_rect(px0, py0, px1, py1, P["PCB_R"])
FG["lines"] += [(a, b, c, d, "pcb") for (a, b, c, d) in ln]
FG["arcs"] += [(cx, cy, r, a0, a1, "pcb") for (cx, cy, r, a0, a1) in ar]
for hx in (px0 + P["PCB_HOLE_INSET"], px1 - P["PCB_HOLE_INSET"]):
    for hy in (py0 + P["PCB_HOLE_INSET"], py1 - P["PCB_HOLE_INSET"]):
        FG["circles"].append((hx, hy, P["PCB_HOLE_D"] / 2.0, "pcb"))

# ---------------------------------------------------------------- back geometry
BG = dict(lines=[], arcs=[], circles=[])
ln, ar = rounded_rect(0, 0, W, H, P["R"])
BG["lines"] += [(a, b, c, d, "outline") for (a, b, c, d) in ln]
BG["arcs"] += [(cx, cy, r, a0, a1, "outline") for (cx, cy, r, a0, a1) in ar]
# battery footprint (dashed reference, under the PCB)
BG["lines"] += [(P["BAT_X"], P["BAT_Y"], P["BAT_X"] + P["BAT_W"], P["BAT_Y"], "ref"),
                (P["BAT_X"] + P["BAT_W"], P["BAT_Y"],
                 P["BAT_X"] + P["BAT_W"], P["BAT_Y"] + P["BAT_H"], "ref"),
                (P["BAT_X"] + P["BAT_W"], P["BAT_Y"] + P["BAT_H"], P["BAT_X"],
                 P["BAT_Y"] + P["BAT_H"], "ref"),
                (P["BAT_X"], P["BAT_Y"] + P["BAT_H"], P["BAT_X"], P["BAT_Y"], "ref")]
BG["lines"].append((P["BAT_X"] + P["BAT_W"] / 2.0 - 5.0, P["BAT_Y"] + P["BAT_H"] / 2.0,
                    P["BAT_X"] + P["BAT_W"] / 2.0 + 5.0, P["BAT_Y"] + P["BAT_H"] / 2.0, "ref"))
BG["circles"].append((P["SPK_CX"], P["SPK_CY"], P["SPK_D"] / 2.0, "ref"))
for hx, hy, hr in grille(P["SPK_CX"], P["SPK_CY"], P["SPK_D"] / 2.0 - 2.0,
                         P["GR_HOLE_D"], P["GR_N"]):
    BG["circles"].append((hx, hy, hr, "hole"))
BG["circles"].append((P["SWD_CX"], P["SWD_CY"], P["SWD_D"] / 2.0, "hole"))
# screw path marks (front screws go all the way through to the body bosses)
for hx in (px0 + P["PCB_HOLE_INSET"], px1 - P["PCB_HOLE_INSET"]):
    for hy in (py0 + P["PCB_HOLE_INSET"], py1 - P["PCB_HOLE_INSET"]):
        BG["circles"].append((hx, hy, 1.1, "pcb"))

# ---------------------------------------------------------------- side view (right)
SG = dict(lines=[])
SG["lines"] = [(0.0, 0.0, D, 0.0), (D, 0.0, D, H), (D, H, 0.0, H), (0.0, H, 0.0, 0.0)]


def side_rect(d0, d1, cy, w):
    y0, y1 = cy - w / 2.0, cy + w / 2.0
    return [(d0, y0, d1, y0), (d1, y0, d1, y1), (d1, y1, d0, y1), (d0, y1, d0, y0)]


SG["lines"] += side_rect(P["USBC_DEPTH_C"] - P["USBC_D"] / 2.0,
                         P["USBC_DEPTH_C"] + P["USBC_D"] / 2.0,
                         P["USBC_CY"], P["USBC_W"])
SG["lines"] += side_rect(P["SW_DEPTH_C"] - P["SW_D"] / 2.0,
                         P["SW_DEPTH_C"] + P["SW_D"] / 2.0,
                         P["SW_CY"], P["SW_W"])

# ---------------------------------------------------------------- PDF
FX, FY = 22.0, 34.0
BX, BY = 100.0, 34.0
SX, SY = 175.0, 34.0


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

    def txt(self, x, y, s, size=5.8, color=C_TXT):
        self.p.insert_text(fitz.Point(x * MM, y * MM), s, fontsize=size,
                           fontname="china-s", color=color)


def draw_view(pg, G, ox, oy, dash_pcb=True):
    """G: lines(5-tuple), arcs(6), circles(4) in device coords (y up)."""
    def X(x):
        return ox + x

    def Y(y):
        return oy + (H - y)

    for (x1, y1, x2, y2, st) in G["lines"]:
        if st == "outline":
            pg.seg(X(x1), Y(y1), X(x2), Y(y2), C_OUT)
        elif st == "ref":
            pg.seg(X(x1), Y(y1), X(x2), Y(y2), C_REF, 0.2, "[1.2 1.0] 0")
        elif st == "pcb":
            pg.seg(X(x1), Y(y1), X(x2), Y(y2), C_PCB, 0.25, "[1.6 1.2] 0")
        elif st == "center":
            pg.seg(X(x1), Y(y1), X(x2), Y(y2), C_REF, 0.2)
        else:
            pg.seg(X(x1), Y(y1), X(x2), Y(y2), C_HOLE)
    for (cx, cy, r, a0, a1, st) in G["arcs"]:
        color = C_PCB if st == "pcb" else C_OUT
        dash = "[1.6 1.2] 0" if st == "pcb" else None
        pts = arc_points(cx, cy, r, a0, a1)
        for i in range(len(pts) - 1):
            pg.seg(X(pts[i][0]), Y(pts[i][1]), X(pts[i + 1][0]), Y(pts[i + 1][1]),
                   color, 0.28, dash)
    for (cx, cy, r, st) in G["circles"]:
        if st == "ref":
            pg.circ(X(cx), Y(cy), r, C_REF, 0.2, "[1.2 1.0] 0")
        elif st == "pcb":
            pg.circ(X(cx), Y(cy), r, C_PCB, 0.25)
        else:
            pg.circ(X(cx), Y(cy), r, C_HOLE, 0.3)


def badge(pg, n, xd, yd, ox, oy):
    bx, by = ox + xd, oy + (H - yd)
    pg.circ(bx, by, 2.0, C_BADGE, 0.3, None, (1, 1, 1))
    pg.txt(bx - 0.8, by + 1.1, str(n), 4.2, C_BADGE)


def build_pdf():
    doc = fitz.open()
    page = doc.new_page(width=PAGE_W * MM, height=PAGE_H * MM)
    pg = Page(page)
    page.draw_rect(fitz.Rect(8 * MM, 8 * MM, (PAGE_W - 8) * MM, (PAGE_H - 8) * MM),
                   color=(0.85, 0.85, 0.85), width=0.2)
    pg.txt(22, 16, "car-edc  口袋双表仪表  外壳 v0.3 (60x40x15)   1:1 模板   2026-11-25", 8.6)
    pg.txt(22, 21, "打印设置：A4 横向 / 缩放 100%（实际大小）/ 勿选“适合页面”；下方 60mm 校核尺验证", 6.0,
           (0.65, 0.1, 0.1))

    # ---- front view
    draw_view(pg, FG, FX, FY)
    pg.txt(FX, FY + H + 5.5, "前视 1:1（贴屏/按键面）", 6.0)

    def dimh(x1, x2, y, text):
        pg.seg(FX + x1, FY + (H - y), FX + x2, FY + (H - y), C_DIM, 0.25)
        for xx in (x1, x2):
            pg.seg(FX + xx, FY + (H - y) - 1.0, FX + xx, FY + (H - y) + 1.0, C_DIM, 0.25)
        pg.txt(FX + (x1 + x2) / 2.0 - 3.0, FY + (H - y) - 1.2, text, 5.4, C_DIM)

    def dimv(y1, y2, x, text, left=False):
        pg.seg(FX + x, FY + (H - y2), FX + x, FY + (H - y1), C_DIM, 0.25)
        for yy in (y1, y2):
            pg.seg(FX + x - 1.0, FY + (H - yy), FX + x + 1.0, FY + (H - yy), C_DIM, 0.25)
        tx = FX + x - 9.0 if left else FX + x + 1.2
        pg.txt(tx, FY + (H - (y1 + y2) / 2.0) + 1.0, text, 5.4, C_DIM)

    dimh(0.0, W, -6.0, "60.0")
    dimv(0.0, H, -6.0, "40.0", left=True)
    dimh(sx0, sx1, sy1 + 4.0, "34.5")
    dimv(sy0, sy1, sx1 + 4.0, "18.5")
    dimh(btn_cx[0], btn_cx[1], btn_y - 7.0, "11")
    dimv(0.0, btn_y, W + 5.0, "28.0")

    badge(pg, 1, P["SCR_CX"], P["SCR_CY_TOP"] - 1.0, FX, FY)
    badge(pg, 2, btn_cx[3] + 4.0, btn_y + 3.5, FX, FY)
    badge(pg, 3, 2.5, 34.5, FX, FY)

    # ---- back view
    draw_view(pg, BG, BX, BY)
    pg.txt(BX, BY + H + 5.5, "后视 1:1（喇叭/电池/调试口）", 6.0)
    badge(pg, 4, P["BAT_X"] + P["BAT_W"] / 2.0, P["BAT_Y"] + P["BAT_H"] / 2.0 - 4.0, BX, BY)
    badge(pg, 5, P["SPK_CX"], P["SPK_CY"] + 12.0, BX, BY)
    badge(pg, 6, P["SWD_CX"] - 9.0, P["SWD_CY"] + 3.0, BX, BY)

    # ---- side view
    for (x1, y1, x2, y2) in SG["lines"]:
        pg.seg(SX + x1, SY + (H - y1), SX + x2, SY + (H - y2), C_OUT)
    pg.txt(SX, SY + H + 5.5, "右视 1:1（厚 15）", 6.0)
    badge(pg, 7, D + 4.0, P["USBC_CY"], SX, SY)
    badge(pg, 8, D + 4.0, P["SW_CY"], SX, SY)

    # ---- legend
    legend = [
        (1, "屏窗 34.5x18.5 R1，中心 x=30、距顶 12.75"),
        (2, "5 x φ8.5 键帽，间距 11，中心距顶 28"),
        (3, "左侧壁 RGB 2 x φ3.0（距底 28、33）"),
        (4, "电池 403040（40x30x4）贴后盖左侧"),
        (5, "φ15 喇叭 + 12 x φ0.8 孔，后盖右侧条"),
        (6, "φ6 x 0.8 SWD pogo 内凹（后盖背面）"),
        (7, "右侧壁 USB-C 9.0x3.5（深 7.95）"),
        (8, "右侧壁 电源开关 13x6（深 8.0，错位）"),
    ]
    ly = 100.0
    pg.txt(22, ly - 5.0, "图例（1:1，可剪下试握）", 7.2)
    for n, s in legend:
        pg.txt(22, ly, "%d." % n, 5.8, C_BADGE)
        pg.txt(25.2, ly, s, 5.8)
        ly += 3.9

    # ---- notes
    def block(x, y, title_, lines_, dy=3.1):
        pg.txt(x, y, title_, 7.2)
        yy = y + 4.2
        for s in lines_:
            pg.txt(x, yy, s, 5.6)
            yy += dy

    block(100, 100, "打印与使用", [
        "1. 100% 打印，用 60mm 校核尺确认后再剪。",
        "2. 沿外轮廓剪下贴硬纸板，单手握住试屏窗视角。",
        "3. 剪掉屏窗/键帽孔，贴上屏截图核对比例与键位。",
        "4. 后视图确认喇叭孔阵与电池 occupy 区域不打架。",
    ])
    block(178, 100, "关键尺寸（mm）", [
        "整机 60 x 40 x 15，四角 R3",
        "屏窗 34.5x18.5（中心 x=30/距顶 12.75）",
        "键帽 5 x φ8.5，间距 11，距顶 28",
        "PCB 55x35 R3（虚线），4 x φ2.2 螺孔内缩 3",
        "喇叭 φ15（后盖右侧条），电池 40x30x4",
    ])
    block(178, 128, "注意", [
        "屏模块外形 40x22x2.5 为假设值（待实测），",
        "内部已按 1mm 余量建模；实测后修订。",
        "本模板只验证外轮廓/屏窗/键位/背面布局。",
    ])

    # calibration ruler 60 mm
    rx, ry = 22.0, 198.0
    page.draw_line(fitz.Point(rx * MM, ry * MM), fitz.Point((rx + 60.0) * MM, ry * MM),
                   color=(0, 0, 0), width=0.3)
    for i in range(0, 61, 10):
        page.draw_line(fitz.Point((rx + i) * MM, ry * MM),
                       fitz.Point((rx + i) * MM, (ry - 2.0) * MM), color=(0, 0, 0), width=0.3)
        pg.txt(rx + i - 1.0, ry - 4.2, str(i), 4.5)
    pg.txt(rx + 64.0, ry, "mm 校核尺（这段应为 60mm）", 5.2)

    pdf_path = os.path.join(EXP, "front_template_1to1_v03.pdf")
    doc.save(pdf_path, deflate=True, garbage=3)
    pix = page.get_pixmap(dpi=120)
    png = os.path.join(PROBE, "template_preview.png")
    pix.save(png)
    doc.close()
    return pdf_path, png


# ---------------------------------------------------------------- DXF (R12)
def build_dxf(path, view, ox=0.0):
    out = []
    out.append("0\nSECTION\n2\nHEADER\n9\n$ACADVER\n1\nAC1009\n"
               "9\n$INSUNITS\n70\n4\n9\n$MEASUREMENT\n70\n1\n0\nENDSEC\n")
    layers = [("OUTLINE", 7), ("HOLES", 1), ("PCB", 4), ("REF", 8), ("DIM", 3)]
    out.append("0\nSECTION\n2\nTABLES\n0\nTABLE\n2\nLAYER\n70\n%d\n" % len(layers))
    for name, color in layers:
        out.append("0\nLAYER\n2\n%s\n70\n0\n62\n%d\n6\nCONTINUOUS\n" % (name, color))
    out.append("0\nENDTAB\n0\nENDSEC\n0\nSECTION\n2\nENTITIES\n")

    def line(x1, y1, x2, y2, layer):
        out.append("0\nLINE\n8\n%s\n10\n%.4f\n20\n%.4f\n11\n%.4f\n21\n%.4f\n"
                   % (layer, x1 + ox, y1, x2 + ox, y2))

    def circle(cx, cy, r, layer):
        out.append("0\nCIRCLE\n8\n%s\n10\n%.4f\n20\n%.4f\n40\n%.4f\n"
                   % (layer, cx + ox, cy, r))

    def arc(cx, cy, r, a0, a1, layer):
        out.append("0\nARC\n8\n%s\n10\n%.4f\n20\n%.4f\n40\n%.4f\n50\n%.4f\n51\n%.4f\n"
                   % (layer, cx + ox, cy, r, a0, a1))

    layer_of = dict(outline="OUTLINE", hole="HOLES", ref="REF", pcb="PCB",
                    dim="DIM", center="REF")
    for (x1, y1, x2, y2, st) in view["lines"]:
        line(x1, y1, x2, y2, layer_of.get(st, "OUTLINE"))
    for (cx, cy, r, a0, a1, st) in view["arcs"]:
        arc(cx, cy, r, a0, a1, layer_of.get(st, "OUTLINE"))
    for (cx, cy, r, st) in view["circles"]:
        circle(cx, cy, r, layer_of.get(st, "HOLES"))
    out.append("0\nENDSEC\n0\nEOF\n")
    with open(path, "w", encoding="ascii") as f:
        f.write("".join(out))
    return path


def build_dxf_all():
    """One DXF with front view at x=0, back view at x=+80, right side view at x=+150."""
    path = os.path.join(EXP, "front_template_1to1_v03.dxf")
    build_dxf(path, FG)
    # append back view + side view by building a combined entity list
    out = []
    out.append("0\nSECTION\n2\nHEADER\n9\n$ACADVER\n1\nAC1009\n"
               "9\n$INSUNITS\n70\n4\n9\n$MEASUREMENT\n70\n1\n0\nENDSEC\n")
    layers = [("OUTLINE", 7), ("HOLES", 1), ("PCB", 4), ("REF", 8), ("DIM", 3)]
    out.append("0\nSECTION\n2\nTABLES\n0\nTABLE\n2\nLAYER\n70\n%d\n" % len(layers))
    for name, color in layers:
        out.append("0\nLAYER\n2\n%s\n70\n0\n62\n%d\n6\nCONTINUOUS\n" % (name, color))
    out.append("0\nENDTAB\n0\nENDSEC\n0\nSECTION\n2\nENTITIES\n")

    def emit(view, ox):
        layer_of = dict(outline="OUTLINE", hole="HOLES", ref="REF", pcb="PCB",
                        dim="DIM", center="REF")
        for (x1, y1, x2, y2, st) in view["lines"]:
            out.append("0\nLINE\n8\n%s\n10\n%.4f\n20\n%.4f\n11\n%.4f\n21\n%.4f\n"
                       % (layer_of.get(st, "OUTLINE"), x1 + ox, y1, x2 + ox, y2))
        for (cx, cy, r, a0, a1, st) in view.get("arcs", []):
            out.append("0\nARC\n8\n%s\n10\n%.4f\n20\n%.4f\n40\n%.4f\n50\n%.4f\n51\n%.4f\n"
                       % (layer_of.get(st, "OUTLINE"), cx + ox, cy, r, a0, a1))
        for (cx, cy, r, st) in view["circles"]:
            out.append("0\nCIRCLE\n8\n%s\n10\n%.4f\n20\n%.4f\n40\n%.4f\n"
                       % (layer_of.get(st, "HOLES"), cx + ox, cy, r))

    emit(FG, 0.0)
    emit(BG, 80.0)
    for (x1, y1, x2, y2) in SG["lines"]:
        out.append("0\nLINE\n8\nOUTLINE\n10\n%.4f\n20\n%.4f\n11\n%.4f\n21\n%.4f\n"
                   % (x1 + 150.0, y1, x2 + 150.0, y2))
    out.append("0\nENDSEC\n0\nEOF\n")
    with open(path, "w", encoding="ascii") as f:
        f.write("".join(out))
    return path


if __name__ == "__main__":
    pdf, png = build_pdf()
    dxf = build_dxf_all()
    dxf2 = os.path.join(EXP, "case_pocket_v03_openings.dxf")
    with open(dxf, "rb") as f:
        data = f.read()
    with open(dxf2, "wb") as f:
        f.write(data)
    print("PDF :", pdf, os.path.getsize(pdf))
    print("PNG :", png)
    print("DXF :", dxf, os.path.getsize(dxf))
    print("DXF :", dxf2, os.path.getsize(dxf2))
