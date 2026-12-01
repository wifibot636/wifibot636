"""make_template_v3_2.py - car-edc V3.2-A A4 1:1 TOP-VIEW template (review only).

V3.2-A = steering dial on the PCB front (deck) face: dia 14.5 disc, disc top at
z = 22 (flush with the front bezel top), encoder body 11.1 x 10 x 2 under the
disc, all on a plain 55 x 35 R2 PCB.  Throttle micro-switch stays at (14, 7),
the brake switch moves to (34, 5.9) to clear the dial, tacts stay at (24, 12.5)
and (36, 12.5).

Outputs
    exports/top_template_1to1_v3_2.pdf   1:1 A4 sheet (print at 100 %)
    exports/top_template_1to1_v3_2.dxf   same geometry, R12 ASCII, mm
    exports/case_v3_2_openings.dxf       copy of the DXF for the hw side
"""
import os
import fitz

from make_template_v3 import (Page, P, MM, C_OUT, C_HOLE, C_REF, C_PCB,
                              C_DIM, C_TXT, C_BADGE, C_GRN)

HERE = os.path.dirname(os.path.abspath(__file__))
EXP = os.path.join(HERE, "exports")
PROBE = os.path.join(HERE, "probe")
PAGE_W, PAGE_H = 297.0, 210.0

W, H, R = P["W"], P["H"], P["R"]
WALL = P["WALL"]
WIN_W, WIN_H = P["WIN_W"], P["WIN_H"]
SCR_CX, SCR_CY = P["SCR_CX"], P["SCR_CY"]
DECK_Y0, DECK_Y1 = 2.5, 16.5

DIAL_CX, DIAL_CY, DIAL_R = 51.0, 8.7, 7.25
DIAL_TOP_Z, DISC_T = 22.0, 2.0
ENC_W, ENC_H = 11.1, 10.0
SW_W, SW_H = 12.8, 5.8
LEV_W, LEV_H = 3.0, 3.0
SWEEP_W, SWEEP_H = 4.0, 7.0
TACT = 5.1
KEYS = [("油门 SW9", 14.0, 7.0, "throttle"), ("刹车 SW10", 34.0, 5.9, "brake")]
TACTS = [("点火 SW6", 24.0, 12.5), ("模式 SW7", 36.0, 12.5)]
POST_XY = [(4.7, 36.0), (55.3, 36.0)]
POGO_X = 5.2
USBC = (9.0, 3.5, 6.5)      # width, height, centre y
PWR = (13.0, 6.0, 14.0)     # width, height, centre y
USB_Z = (16.0, 19.5)
PWR_Z = (15.5, 19.5)

FX, FY = 22.0, 34.0        # 1:1 top view origin (page mm, bottom-left of body)
MX, MY, MSC = 22.0, 164.0, 0.5   # mirror inset (1:2 scale)


def fx(x):
    return FX + x


def fy(y):
    return FY + (H - y)


def line(pg, x1, y1, x2, y2, col=C_OUT, w=0.4, dash=None):
    if dash is None:
        pg.line(x1, y1, x2, y2, col, w)
    else:
        length = ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** 0.5
        t = 0.0
        while t < length:
            t1 = min(t + 1.2, length)
            pg.line(x1 + (x2 - x1) * t / length, y1 + (y2 - y1) * t / length,
                    x1 + (x2 - x1) * t1 / length, y1 + (y2 - y1) * t1 / length,
                    col, w)
            t += 2.1


def rect(pg, x0, y0, x1, y1, col, w, dash=None):
    line(pg, x0, y0, x1, y0, col, w, dash)
    line(pg, x1, y0, x1, y1, col, w, dash)
    line(pg, x1, y1, x0, y1, col, w, dash)
    line(pg, x0, y1, x0, y0, col, w, dash)


def cross(pg, x, y, r=1.0, col=C_DIM, w=0.3):
    pg.line(x - r, y, x + r, y, col, w)
    pg.line(x, y - r, x, y + r, col, w)


