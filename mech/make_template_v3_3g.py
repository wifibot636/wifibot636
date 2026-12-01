"""make_template_v3_3b.py - car-edc V3.3g "left dial + vertical pedals" 1:1 A4 top view.

Lead m02017 (single layout, no A/B):
  * steering dial on the LEFT: disc centre case (9.0, 8.7), dia 14.5,
    disc x 1.75..16.25 / y 1.45..15.95 (left wall clearance 0.25)
  * two long-lever micro switches rotated 90 deg (body 5.8 x 12.8) moved up in
    y; the printed lever arm points +y (up, towards the screen) like a pedal.
    Order: brake inner (x 26), throttle outer (x 46); body centre y = 9.0,
    lever tip y = 14.9 -> 1.6 mm below the screen frame edge (16.5)
  * tacts: ignition SW6 (36, 12.0), mode SW7 (53, 5.5)
  * shell geometry is identical to v3.2-A (STL re-validated, not printable)

Outputs:
    exports/top_template_1to1_v3_3.pdf / .dxf
    probe/top_template_1to1_v3_3.png
"""
import os
import math
import fitz

from make_template_v3 import (Page, P, MM, C_OUT, C_HOLE, C_REF, C_PCB,
                              C_DIM, C_TXT, C_BADGE, C_GRN)

HERE = os.path.dirname(os.path.abspath(__file__))
EXP = os.path.join(HERE, "exports")
PROBE = os.path.join(HERE, "probe")
PAGE_W, PAGE_H = 297.0, 210.0

W, H, R, WALL = P["W"], P["H"], P["R"], P["WALL"]
WIN_W, WIN_H = P["WIN_W"], P["WIN_H"]
SCR_CX, SCR_CY = P["SCR_CX"], P["SCR_CY"]
POST_XY = [(4.7, 36.0), (55.3, 36.0)]

DIAL_CX, DIAL_CY, DIAL_R = 18.25, 8.7, 7.25
ENC_W, ENC_H = 11.1, 10.0
ENC_PAD_R = 7.80                      # Lead m02511: pad ring r7.8
SW_X, SW_Y = 5.8, 12.8               # body after 90 deg rotation
SW_T = 7.3
LEVER_W, LEVER_Y0, LEVER_Y1 = 4.0, 9.0, 14.9
TACT, TACT_H = 5.1, 4.5
USBC = (9.8, 3.8, 7.8)
PWR = (6.0, 3.5, 14.6)
SCREEN_FRAME_BOTTOM = 16.5

BRAKE = (30.0, 9.0)
THROTTLE = (50.0, 9.0)
IGNITION = (36.5, 12.5)
MODE = (41.5, 5.5)

FX, FY = 22.0, 34.0


def fx(x):
    return FX + x


def fy(y):
    return FY + (H - y)


def _dash(pg, x1, y1, x2, y2, col=C_REF, w=0.3, on=1.2, off=0.9):
    length = math.hypot(x2 - x1, y2 - y1)
    if length <= 0:
        return
    t = 0.0
    while t < length:
        t1 = min(t + on, length)
        pg.line(x1 + (x2 - x1) * t / length, y1 + (y2 - y1) * t / length,
                x1 + (x2 - x1) * t1 / length, y1 + (y2 - y1) * t1 / length, col, w)
        t += on + off


def line(pg, x1, y1, x2, y2, col=C_OUT, w=0.4, dash=False):
    if dash:
        _dash(pg, x1, y1, x2, y2, col, w)
    else:
        pg.line(x1, y1, x2, y2, col, w)


def rect(pg, x0, y0, x1, y1, col, w, dash=False):
    line(pg, x0, y0, x1, y0, col, w, dash)
    line(pg, x1, y0, x1, y1, col, w, dash)
    line(pg, x1, y1, x0, y1, col, w, dash)
    line(pg, x0, y1, x0, y0, col, w, dash)


def cross(pg, x, y, r=1.2, col=C_DIM, w=0.3):
    pg.line(x - r, y, x + r, y, col, w)
    pg.line(x, y - r, x, y + r, col, w)


