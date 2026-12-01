"""make_template_v3.py - 1:1 A4 review template + opening DXF for car-edc V3 (60x40x22).

V3 = racing / half-open deck version (first cut for review, NOT for printing):
  * shell 60 x 40 x 22, corner R3
  * upper part covered: screen window 34.5 x 18.5 in the roof panel
  * lower part = half-open deck: the PCB itself is the deck, 1.5 mm rim
  * right side wall: SIQ-02FVS3-360 wheel encoder (14.5 wheel, 3 mm proud)
  * deck: 2 x long-lever micro switches (throttle / brake) + 2 x 5.1 tact
  * left wall: USB-C + power slide switch, 2 x M2 self tapping + rear clip

Paper template is printed on A4 landscape at 100 % (no "fit to page").
Cut it out and hold it: check the grip, the screen position and the deck reach.

Run:  python make_template_v3.py
Out:  exports/front_template_1to1_v3.pdf
      exports/front_template_1to1_v3.dxf
      exports/case_v3_openings.dxf
      probe/template_preview_v3.png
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
    W=60.0, H=40.0, D=22.0, R=3.0, WALL=1.5,
    SCR_CX=30.0, SCR_CY=27.25, WIN_W=34.5, WIN_H=18.5, WIN_R=1.0,
    MOD_W=40.0, MOD_H=22.0, MOD_T=2.5,
    PCB_W=55.0, PCB_H=35.0,
    BAT_W=40.0, BAT_H=30.0, BAT_T=9.5, BAT_CX=28.0, BAT_CY=20.0,
    SPK_D=20.0, SPK_CX=30.0, SPK_CY=13.0,
    POST_XY=[(4.7, 36.0), (55.3, 36.0)], SCR_HOLE_D=2.7,
    WHL_CY=10.0, WHL_CZ=14.0, WHL_D=14.5, WHL_PROUD=3.0,
    MSW_XY=[(14.0, 7.0), (46.0, 7.0)], MSW_LEVER=(3.0, 3.0),
    TACT_XY=[(24.0, 12.5), (36.0, 12.5)], TACT=5.1,
    USBC=(2.0, 11.0, 16.0, 19.5),       # y0,y1,z0,z1 (left wall)
    PWR=(12.0, 16.0, 15.5, 19.5),       # y0,y1,z0,z1 (left wall)
    DECK_Y0=2.5, DECK_Y1=16.5, RIM_H=1.5,
)
STACK = [("后板", 0.0, 1.5), ("喇叭腔", 1.5, 5.6), ("腔盖", 5.6, 6.6),
         ("电池 903040", 6.6, 16.1), ("间隙", 16.1, 16.4), ("PCB", 16.4, 18.0),
         ("屏模块", 18.0, 20.5), ("前板", 20.5, 22.0)]

W, H, D = P["W"], P["H"], P["D"]
MM = 72.0 / 25.4
PAGE_W, PAGE_H = 297.0, 210.0

C_OUT = (0, 0, 0)
C_HOLE = (0.08, 0.08, 0.08)
C_REF = (0.62, 0.62, 0.62)
C_PCB = (0.15, 0.35, 0.65)
C_DIM = (0.72, 0.10, 0.10)
C_TXT = (0.12, 0.12, 0.12)
C_BADGE = (0.75, 0.10, 0.10)
C_GRN = (0.10, 0.45, 0.25)

FONT = "china-s"


def rr_lines(x0, y0, x1, y1, r):
    return ([(x0 + r, y0, x1 - r, y0), (x1, y0 + r, x1, y1 - r),
             (x1 - r, y1, x0 + r, y1), (x0, y1 - r, x0, y0 + r)],
            [(x0 + r, y0 + r, r, 180, 270), (x1 - r, y0 + r, r, 270, 360),
             (x1 - r, y1 - r, r, 0, 90), (x0 + r, y1 - r, r, 90, 180)])


def arc_pts(cx, cy, r, a0, a1, n=16):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n)))
            for i in range(n + 1)]


class Page:
    def __init__(self, doc):
        self.doc = doc
        self.page = doc.new_page(width=PAGE_W * MM, height=PAGE_H * MM)
        self.s = self.page.new_shape()

    def flush(self):
        self.s.finish(color=C_OUT, width=0.35)
        self.s.commit()
        self.s = self.page.new_shape()

    def line(self, x1, y1, x2, y2, col=C_OUT, w=0.35):
        sh = self.page.new_shape()
        sh.draw_line(fitz.Point(x1 * MM, y1 * MM), fitz.Point(x2 * MM, y2 * MM))
        sh.finish(color=col, width=w)
        sh.commit()

    def rect(self, x0, y0, x1, y1, col=C_OUT, w=0.35, dash=None):
        sh = self.page.new_shape()
        pts = [fitz.Point(x0 * MM, y0 * MM), fitz.Point(x1 * MM, y0 * MM),
               fitz.Point(x1 * MM, y1 * MM), fitz.Point(x0 * MM, y1 * MM),
               fitz.Point(x0 * MM, y0 * MM)]
        for a, b in zip(pts, pts[1:]):
            sh.draw_line(a, b)
        sh.finish(color=col, width=w, dashes=dash)
        sh.commit()

    def circle(self, cx, cy, r, col=C_OUT, w=0.35, dash=None, fill=None):
        sh = self.page.new_shape()
        sh.draw_circle(fitz.Point(cx * MM, cy * MM), r * MM)
        sh.finish(color=col, width=w, dashes=dash, fill=fill)
        sh.commit()

    def rrect(self, cx, cy, w, h, r, col=C_OUT, width=0.35, dash=None):
        x0, y0 = cx - w / 2.0, cy - h / 2.0
        x1, y1 = cx + w / 2.0, cy + h / 2.0
        lines, arcs = rr_lines(x0, y0, x1, y1, r)
        sh = self.page.new_shape()
        for a, b, c, d in lines:
            sh.draw_line(fitz.Point(a * MM, b * MM), fitz.Point(c * MM, d * MM))
        for ax, ay, ar, s0, s1 in arcs:
            pts = arc_pts(ax, ay, ar, s0, s1)
            for p, q in zip(pts, pts[1:]):
                sh.draw_line(fitz.Point(p[0] * MM, p[1] * MM),
                             fitz.Point(q[0] * MM, q[1] * MM))
        sh.finish(color=col, width=width, dashes=dash)
        sh.commit()

    def text(self, x, y, txt, size=6.0, col=C_TXT, ha="left"):
        wpt = fitz.get_text_length(txt, fontname=FONT, fontsize=size)
        xx = x * MM - (wpt / 2.0 if ha == "center" else (wpt if ha == "right" else 0.0))
        self.page.insert_text((xx, y * MM), txt, fontsize=size, fontname=FONT,
                              color=col)

    def dim_h(self, x1, x2, y, txt, size=6.0):
        self.line(x1, y, x2, y, C_DIM, 0.3)
        for x in (x1, x2):
            self.line(x, y - 1.2, x, y + 1.2, C_DIM, 0.3)
        self.text((x1 + x2) / 2.0, y - 0.9, txt, size, C_DIM, "center")

    def dim_v(self, y1, y2, x, txt, size=6.0):
        self.line(x, y1, x, y2, C_DIM, 0.3)
        for y in (y1, y2):
            self.line(x - 1.2, y, x + 1.2, y, C_DIM, 0.3)
        self.text(x - 0.9, (y1 + y2) / 2.0, txt, size, C_DIM, "center")

    def badge(self, n, x, y, r=2.0):
        self.circle(x, y, r, C_BADGE, 0.35)
        self.text(x, y + 1.2, str(n), 5.2, C_BADGE, "center")


def draw_front(pg, fx=22.0, fy=34.0):
    """1:1 front view of the V3 case (x to the right, y up)."""
    def px(x):
        return fx + x

    def py(y):
        return fy + (H - y)

    # outer outline 60 x 40 R3
    pg.rrect(px(W / 2), py(H / 2), W, H, P["R"], C_OUT, 0.5)
    # screen window
    pg.rrect(px(P["SCR_CX"]), py(P["SCR_CY"]), P["WIN_W"], P["WIN_H"],
             P["WIN_R"], C_OUT, 0.5)
    # deck aperture (open part of the front): heavy dashed boundary
    pg.rect(px(P["WALL"]), py(P["DECK_Y1"]), px(W - P["WALL"]),
            py(P["DECK_Y0"]), C_GRN, 0.6, dash="[2 1] 0")
    # PCB outline, shown only where it forms the deck (the rest sits under the bezel)
    pg.rect(px(W / 2 - P["PCB_W"] / 2), py(P["DECK_Y1"]),
            px(W / 2 + P["PCB_W"] / 2), py(P["DECK_Y0"]),
            C_PCB, 0.3, dash="[3 1.5] 0")
    # screw holes through the frame
    for (sx, sy) in P["POST_XY"]:
        pg.circle(px(sx), py(sy), P["SCR_HOLE_D"] / 2.0, C_HOLE, 0.4)
    # micro switches + printed levers on the deck
    for (mx, my) in P["MSW_XY"]:
        pg.rect(px(mx - 6.4), py(my + 2.9), px(mx + 6.4), py(my - 2.9),
                C_HOLE, 0.3, dash="[1.5 1] 0")
        pg.rect(px(mx - 1.5), py(my + 1.5), px(mx + 1.5), py(my - 1.5),
                C_HOLE, 0.3)
    # tact switches (5.1 square, bare tops)
    for (tx, ty) in P["TACT_XY"]:
        pg.rect(px(tx - 2.55), py(ty + 2.55), px(tx + 2.55), py(ty - 2.55),
                C_HOLE, 0.3, dash="[1.5 1] 0")
    # wheel slot on the right wall (dashed, hidden)
    pg.rect(px(W - 1.5), py(P["WHL_CY"] + 8.0), px(W), py(P["WHL_CY"] - 8.0),
            C_DIM, 0.3, dash="[2 1] 0")
    # left wall openings (hidden edges)
    for (y0, y1) in ((P["USBC"][0], P["USBC"][1]), (P["PWR"][0], P["PWR"][1])):
        pg.rect(px(0.0), py(y1), px(1.5), py(y0), C_DIM, 0.3, dash="[2 1] 0")
    # back-shell screw posts (hidden)
    for (sx, sy) in P["POST_XY"]:
        pg.circle(px(sx), py(sy), 3.0, C_REF, 0.25, dash="[2 1.5] 0")

    # dimensions
    pg.dim_h(px(0), px(W), py(0) + 6.0, "60.0")
    pg.dim_v(py(H), py(0), px(0) - 6.0, "40.0")
    pg.dim_h(px(P["SCR_CX"] - P["WIN_W"] / 2), px(P["SCR_CX"] + P["WIN_W"] / 2),
             py(H) - 2.6, "34.5 屏窗", 5.2)
    pg.dim_v(py(P["SCR_CY"] + P["WIN_H"] / 2), py(P["SCR_CY"] - P["WIN_H"] / 2),
             px(P["SCR_CX"] + P["WIN_W"] / 2) + 7.0, "18.5")
    pg.dim_h(px(P["MSW_XY"][0][0]), px(P["MSW_XY"][1][0]),
             py(11.3), "32.0 微动中心距", 5.4)
    # badges
    pg.badge(1, px(P["SCR_CX"]), py(P["SCR_CY"]), 1.8)
    pg.badge(2, px(P["MSW_XY"][0][0]), py(P["MSW_XY"][0][1]) - 6.5, 1.8)
    pg.badge(3, px(P["TACT_XY"][0][0]), py(P["TACT_XY"][0][1]) - 5.5, 1.8)
    pg.badge(4, px(W - 3.0), py(P["WHL_CY"]), 1.8)
    pg.badge(5, px(3.0), py(4.0), 1.8)
    pg.badge(6, px(W / 2), py(9.6), 1.8)
    pg.text(px(W / 2), py(0) + 10.5, "前视 1:1（屏面 + 半开放甲板）", 6.4, C_TXT, "center")


def draw_side(pg, sx=112.0, sy=34.0):
    """1:1 right-side view: 40 wide (y) x 22 deep (z)."""
    def px(y):
        return sx + y

    def py(z):
        return sy + (D - z)

    # outer profile
    pg.rect(px(0), py(D), px(H), py(0), C_OUT, 0.5)
    # front shell (z 18..22) outline
    pg.rect(px(0), py(D), px(H), py(18.0), C_OUT, 0.35)
    # back shell pocket (z 1.5..18)
    pg.rect(px(P["WALL"]), py(18.0), px(H - P["WALL"]), py(1.5), C_REF, 0.3,
            dash="[3 1.5] 0")
    # z stack table
    tx, tw, sc = 168.0, 8.0, 2.2
    top = sy - 2.0
    pg.text(tx + tw / 2.0, sy - 7.0, "z 层叠 2.2:1（后→前，mm）", 5.8, C_TXT,
            "center")
    for name, z0, z1 in STACK:
        y0 = top + (D - z1) * sc
        y1 = top + (D - z0) * sc
        pg.rect(tx, y0, tx + tw, y1, C_OUT, 0.3)
        pg.line(tx + tw + 0.8, (y0 + y1) / 2.0, tx + tw + 3.0, (y0 + y1) / 2.0,
                C_REF, 0.3)
        if (z1 - z0) >= 1.0:
            pg.text(tx + tw + 4.0, (y0 + y1) / 2.0 + 0.9,
                    "%s  %.1f–%.1f" % (name, z0, z1), 5.0, C_TXT)
    # wheel circle (dashed) on the right wall
    pg.circle(px(P["WHL_CY"]), py(P["WHL_CZ"]), P["WHL_D"] / 2.0, C_DIM, 0.4,
              dash="[2 1] 0")
    pg.text(px(P["WHL_CY"]), py(P["WHL_CZ"]) + 9.5, "拨轮 φ14.5", 5.2, C_DIM,
            "center")
    # ports on the left wall
    y0, y1, z0, z1 = P["USBC"]
    pg.rect(px(y0), py(z1), px(y1), py(z0), C_GRN, 0.4)
    pg.text(px(0.0), py(0.0) + 3.6, "USB-C 9.0x3.5 / 开关 13x6（左壁）", 4.8,
            C_TXT)
    y0, y1, z0, z1 = P["PWR"]
    pg.rect(px(y0), py(z1), px(y1), py(z0), C_DIM, 0.4)

    # micro switch protrusion (above the deck)
    mx, my = P["MSW_XY"][0]
    pg.rect(px(my - 2.9), py(D + 7.3), px(my + 2.9), py(D), C_REF, 0.3,
            dash="[2 1] 0")
    pg.rect(px(my - 1.5), py(D + 7.3 + 10.0), px(my + 1.5), py(D + 7.3),
            C_REF, 0.3, dash="[2 1] 0")
    pg.dim_v(py(D), py(0), px(H) + 4.0, "")
    pg.text(px(H) + 6.0, py(D / 2.0) + 1.0, "22.0", 5.6, C_DIM)
    pg.text(px(H / 2.0), sy + D + 10.0, "右视 1:1（厚 22）", 6.2, C_TXT, "center")


def draw_text_block(pg):
    pg.text(20.0, 18.0, "car-edc  V3 赛车版结构 v3.0（60×40×22，第一版评审，不打印）", 8.0)
    pg.text(20.0, 24.0, "打印：A4 横向 / 100 %（实际大小）/ 不要勾选“适合页面”；先用下方 60 mm 校核尺验证", 5.6)
    pg.text(20.0, 27.5, "用途：剪下拿在手里比握感、比拇指到拨轮/微动的位置；1:1 校核屏窗与甲板开口", 5.6)

    blocks = [
        (20.0, 100.0, "图例（1:1，可剪下试握）", [
            "1  屏窗 34.5×18.5 R1，屏下压 1.2 边框（泡棉 0.8）",
            "2  长柄微动 ×2（油门左 / 刹车右），本体 12.8×5.8×7.3",
            "3  启动/模式 2×5.1 轻触（露头无帽）",
            "4  SIQ-02FVS3-360 拨轮 φ14.5，轮缘露出 3 mm",
            "5  左壁：USB-C 9.0×3.5 + 电源开关 13×6",
            "6  半开放甲板：PCB 直接当甲板，四周 1.5 凸边",
        ]),
        (120.0, 100.0, "关键尺寸（mm，待实测复核）", [
            "外形 60×40×22，四角 R3，壁厚 1.5",
            "屏窗 34.5×18.5，中心距上边 12.75",
            "甲板开口 y 2.5–16.5（高 14）；PCB 55×35×1.6",
            "微动中心 (14,7) / (46,7)，柄朝上；轻触 (24,12.5)/(36,12.5)",
            "拨轮中心高 z=14，槽宽 15（y 2.5–17.5），露出 3",
            "2×M2 自攻 @ (4.7,36)/(55.3,36) + 后侧卡扣",
        ]),
        (196.0, 100.0, "注意", [
            "本图为结构评审稿：器件外形（拨轮/微动/屏模块）",
            "均为按规格书推算，未拿到实物实测值。",
            "电池 903040 与 20 mm 喇叭必须实测后再定 z 层。",
            "喇叭腔 6.6 cm³（目标 ≥4 cm³），后腔需密封。",
            "文件：exports/render_v3_*.png 为 3D 评审图。",
        ]),
    ]
    for x, y, title, lines in blocks:
        pg.text(x, y, title, 6.4)
        for i, line in enumerate(lines):
            pg.text(x, y + 4.6 + i * 4.2, line, 5.2)

    # 60 mm calibration ruler
    rx, ry = 20.0, 190.0
    pg.line(rx, ry, rx + 60.0, ry, C_OUT, 0.4)
    for i in range(61):
        h = 3.0 if i % 10 == 0 else (2.0 if i % 5 == 0 else 1.2)
        pg.line(rx + i, ry, rx + i, ry - h, C_OUT, 0.3)
    pg.text(rx + 60.0 + 3.0, ry + 1.0, "mm  校核尺（应为 60 mm）", 5.4)


def build_pdf(path_pdf, path_png):
    doc = fitz.open()
    pg = Page(doc)
    draw_text_block(pg)
    draw_front(pg)
    draw_side(pg)
    doc.save(path_pdf)
    doc.close()

    d = fitz.open(path_pdf)
    d[0].get_pixmap(dpi=120).save(path_png)
    d.close()
    print("PDF :", path_pdf, os.path.getsize(path_pdf))
    print("PNG :", path_png)


def build_dxf(path):
    """R12 ASCII DXF: front view outline + window + apertures + screw holes."""
    out = ["0", "SECTION", "2", "HEADER", "9", "$ACADVER", "1", "AC1009",
           "9", "$INSUNITS", "70", "4", "9", "$MEASUREMENT", "70", "1",
           "0", "ENDSEC", "0", "SECTION", "2", "TABLES", "0", "TABLE",
           "2", "LAYER", "70", "4",
           "0", "LAYER", "2", "OUTLINE", "70", "0", "62", "7", "6", "CONTINUOUS",
           "0", "LAYER", "2", "HOLES", "70", "0", "62", "1", "6", "CONTINUOUS",
           "0", "LAYER", "2", "REF", "70", "0", "62", "8", "6", "DASHED",
           "0", "ENDTAB", "0", "ENDSEC", "0", "SECTION", "2", "ENTITIES"]

    def line(x1, y1, x2, y2, layer="OUTLINE"):
        out.extend(["0", "LINE", "8", layer, "10", "%.4f" % x1, "20", "%.4f" % y1,
                    "30", "0", "11", "%.4f" % x2, "21", "%.4f" % y2, "31", "0"])

    def circle(cx, cy, r, layer="HOLES"):
        out.extend(["0", "CIRCLE", "8", layer, "10", "%.4f" % cx, "20", "%.4f" % cy,
                    "30", "0", "40", "%.4f" % r])

    def rect(x0, y0, x1, y1, layer="OUTLINE"):
        line(x0, y0, x1, y0, layer)
        line(x1, y0, x1, y1, layer)
        line(x1, y1, x0, y1, layer)
        line(x0, y1, x0, y0, layer)

    # frame from (20,20) to (80,60) in paper mm, y up in DXF
    ox, oy = 20.0, 20.0
    rect(ox, oy, ox + W, oy + H)
    wx0 = ox + P["SCR_CX"] - P["WIN_W"] / 2
    wy0 = oy + P["SCR_CY"] - P["WIN_H"] / 2
    rect(wx0, wy0, wx0 + P["WIN_W"], wy0 + P["WIN_H"])
    # deck aperture
    rect(ox + P["WALL"], oy + P["DECK_Y0"], ox + W - P["WALL"],
         oy + P["DECK_Y1"], "REF")
    # pcb + battery + speaker references
    rect(ox + W / 2 - P["PCB_W"] / 2, oy + H / 2 - P["PCB_H"] / 2,
         ox + W / 2 + P["PCB_W"] / 2, oy + H / 2 + P["PCB_H"] / 2, "REF")
    circle(ox + P["SPK_CX"], oy + P["SPK_CY"], P["SPK_D"] / 2, "REF")
    # screw holes
    for (sx, sy) in P["POST_XY"]:
        circle(ox + sx, oy + sy, P["SCR_HOLE_D"] / 2)

    # side view at x offset 80
    sx = 80.0
    rect(sx, oy, sx + H, oy + D, "REF")
    out.extend(["0", "ENDSEC", "0", "EOF"])
    with open(path, "w", encoding="ascii", newline="\n") as f:
        f.write("\n".join(out) + "\n")
    print("DXF :", path, os.path.getsize(path))


def main():
    pdf = os.path.join(EXP, "front_template_1to1_v3.pdf")
    png = os.path.join(PROBE, "template_preview_v3.png")
    dxf = os.path.join(EXP, "front_template_1to1_v3.dxf")
    build_pdf(pdf, png)
    build_dxf(dxf)
    with open(dxf, "rb") as f:
        data = f.read()
    with open(os.path.join(EXP, "case_v3_openings.dxf"), "wb") as f:
        f.write(data)
    print("DXF :", os.path.join(EXP, "case_v3_openings.dxf"), len(data))


if __name__ == "__main__":
    main()