def key_shape(pg, px, py, name):
    """micro-switch body rectangle + lever + lever swing envelope."""
    rect(pg, px - SW_W / 2, py - SW_H / 2, px + SW_W / 2, py + SW_H / 2,
         C_HOLE, 0.45)
    rect(pg, px - SWEEP_W / 2, py - SWEEP_H / 2, px + SWEEP_W / 2,
         py + SWEEP_H / 2, C_REF, 0.3, "dash")
    rect(pg, px - LEV_W / 2, py - LEV_H / 2, px + LEV_W / 2, py + LEV_H / 2,
         C_GRN, 0.5)
    cross(pg, px, py, 1.2)


def draw_top(pg):
    # body + rounded corners
    pg.rrect(fx(W / 2), fy(H / 2), W, H, R, C_OUT, 0.6)
    # screen window
    pg.rrect(fx(SCR_CX), fy(SCR_CY), WIN_W, WIN_H, 1.0, C_OUT, 0.55)
    # deck aperture (front-shell rim) + PCB reference
    rect(pg, fx(WALL), fy(DECK_Y1), fx(W - WALL), fy(DECK_Y0), C_REF, 0.3, "dash")
    rect(pg, fx(2.5), fy(DECK_Y1), fx(57.5), fy(DECK_Y0), C_PCB, 0.3, "dash")
    # M2 posts
    for px, py in POST_XY:
        pg.circle(fx(px), fy(py), 3.0, C_REF, 0.35)
        pg.circle(fx(px), fy(py), 1.35, C_HOLE, 0.5)
        cross(pg, fx(px), fy(py), 1.6)
    # encoder: body + dial disc + centre
    rect(pg, fx(DIAL_CX - ENC_W / 2), fy(DIAL_CY + ENC_H / 2),
         fx(DIAL_CX + ENC_W / 2), fy(DIAL_CY - ENC_H / 2), C_REF, 0.35, "dash")
    pg.circle(fx(DIAL_CX), fy(DIAL_CY), DIAL_R, C_OUT, 0.7)
    pg.circle(fx(DIAL_CX), fy(DIAL_CY), DIAL_R + 0.3, C_GRN, 0.4, "[0.9 0.9] 0")
    cross(pg, fx(DIAL_CX), fy(DIAL_CY), 2.0, C_OUT, 0.5)
    # switches + tacts
    for nm, px, py, _k in KEYS:
        key_shape(pg, fx(px), fy(py), nm)
    for nm, px, py in TACTS:
        rect(pg, fx(px - TACT / 2), fy(py + TACT / 2), fx(px + TACT / 2),
             fy(py - TACT / 2), C_HOLE, 0.45)
        cross(pg, fx(px), fy(py), 3.4, C_OUT, 0.5)
    # left wall: USB-C + power switch openings (seen edge-on from the top)
    ux = fx(0.0)
    line(pg, ux, fy(USBC[2] + USBC[1] / 2), ux - 1.2, fy(USBC[2] + USBC[1] / 2))
    for (wdt, hgt, cy) in (USBC, PWR):
        line(pg, fx(0.0), fy(cy - hgt / 2), fx(0.0), fy(cy + hgt / 2), C_OUT, 0.5)
        line(pg, fx(0.0) - 1.4, fy(cy - hgt / 2), fx(0.0), fy(cy - hgt / 2),
             C_HOLE, 0.4, "dash")
        line(pg, fx(0.0) - 1.4, fy(cy + hgt / 2), fx(0.0), fy(cy + hgt / 2),
             C_HOLE, 0.4, "dash")

    # ---- dimensions, all outside the body ----
    pg.dim_h(fx(0), fx(W), fy(0) - 7.0, "60.0", size=4.8)
    pg.dim_v(fy(0), fy(H), fx(0) - 9.0, "40.0", size=4.8)
    pg.dim_h(fx(12.75), fx(47.25), FY - 4.0, "34.5 屏窗", size=4.6)
    pg.dim_v(fy(18.0), fy(36.5), fx(W) + 6.0, "18.5", size=4.6)
    pg.dim_h(fx(0), fx(DIAL_CX), FY - 8.6, "51.0 盘心", size=4.6)
    pg.dim_v(fy(0), fy(DIAL_CY), fx(W) + 11.0, "8.7", size=4.6)
    # dial diameter leader (left of the disc)
    pg.line(fx(DIAL_CX - DIAL_R), fy(DIAL_CY), fx(DIAL_CX - DIAL_R) - 7.0,
            fy(DIAL_CY) + 2.0, C_DIM, 0.3)
    pg.text(fx(DIAL_CX - DIAL_R) - 12.0, fy(DIAL_CY) + 2.6, "Ø14.5", size=4.8,
            col=C_DIM)

    # badges (page-up = smaller page y)
    pg.badge(1, fx(SCR_CX), FY + 1.0)                                  # above body
    pg.badge(2, fx(DIAL_CX), fy(DIAL_CY + DIAL_R) - 6.0)
    pg.badge(3, fx(24.0), fy(12.5) - 3.8)
    pg.badge(4, fx(36.0), fy(12.5) - 3.8)
    pg.badge(5, fx(14.0) - 8.6, fy(7.0))
    pg.badge(6, fx(34.0) + 8.6, fy(5.9))
    pg.badge(7, fx(0.0) - 3.4, fy(6.5))
    pg.badge(8, fx(4.7), fy(36.0) - 5.4)