def draw_top(pg):
    # body, screen window, deck opening, PCB
    pg.rrect(fx(W / 2), fy(H / 2), W, H, R, C_OUT, 0.6)
    pg.rrect(fx(SCR_CX), fy(SCR_CY), WIN_W, WIN_H, 1.0, C_OUT, 0.55)
    rect(pg, fx(WALL), fy(16.5), fx(W - WALL), fy(2.5), C_REF, 0.3, True)
    rect(pg, fx(2.5), fy(37.5), fx(57.5), fy(2.5), C_PCB, 0.3, True)

    # dial (LEFT) + keep-out + encoder body
    pg.circle(fx(DIAL_CX), fy(DIAL_CY), DIAL_R + 0.3, C_GRN, 0.4, "[0.9 0.9] 0")
    pg.circle(fx(DIAL_CX), fy(DIAL_CY), DIAL_R, C_OUT, 0.7)
    cross(pg, fx(DIAL_CX), fy(DIAL_CY), 2.0, C_OUT, 0.5)
    rect(pg, fx(DIAL_CX - ENC_W / 2), fy(DIAL_CY + ENC_H / 2),
         fx(DIAL_CX + ENC_W / 2), fy(DIAL_CY - ENC_H / 2), C_REF, 0.35, True)
    # hw-eda v0.3g: true body is rot90 = 10 (x) x 11.1 (y); A/S/C/B pads sit on
    # a r7.72 ring outside the body bbox (still on the board, outside keep-out)
    rect(pg, fx(DIAL_CX - 5.0), fy(DIAL_CY + 11.1 / 2),
         fx(DIAL_CX + 5.0), fy(DIAL_CY - 11.1 / 2), C_REF, 0.35, True)
    pg.circle(fx(DIAL_CX), fy(DIAL_CY), ENC_PAD_R, C_REF, 0.3, "[0.9 0.9] 0")
    for py in (4.70, 7.23, 10.17, 12.70):
        rect(pg, fx(25.52), fy(py + 0.45), fx(26.42), fy(py - 0.45), C_HOLE, 0.4)

    # pedals: rotated body + lever arm pointing +y (up)
    for nm, (cx, cy) in (("刹车 SW10", BRAKE), ("油门 SW9", THROTTLE)):
        rect(pg, fx(cx - SW_X / 2), fy(cy + SW_Y / 2),
             fx(cx + SW_X / 2), fy(cy - SW_Y / 2), C_HOLE, 0.5)
        cross(pg, fx(cx), fy(cy), 1.6)
        rect(pg, fx(cx - LEVER_W / 2), fy(LEVER_Y1),
             fx(cx + LEVER_W / 2), fy(LEVER_Y0), C_GRN, 0.65)
        # lever sweep envelope (dashed)
        rect(pg, fx(cx - LEVER_W / 2 - 0.5), fy(LEVER_Y1 + 0.5),
             fx(cx + LEVER_W / 2 + 0.5), fy(LEVER_Y0 - 0.5), C_DIM, 0.3, True)

    # tacts
    for nm, (cx, cy) in (("点火 SW6", IGNITION), ("模式 SW7", MODE)):
        rect(pg, fx(cx - TACT / 2), fy(cy + TACT / 2), fx(cx + TACT / 2),
             fy(cy - TACT / 2), C_HOLE, 0.45)
        cross(pg, fx(cx), fy(cy), 3.0, C_OUT, 0.5)

    # finger reach band
    _dash(pg, fx(18.0), fy(0.8), fx(56.0), fy(0.8), C_DIM, 0.35)
    _dash(pg, fx(18.0), fy(0.8), fx(18.0), fy(13.0), C_DIM, 0.3)
    _dash(pg, fx(56.0), fy(0.8), fx(56.0), fy(13.0), C_DIM, 0.3)
    _dash(pg, fx(18.0), fy(13.0), fx(56.0), fy(13.0), C_DIM, 0.3)
    pg.text(fx(20.0), fy(0.8) + 3.4, "手指可达区（拇指，参考）· 微动柄扫掠见虚线", size=3.6,
            col=C_DIM)

    # v3.3e: final left-wall opening (6.0 along y) + slider-cap outline
    _dash(pg, fx(1.5), fy(12.2), fx(1.5), fy(18.2), C_HOLE, 0.5)
    _dash(pg, fx(0.0), fy(12.2), fx(1.5), fy(12.2), C_HOLE, 0.45)
    _dash(pg, fx(0.0), fy(18.2), fx(1.5), fy(18.2), C_HOLE, 0.45)
    rect(pg, fx(-1.0), fy(17.7), fx(2.0), fy(12.7), C_GRN, 0.45, True)
    pg.badge(10, fx(0.5), fy(13.0), 1.6)

    # screws + left wall ports
    for px, py in POST_XY:
        pg.circle(fx(px), fy(py), 3.0, C_REF, 0.35)
        pg.circle(fx(px), fy(py), 1.35, C_HOLE, 0.5)
        cross(pg, fx(px), fy(py), 1.6)
    # v3.3g: left-wall openings drawn ALONG the wall (true y extent, 1:1)
    for (oy0, oy1, tlabel, ty) in ((2.9, 12.7, "USB-C 9.8", 8.0),
                                    (11.6, 17.6, "SW1 6.0", 15.2)):
        pg.line(fx(0.0), fy(oy0), fx(0.0), fy(oy1), C_HOLE, 1.3)
        _dash(pg, fx(-1.8), fy(oy0), fx(0.0), fy(oy0), C_HOLE, 0.4)
        _dash(pg, fx(-1.8), fy(oy1), fx(0.0), fy(oy1), C_HOLE, 0.4)
        pg.text(fx(1.2), fy(ty), tlabel, size=3.0, col=C_HOLE)

    # dimensions
    pg.dim_h(fx(0), fx(W), fy(0) + 10.0, "60.0", size=4.6)
    pg.dim_v(fy(0), fy(H), fx(0) - 9.0, "40.0", size=4.6)
    pg.dim_h(fx(SCR_CX - WIN_W / 2), fx(SCR_CX + WIN_W / 2),
             fy(SCR_CY + WIN_H / 2) + 2.6, "34.5 屏窗", size=4.6)
    pg.dim_v(fy(SCR_CY - WIN_H / 2), fy(SCR_CY + WIN_H / 2), fx(SCR_CX) + 21.0,
             "18.5", size=4.6)
    pg.dim_h(fx(0), fx(DIAL_CX), fy(0) + 2.8, "18.25 盘心", size=4.2)
    pg.dim_h(fx(DIAL_CX - DIAL_R), fx(DIAL_CX + DIAL_R),
             fy(DIAL_CY + DIAL_R) + 2.2, "Ø14.5", size=4.2)
    pg.dim_h(fx(BRAKE[0]), fx(THROTTLE[0]), fy(0) + 6.4, "20.0 中心距", size=4.2)
    pg.dim_v(fy(LEVER_Y1), fy(SCREEN_FRAME_BOTTOM), fx(THROTTLE[0]) + 6.2,
             "1.6", size=3.8)

    # badges (kept inside the feature areas so nothing overlaps the labels)
    pg.badge(1, fx(SCR_CX), fy(SCR_CY + WIN_H / 2) + 6.2)
    pg.badge(2, fx(DIAL_CX), fy(DIAL_CY + 4.6), 1.8)
    pg.badge(3, fx(BRAKE[0]), fy(BRAKE[1] - 4.8), 1.8)
    pg.badge(4, fx(THROTTLE[0]), fy(THROTTLE[1] - 4.8), 1.8)
    pg.badge(5, fx(IGNITION[0]) + 3.6, fy(IGNITION[1]) - 3.6, 1.8)
    pg.badge(6, fx(MODE[0]) + 4.2, fy(MODE[1]) + 1.0, 1.8)

    # short feature names (coordinates are in the legend below)
    pg.text(fx(30.0), fy(1.6), "刹车", size=2.8, col=C_HOLE, ha="center")
    pg.text(fx(50.0), fy(1.6), "油门", size=2.8, col=C_HOLE, ha="center")
    pg.text(fx(36.5), fy(9.0), "点火", size=2.8, col=C_HOLE, ha="center")
    pg.text(fx(41.5), fy(1.6), "模式", size=2.8, col=C_HOLE, ha="center")


def draw_text(pg):
    pg.text(FX - 2.0, 12.0,
            "c a r - e d c    V 3 . 3 g 左盘竖踏（J1 换非沉板 · USB-C 开口重切）"
            "    1 : 1 顶视模板", size=9.8, col=C_TXT)
    pg.text(FX - 2.0, 17.4,
            "打印：A4 横向 / 100 %（实际大小）/ 不勾选“适合页面”；先用下方 60 mm 校核尺验证。"
            "壳体沿用 v3.2-A（仅左壁 USB-C 开口重切）；本页核对左盘 + 竖踏 + 两个左壁开口。", size=5.0, col=C_TXT)
    pg.text(FX - 2.0, 21.4,
            "盘心 (18.25,8.7)，盘缘 x11.0-25.5；J1 换非沉板 USB-C（本体 x0.98-9.42 / y3.17-12.43，前脸 x0.93）；"
            "左壁开口：USB-C 9.8×3.8 @ y2.9-12.7 / z17.7-21.5 + SW1 6.0×3.5 @ y11.6-17.6 / z17.8-21.3（两孔在 y11.6-12.7 合并）。",
            size=4.8, col=C_DIM)
    pg.text(FX - 2.0, 25.6,
            "SW1 定 2a：MSK12C02（H1.4 卧贴）+ P-MOS AO3401A 走 1A；"
            "两柄转 90°、心 y9.0、朝 +y；刹车 x30、油门 x50。",
            size=4.8, col=C_DIM)

    lx, ly = FX - 2.0, 88.0
    pg.text(lx, ly, "图例（1:1，可直接剪下比对）", size=5.4, col=C_TXT)
    items = [
        ("1", "屏窗 34.5x18.5 R1（前壳屏框，屏下压 1.2）"),
        ("2", "方向盘 SW8：盘 Ø14.5，盘心 (18.25,8.7)；盘缘 x11.0-25.5，距屏框 0.55"),
        ("3", "刹车 SW10 @(30.0,9.0)：本体转 90° = 5.8x12.8，内侧；距盘缘 1.6"),
        ("4", "油门 SW9 @(50.0,9.0)：同转 90°，最右；两心距 x 20.0"),
        ("5", "点火 SW6 @(36.5,12.5)：H4.5 轻触，帽顶 z22.5"),
        ("6", "模式 SW7 @(41.5,5.5)：H4.5 轻触，靠中下"),
        ("7", "打印长柄（绿实线，朝 +y）：宽 4，y9.0→14.9"),
        ("8", "2xM2 自攻 @(4.7,36)/(55.3,36)（壳体不变）"),
        ("9", "左壁 USB-C 开口（v3.3g）：9.8(y)x3.8(z) @ y2.9-12.7 / z17.7-21.5；SW1 开口 6.0x3.5 @ y11.6-17.6（两孔合并）"),
        ("10", "滑块帽（v3.3h）：待 MSK12C02 拨柄实测后出图；本页仅评审"),
    ]
    for i, (n, txt) in enumerate(items):
        yy = ly + 5.6 + i * 5.2
        pg.badge(int(n), lx + 2.0, yy - 0.9)
        pg.text(lx + 5.6, yy, txt, size=3.9, col=C_TXT)

    kx, ky = 150.0, 88.0
    pg.text(kx, ky, "关键尺寸 / 间隙自检（mm）", size=5.4, col=C_TXT)
    rows = [
        "整机 60x40x22 不变；甲板开口 55x14（y2.5-16.5）；PCB 55x35 R2 居中",
        "盘：盘缘 x11.0-25.5 / y1.45-15.95；距屏框下沿 0.55；距 J1 净 2.5、距 SW1 净 1.8",
        "编码器本体 rot90 x13.25-23.25 / y3.15-14.25；焊盘环 r7.8（keepout 外 0.17）",
        "焊盘 A/S/C/B @x25.97 / y4.70/7.23/10.17/12.70；距刹车本体 0.68（方焊盘保守）",
        "微动本体 bbox：刹车 x27.1-32.9、油门 x47.1-52.9，y 均 2.6-15.4（在 PCB 上）",
        "长柄扫掠：x±2.5、y8.5-15.4；柄尖距屏框下沿 1.6（≥1.5 要求）",
        "轻触：点火距刹车本体 1.05、距刹车柄扫掠 1.45；距油门本体 8.05",
        "轻触：模式距油门本体 3.05、距右壁内面 14.45、距底内壁 1.45；两轻触间距 1.9",
        "两轻触 H4.5：帽顶 z22.5 与盘顶 z22 差 0.5（基本齐平）",
        "SW1' MSK12C02 本体 8.07×5.58×1.4 @ x2.50-8.08 / y11.14-19.20，z18-19.4；盘缘净 2.92",
        "左壁开口：USB-C 9.8x3.8 @ y2.9-12.7 / z17.7-21.5；SW1 6.0x3.5 @ y11.6-17.6；两孔 y11.6-12.7 合并（立面 17.7-19.5，上方开敞）",
        "滑块帽 5×3×2.5（圆角、出壁 1.0、帽顶 z21.9）：独立 STL 已出",
        "SWD 窗 / RGB / 电池 / 喇叭 / 螺丝孔：壳体不变，按 v3.2-A 保留",
    ]
    for i, s in enumerate(rows):
        pg.text(kx, ky + 5.2 + i * 4.2, s, size=3.8, col=C_TXT)

    nx, ny = 150.0, 152.0
    pg.text(nx, ny, "注意（候选，仅评审，不打印壳体）", size=5.4, col=C_TXT)
    notes = [
        "1. 本页为 v3.3g 评审：J1 换非沉板 USB-C（C9900000202），壳体仅重切左壁 USB-C 开口；SW1 开口按批准值 y11.6-17.6。",
        "2. USB-C 开口 9.8(y)x3.8(z) @ y2.9-12.7 / z17.7-21.5；甲板区立面只到 z19.5，实际开口 17.7-19.5，其上方为开敞甲板（无残壁）。",
        "3. 左壁开关开口 6.0(y)x3.5(z) @ y11.6-17.6 / z17.8-21.3；与 USB-C 开口在 y11.6-12.7 重叠 → 合并为一处连续开口。",
        "4. SW1 本体 bbox x2.50-8.08 / y11.14-19.20，z18-19.4；盘缘距本体净 2.92。",
        "5. 拨柄中心 (5.3,15.2)、沿 y 行程 ~2.0（实物核）；滑块帽 5×3×2.5 单出 STL，扣柄、出壁 1.0、帽顶 z21.9（v3.3h 定稿）。",
        "6. 踏板本体心 y=9.0 使本体落在 PCB 上（y≥2.5），柄尖离屏框下沿 1.6。",
        "7. Q2 (6,28) / R20 (8.5,30) 正面 z18-19.1：均在屏模块投影（x≥10）之外，距屏框下沿 ≥1.4，不顶壳。",
        "8. 壳体（前/后壳）除左壁两个开口外与 v3.2-A 几何相同；两件 STL 水密复核通过。",
        "9. 滑块帽（v3.3h）等 MSK12C02 拨柄实测后出；本页仅评审，不打印壳体、不下单。",
    ]
    for i, s in enumerate(notes):
        pg.text(nx, ny + 5.4 + i * 4.4, s, size=3.8, col=C_TXT)

    ry = 196.0
    pg.line(FX, ry, FX + 60.0, ry, C_TXT, 0.6)
    for i in range(0, 61):
        hh = 2.2 if i % 10 == 0 else (1.2 if i % 5 == 0 else 0.7)
        pg.line(FX + i, ry, FX + i, ry - hh, C_TXT, 0.4)
        if i % 10 == 0:
            pg.text(FX + i, ry + 4.0, str(i), size=4.6, col=C_TXT)
    pg.text(FX + 62.0, ry + 1.2, "mm  校核尺（这段应为 60 mm）", size=4.8, col=C_TXT)