def draw_mirror(pg):
    """mirror layout (dial on the left) - 1:2 inset, not for printing."""
    def mx(x):
        return MX + x * MSC

    def my(y):
        return MY + (H - y) * MSC

    pg.text(MX, MY + 23.0, "镜像方案（顶视 1:2 示意，不打印；仅当左手习惯/整机翻转需要）",
            size=5.6, col=C_TXT)
    pg.rrect(mx(W / 2), my(H / 2), W * MSC, H * MSC, R * MSC, C_OUT, 0.35)
    pg.rrect(mx(SCR_CX), my(SCR_CY), WIN_W * MSC, WIN_H * MSC, 0.5, C_OUT, 0.3)
    rect(pg, mx(2.5), my(DECK_Y1), mx(57.5), my(DECK_Y0), C_PCB, 0.25, "dash")
    pg.circle(mx(9.0), my(8.7), DIAL_R * MSC, C_OUT, 0.45)
    for nm, x, y in (("thr", 46.0, 7.0), ("brk", 26.0, 6.0)):
        rect(pg, mx(x - SW_W / 2), my(y + SW_H / 2), mx(x + SW_W / 2),
             my(y - SW_H / 2), C_HOLE, 0.3)
    for nm, x, y in (("ign", 36.0, 12.5), ("mod", 24.0, 12.5)):
        rect(pg, mx(x - TACT / 2), my(y + TACT / 2), mx(x + TACT / 2),
             my(y - TACT / 2), C_HOLE, 0.3)
    for px, py in POST_XY:
        pg.circle(mx(60 - px), my(py), 1.35 * MSC, C_HOLE, 0.3)
    pg.text(mx(30), my(0) - 2.2,
            "盘心 (9.0, 8.7)；油门 (46,7)、刹车 (26,5.9)、点火 (36,12.5)、模式 (24,12.5)",
            size=5.0, col=C_TXT)


def draw_detail(pg):
    """1:1 side detail (y-z plane): bottom rim vs dial disc -> no scallop needed."""
    dx, dy = 22.0, 140.0
    def px(y):
        return dx + y

    def py(z):
        return dy + (22.0 - z)

    pg.text(dx, 134.5, "让位细节（侧视局部 1:1，y–z 剖面，靠右)" if False else
            "让位细节（侧视局部 1:1，y–z 剖面）", size=5.4, col=C_TXT)
    pg.text(dx, 148.0, "左：底条 z18–19.5（前壳凸边）；上：拨盘 Ø14.5 z20–22（盘底 z20）。盘底与底条顶间隙 0.5mm；",
            size=4.4, col=C_GRN)
    pg.text(dx, 152.0, "盘缘 y15.95 与屏框下沿 y16.5 间隙 0.55mm → 不需要月牙让位槽。",
            size=4.4, col=C_GRN)
    pg.text(dx, 156.0, "盘缘 x43.75–58.25：距右壁内面 58.5 留 0.25mm；盘顶 z22 与前面板齐平。",
            size=4.4, col=C_GRN)
    # ground z18 / front z22
    line(pg, px(-1.0), py(18.0), px(20.0), py(18.0), C_OUT, 0.5)
    line(pg, px(-1.0), py(22.0), px(20.0), py(22.0), C_REF, 0.3, "dash")
    # bottom rim section
    pg.rect(px(0.0), py(19.5), px(2.5), py(18.0), C_HOLE, 0.5)
    # disc section
    pg.rect(px(1.45), py(22.0), px(15.95), py(20.0), C_OUT, 0.6)
    pg.dim_v(py(20.0), py(19.5), px(-2.4), "0.5", size=4.0)