def build_pdf(path_pdf, path_png):
    doc = fitz.open()
    pg = Page(doc)
    draw_top(pg)
    draw_text(pg)
    doc.save(path_pdf)
    d = fitz.open(path_pdf)
    d[0].get_pixmap(dpi=120).save(path_png)
    d.close()
    doc.close()


class Dxf:
    def __init__(self):
        self.out = []
        self.layers = ["OUTLINE", "HOLES", "REF", "DEVICES", "TEXT"]

    def _hdr(self):
        o = ["0", "SECTION", "2", "HEADER", "9", "$ACADVER", "1", "AC1009",
             "9", "$INSUNITS", "70", "4", "9", "$MEASUREMENT", "70", "1",
             "0", "ENDSEC", "0", "SECTION", "2", "TABLES", "0", "TABLE", "2",
             "LAYER", "70", str(len(self.layers))]
        for i, nm in enumerate(self.layers):
            o += ["0", "LAYER", "2", nm, "70", "0", "62", str(7 - (i % 7)),
                  "6", "CONTINUOUS"]
        o += ["0", "ENDTAB", "0", "ENDSEC", "0", "SECTION", "2", "ENTITIES"]
        return o

    def line(self, x1, y1, x2, y2, layer="OUTLINE"):
        self.out += ["0", "LINE", "8", layer, "10", "%.4f" % x1, "20", "%.4f" % y1,
                     "11", "%.4f" % x2, "21", "%.4f" % y2]

    def circle(self, cx, cy, r, layer="HOLES"):
        self.out += ["0", "CIRCLE", "8", layer, "10", "%.4f" % cx, "20", "%.4f" % cy,
                     "40", "%.4f" % r]

    def text(self, x, y, s, layer="TEXT", h=2.0):
        s = s.encode("ascii", "replace").decode("ascii")
        self.out += ["0", "TEXT", "8", layer, "10", "%.4f" % x, "20", "%.4f" % y,
                     "40", "%.2f" % h, "1", s]

    def rect(self, x0, y0, x1, y1, layer="OUTLINE"):
        self.line(x0, y0, x1, y0, layer)
        self.line(x1, y0, x1, y1, layer)
        self.line(x1, y1, x0, y1, layer)
        self.line(x0, y1, x0, y0, layer)

    def save(self, path):
        with open(path, "w", encoding="ascii", newline="\r\n") as f:
            f.write("\n".join(self._hdr() + self.out + ["0", "ENDSEC", "0", "EOF"]))


def build_dxf(path):
    d = Dxf()
    pts = []
    for (cx, cy, a0) in ((3, 3, 180), (57, 3, 270), (57, 37, 0), (3, 37, 90)):
        for k in range(9):
            a = math.radians(a0 + k * 11.25)
            pts.append((cx + 3 * math.cos(a), cy + 3 * math.sin(a)))
    for i in range(len(pts)):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % len(pts)]
        d.line(x1, y1, x2, y2, "OUTLINE")
    d.rect(SCR_CX - WIN_W / 2, SCR_CY - WIN_H / 2, SCR_CX + WIN_W / 2,
           SCR_CY + WIN_H / 2, "OUTLINE")
    d.rect(WALL, 2.5, W - WALL, 16.5, "REF")
    d.rect(2.5, 2.5, 57.5, 37.5, "REF")
    d.circle(DIAL_CX, DIAL_CY, DIAL_R, "DEVICES")
    d.circle(DIAL_CX, DIAL_CY, DIAL_R + 0.3, "DEVICES")
    d.rect(DIAL_CX - ENC_W / 2, DIAL_CY - ENC_H / 2, DIAL_CX + ENC_W / 2,
           DIAL_CY + ENC_H / 2, "DEVICES")
    for cx, cy in (BRAKE, THROTTLE):
        d.rect(cx - SW_X / 2, cy - SW_Y / 2, cx + SW_X / 2, cy + SW_Y / 2, "DEVICES")
        d.rect(cx - LEVER_W / 2, LEVER_Y0, cx + LEVER_W / 2, LEVER_Y1, "DEVICES")
    for cx, cy in (IGNITION, MODE):
        d.rect(cx - TACT / 2, cy - TACT / 2, cx + TACT / 2, cy + TACT / 2, "DEVICES")
    for px, py in POST_XY:
        d.circle(px, py, 3.0, "HOLES")
        d.circle(px, py, 1.35, "HOLES")
    for (wdt, hgt, cy) in (USBC, PWR):
        d.line(0.0, cy - hgt / 2, 0.0, cy + hgt / 2, "HOLES")
    d.text(2, 38.8, "car-edc V3.3g LEFT DIAL (clears left-wall connectors) + VERTICAL PEDALS - "
                    "origin front lower-left, +x right, +y up (+y towards screen)", "TEXT", 0.8)
    d.text(2, 37.4, "dial centre (18.25,8.7) D14.5 z20-22; brake (30,9) throttle (50,9) "
                    "body 5.8x12.8 lever +y 9.0->14.9; ignition (36.5,12.5) mode (41.5,5.5) H4.5",
           "TEXT", 0.7)
    d.save(path)


def main():
    pdf = os.path.join(EXP, "top_template_1to1_v3_3g.pdf")
    png = os.path.join(PROBE, "top_template_1to1_v3_3g.png")
    dxf = os.path.join(EXP, "top_template_1to1_v3_3g.dxf")
    build_pdf(pdf, png)
    build_dxf(dxf)
    print("PDF :", pdf, os.path.getsize(pdf))
    print("PNG :", png)
    print("DXF :", dxf, os.path.getsize(dxf))


if __name__ == "__main__":
    main()