def draw_text(pg):
    pg.text(FX - 2.0, 12.0,
            "c a r - e d c    V 3 . 2 - A    赛车版结构指板（半开放甲板 + 正面拨轮）"
            "    1 : 1 顶视模板", size=10.4, col=C_TXT)
    pg.text(FX - 2.0, 17.6,
            "【定稿 v3.2-A-final-H4.5】  打印：A4 横向 / 100 %（实际大小）/ 不要勾选“适合页面”；"
            "先用下方 60 mm 校核尺验证。本页可打印：剪下后放在甲板上比对拨盘 / 微动 / 轻触位置。",
            size=5.2, col=C_TXT)
    pg.text(FX - 2.0, 21.4,
            "轻触为 TS-1187A-B-I-B（5.1x5.1 P3.70，H4.5，帽顶 z22.5，比盘顶高 0.5 基本齐平）；器件外形按规格书"
            "推算（拨盘 Ø14.5、编码器体 11.1x10、微动 12.8x5.8），未拿到实物实测值。", size=4.4, col=C_DIM)

    # legend (left column)
    lx, ly = FX - 2.0, 84.0
    pg.text(lx, ly, "图例（1:1，可直接剪下比对）", size=5.4, col=C_TXT)
    items = [
        ("1", "屏窗 34.5x18.5 R1（前壳屏框）"),
        ("2", "转向拨轮 SW8：盘 Ø14.5 平贴甲板面，盘顶 z22"),
        ("3", "点火 SW6：4.5mm 高轻触 @ (24,12.5)，5.1x5.1 底面，帽顶 22.5"),
        ("4", "模式 SW7：4.5mm 高轻触 @ (36,12.5)，帽顶 22.5（比盘高 0.5，基本齐平）"),
        ("5", "油门 SW9：长柄微动 @ (14,7)，打印长柄约 10"),
        ("6", "刹车 SW10：长柄微动 @ (34,5.9)"),
        ("7", "左壁：USB-C 9.0x3.5 + 电源开关 13x6（z 见侧视）"),
        ("8", "2xM2 自攻 @ (4.7,36)/(55.3,36)，Ø2.7 孔 + Ø6 螺柱"),
    ]
    for i, (n, txt) in enumerate(items):
        yy = ly + 5.6 + i * 5.0
        pg.badge(int(n), lx + 2.0, yy - 0.9)
        pg.text(lx + 5.4, yy, txt, size=4.6, col=C_TXT)

    # key sizes (right column)
    kx, ky = 148.0, 84.0
    pg.text(kx, ky, "关键尺寸（mm，待实测复核）", size=5.4, col=C_TXT)
    lines_txt = [
        "整机 60x40x22，四角 R3，壁 1.5（甲板凸边 1.5）",
        "屏窗 34.5x18.5，中心距上边 12.75；屏模块 40x22x2.5",
        "甲板开口 55x14（y2.5-16.5）；PCB 55x35x1.6 R2 居中",
        "拨轮盘心 (51.0,8.7)；盘 Ø14.5 厚 2；盘底 z20 盘顶 z22",
        "编码器体 11.1x10x2，占 x45.45-56.55 / y3.7-13.7",
        "油门 (14,7)；刹车 (34,5.9)；点火 (24,12.5)；模式 (36,12.5)",
        "轻触 4.5 高（底面 5.1x5.1，帽顶 22.5，比盘顶 22 高 0.5，基本齐平）",
        "刹车柄扫掠 4x7 距模式 0.55；本体距拨盘 keepout 3.05",
        "电池 903040 40x30x9.5 中心 (28,20)，z6.6-16.1 不动",
        "转向 8°/格：SIQ 为 15 detent=24°/格，需固件 3:1 映射",
    ]
    for i, sline in enumerate(lines_txt):
        pg.text(kx, ky + 5.4 + i * 5.6, sline, size=4.4, col=C_TXT)

    # notes (right column, below key sizes)
    nx, ny = 148.0, 146.6
    pg.text(nx, ny, "注意（v3.2-A 定稿：评审/纸样，不打印壳体、不下单）", size=5.4, col=C_TXT)
    notes = [
        "1. 与 v3.1 差异：拨轮由侧壁改到甲板面（盘顶 z22）；取消右壁槽与",
        "    63mm 局部加宽；电池中心 28 不动；刹车 (46,7) -> (34,5.9)。",
        "2. 轻触选型 TS-1187A-B-I-B（5.1x5.1 P3.70，H4.5）：帽顶 z22.5，比",
        "    盘顶 z22 高 0.5mm，视觉/手感基本齐平；同封装不用改板/孔位。",
        "3. V1/V2 五键 DNP（SW2/SW3/SW12/SW13）与 J3 已从 V3 板删除（hw 同步），",
        "    本图甲板/前壳不含这些件；SW8 装正面、SW10 (34,5.9) 不变。",
        "4. 拨盘 0.3 keepout（图中绿虚线）内不得放元件；盘上方 z>22 不得有壳。",
        "5. 待实测：编码器总高 4.0±0.3、盘心相对焊盘 (0,+2.46)、微动柄行程。",
    ]
    for i, sline in enumerate(notes):
        pg.text(nx, ny + 5.6 + i * 5.2, sline, size=4.4, col=C_TXT)

    # 60 mm ruler
    ry = 200.0
    pg.line(FX, ry, FX + 60.0, ry, C_TXT, 0.6)
    for i in range(0, 61):
        h = 2.2 if i % 10 == 0 else (1.2 if i % 5 == 0 else 0.7)
        pg.line(FX + i, ry, FX + i, ry - h, C_TXT, 0.4)
        if i % 10 == 0:
            pg.text(FX + i - 1.0, ry - 4.6, str(i), size=4.8, col=C_TXT)
    pg.text(FX + 62.0, ry - 1.2, "mm  校核尺（这段应为 60 mm）", size=5.0, col=C_TXT)


def build_pdf(path_pdf, path_png):
    doc = fitz.open()
    pg = Page(doc)
    draw_top(pg)
    draw_mirror(pg)
    draw_detail(pg)
    draw_text(pg)
    doc.save(path_pdf)
    d = fitz.open(path_pdf)
    d[0].get_pixmap(dpi=120).save(path_png)
    d.close()
    doc.close()
    return path_pdf


class Dxf:
    def __init__(self):
        self.out = []
        self.layers = ["OUTLINE", "HOLES", "REF", "DEVICES", "DIMS", "TEXT"]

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

    def text(self, x, y, s, layer="TEXT", h=2.5):
        s = s.replace("%", "%%").encode("ascii", "replace").decode("ascii")
        self.out += ["0", "TEXT", "8", layer, "10", "%.4f" % x, "20", "%.4f" % y,
                     "40", "%.2f" % h, "1", s]

    def save(self, path):
        with open(path, "w", encoding="ascii", newline="\r\n") as f:
            f.write("\n".join(self._hdr() + self.out + ["0", "ENDSEC", "0", "EOF"]))


def build_dxf(path):
    d = Dxf()
    ox, oy = 0.0, 0.0        # DXF in case coords, mm
    # body outline as a 4-line + 4-arc approximation: use polyline of the R3 corners
    import math
    pts = []
    for (cx, cy, a0) in ((3, 3, 180), (57, 3, 270), (57, 37, 0), (3, 37, 90)):
        for k in range(9):
            a = math.radians(a0 + k * 11.25)
            pts.append((cx + 3 * math.cos(a), cy + 3 * math.sin(a)))
    for i in range(len(pts)):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % len(pts)]
        d.line(x1, y1, x2, y2, "OUTLINE")
    d.line(SCR_CX - WIN_W / 2, SCR_CY - WIN_H / 2, SCR_CX + WIN_W / 2,
           SCR_CY - WIN_H / 2, "OUTLINE")
    d.line(SCR_CX + WIN_W / 2, SCR_CY - WIN_H / 2, SCR_CX + WIN_W / 2,
           SCR_CY + WIN_H / 2, "OUTLINE")
    d.line(SCR_CX + WIN_W / 2, SCR_CY + WIN_H / 2, SCR_CX - WIN_W / 2,
           SCR_CY + WIN_H / 2, "OUTLINE")
    d.line(SCR_CX - WIN_W / 2, SCR_CY + WIN_H / 2, SCR_CX - WIN_W / 2,
           SCR_CY - WIN_H / 2, "OUTLINE")
    # deck + pcb
    for layer, (x0, y0, x1, y1) in (("REF", (WALL, DECK_Y0, W - WALL, DECK_Y1)),
                                    ("REF", (2.5, DECK_Y0, 57.5, DECK_Y1))):
        d.line(x0, y0, x1, y0, layer)
        d.line(x1, y0, x1, y1, layer)
        d.line(x1, y1, x0, y1, layer)
        d.line(x0, y1, x0, y0, layer)
    # posts
    for px, py in POST_XY:
        d.circle(px, py, 3.0, "HOLES")
        d.circle(px, py, 1.35, "HOLES")
    # encoder + dial
    d.circle(DIAL_CX, DIAL_CY, DIAL_R, "DEVICES")
    d.circle(DIAL_CX, DIAL_CY, DIAL_R + 0.3, "DEVICES")
    ex0, ey0 = DIAL_CX - ENC_W / 2, DIAL_CY - ENC_H / 2
    ex1, ey1 = DIAL_CX + ENC_W / 2, DIAL_CY + ENC_H / 2
    d.line(ex0, ey0, ex1, ey0, "DEVICES")
    d.line(ex1, ey0, ex1, ey1, "DEVICES")
    d.line(ex1, ey1, ex0, ey1, "DEVICES")
    d.line(ex0, ey1, ex0, ey0, "DEVICES")
    # switches
    for nm, px, py, _k in KEYS:
        for (x0, y0, x1, y1) in ((px - SW_W / 2, py - SW_H / 2, px + SW_W / 2, py + SW_H / 2),
                                 (px - SWEEP_W / 2, py - SWEEP_H / 2, px + SWEEP_W / 2, py + SWEEP_H / 2)):
            d.line(x0, y0, x1, y0, "DEVICES")
            d.line(x1, y0, x1, y1, "DEVICES")
            d.line(x1, y1, x0, y1, "DEVICES")
            d.line(x0, y1, x0, y0, "DEVICES")
    for nm, px, py in TACTS:
        x0, y0 = px - TACT / 2, py - TACT / 2
        x1, y1 = px + TACT / 2, py + TACT / 2
        d.line(x0, y0, x1, y0, "DEVICES")
        d.line(x1, y0, x1, y1, "DEVICES")
        d.line(x1, y1, x0, y1, "DEVICES")
        d.line(x0, y1, x0, y0, "DEVICES")
    # side ports (left wall), projected on the top view as 2 short ticks
    for (wdt, hgt, cy) in (USBC, PWR):
        d.line(0.0, cy - hgt / 2, 0.0, cy + hgt / 2, "HOLES")
    for txt, x, y in (("CASE 60x40x22 R3, origin front-lower-left, +y up, +z front", 2, 39.0),
                      ("DIAL CENTRE case (51.0, 8.7) - disc D14.5 x43.75-58.25, top z22", 2, 37.4),
                      ("SW9 throttle (14,7) / SW10 brake (34,6) - lever sweep 4x7", 2, 35.8),
                      ("SW6 ignition (24,12.5) / SW7 mode (36,12.5) - TS-1187A H4.5, cap top z22.5 (0.5 proud)", 2, 34.2),
                      ("SW8 dial must move from B side to F side (hw)", 2, 32.6)):
        d.text(x, y, txt, "TEXT", 0.9)
    d.save(path)


def main():
    pdf = os.path.join(EXP, "top_template_1to1_v3_2.pdf")
    png = os.path.join(PROBE, "top_template_1to1_v3_2.png")
    build_pdf(pdf, png)
    dxf = os.path.join(EXP, "top_template_1to1_v3_2.dxf")
    build_dxf(dxf)
    with open(dxf, "rb") as f:
        data = f.read()
    with open(os.path.join(EXP, "case_v3_2_openings.dxf"), "wb") as f:
        f.write(data)
    print("PDF :", pdf, os.path.getsize(pdf))
    print("PNG :", png)
    print("DXF :", dxf, os.path.getsize(dxf))


if __name__ == "__main__":
    main()
