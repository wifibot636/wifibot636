# -*- coding: utf-8 -*-
"""make_template_v4_3.py - v4.3 screen-bay 1:1 A4 template (draft, review only).

Bare FPC panel (LCM 19.75x36.86x1.56, landscape 36.86x19.75), AA 32.83x17.65,
window 34.6x18.6 R1, FPC tail 21.0 exits the RIGHT short edge and folds down into
the board connector (case x50..56 / y24..32, mouth facing -x).

Outputs (draft folder):
  exports/_draft_v4_1/draft_v4_1_screen_bay_1to1.pdf
  exports/_draft_v4_1/draft_v4_1_screen_bay_1to1.dxf
  probe/_draft/draft_v4_1_screen_bay_1to1.png
"""
import os
import fitz

from make_template_v3 import (Page, MM, C_OUT, C_HOLE, C_REF, C_PCB,
                              C_DIM, C_TXT, C_BADGE, C_GRN)

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "exports", "_draft_v4_3")
PROBE = os.path.join(HERE, "probe", "_draft")
os.makedirs(OUT, exist_ok=True)
os.makedirs(PROBE, exist_ok=True)

W, H, D = 60.0, 40.0, 22.0
SCR_CX, SCR_CY = 30.0, 27.25
# bare FPC panel (LCM), landscape
PAN_W, PAN_H, PAN_T = 36.86, 19.75, 1.56
AA_W, AA_H = 32.83, 17.65
WIN_W, WIN_H, WIN_R = 34.6, 18.6, 1.0
BAY_W, BAY_H = 37.06, 19.95          # 0.1 clearance per side
PAN_Z0, PAN_Z1 = 19.40, 20.96         # raised panel (glass 1.56), 1.40 clear to PCB
PLATE_Z0, PLATE_Z1 = 20.96, 22.0   # frame 1.04
FPC_TAIL = 21.0
FPC_EXIT = (48.43, 27.25)             # right short edge of the panel
CONN = (53.15, 27.15)                   # case centre of the FPC connector
CONN_X0, CONN_X1 = 49.9, 56.4         # board x +20..+26
CONN_Y0, CONN_Y1 = 22.4, 31.9         # board y +4..+12
CONN_H = 2.0
RELIEF = (49.9, 22.4, 56.4, 31.9)     # front-shell connector relief pocket (x0,y0,x1,y1)
RELIEF_Z0, RELIEF_Z1 = 18.0, 20.2
CH_X0, CH_X1 = 48.43, 49.9            # FPC vertical channel next to the panel edge
CH_Y0, CH_Y1 = 25.6, 28.9
SLOT_Z0, SLOT_Z1 = 18.0, 20.5         # open vertical slot height for the bend

# paper layout
FX, FY = 20.0, 30.0                   # 1:1 top view origin (device 0,0)
SX, SY = 150.0, 46.0                  # y-z section origin (z0, y0)
MM2 = 72.0 / 25.4


def fx(x):
    return FX + x


def fy(y):
    return FY + (H - y)


def X(z):
    return SX + z


def Y(y):
    return SY + (H - y)


def line(pg, x1, y1, x2, y2, col=C_REF, w=0.35, dash=None):
    sh = pg.page.new_shape()
    sh.draw_line(fitz.Point(x1 * MM2, y1 * MM2), fitz.Point(x2 * MM2, y2 * MM2))
    sh.finish(color=col, width=w, dashes=dash)
    sh.commit()


def rect(pg, x0, y0, x1, y1, col=C_REF, w=0.35, dashed=False):
    if not dashed:
        pg.rect(x0, y0, x1, y1, col, w)
        return
    pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)]
    for a, b in zip(pts, pts[1:]):
        line(pg, a[0], a[1], b[0], b[1], col, w, "[0.9 0.9] 0")


def rrect(pg, cx, cy, w, h, r, col, width=0.35, dashed=False):
    if not dashed:
        pg.rrect(cx, cy, w, h, r, col, width)
        return
    rect(pg, cx - w / 2, cy - h / 2, cx + w / 2, cy - h / 2, col, width, True)
    rect(pg, cx - w / 2, cy + h / 2, cx + w / 2, cy + h / 2, col, width, True)
    rect(pg, cx - w / 2, cy - h / 2, cx - w / 2, cy + h / 2, col, width, True)
    rect(pg, cx + w / 2, cy - h / 2, cx + w / 2, cy + h / 2, col, width, True)


def badge(pg, n, x, y, r=1.7):
    pg.badge(n, x, y, r)


# ---------------------------------------------------------------- top view
def draw_top(pg):
    # shell outline + deck opening
    rrect(pg, fx(W / 2), fy(H / 2), W, H, 3.0, C_OUT, 0.6)
    rect(pg, fx(2.5), fy(16.5), fx(57.5), fy(2.5), C_REF, 0.3, dashed=True)

    # front bezel plate region (2.5..16.5 is the open deck, above it the plate)
    rect(pg, fx(1.5), fy(40.0), fx(58.5), fy(16.5), C_REF, 0.25, dashed=True)
    # window 34.6 x 18.6 R1
    rrect(pg, fx(SCR_CX), fy(SCR_CY), WIN_W, WIN_H, WIN_R, C_HOLE, 0.7)
    # panel 36.86 x 19.75 (behind the plate)
    rrect(pg, fx(SCR_CX), fy(SCR_CY), PAN_W, PAN_H, 1.0, C_REF, 0.35, dashed=True)
    # AA 32.83 x 17.65
    rrect(pg, fx(SCR_CX), fy(SCR_CY), AA_W, AA_H, 0.6, C_HOLE, 0.28, dashed=True)
    # panel bay clearance 37.06 x 19.95
    rrect(pg, fx(SCR_CX), fy(SCR_CY), BAY_W, BAY_H, 1.1, C_GRN, 0.28, dashed=True)

    # foam groove ring (window +0.2 .. +3.0), 0.5 deep in the frame back
    rrect(pg, fx(SCR_CX), fy(SCR_CY), WIN_W + 3.0, WIN_H + 3.0, WIN_R + 1.5,
          C_DIM, 0.3, dashed=True)
    rrect(pg, fx(SCR_CX), fy(SCR_CY), WIN_W + 0.2, WIN_H + 0.2, WIN_R,
          C_DIM, 0.3, dashed=True)

    # PCB (55x35) + FPC connector keepout
    rect(pg, fx(2.5), fy(37.5), fx(57.5), fy(2.5), C_PCB, 0.3, dashed=True)
    rect(pg, fx(CONN_X0), fy(CONN_Y1), fx(CONN_X1), fy(CONN_Y0), C_PCB, 0.55)
    line(pg, fx(CONN_X0), fy(CONN_Y0), fx(CONN_X0), fy(CONN_Y1), C_PCB, 1.0)  # mouth (-x)


    # FPC path: panel right edge -> down the channel -> connector mouth
    pts = [(fx(FPC_EXIT[0]), fy(FPC_EXIT[1])),
           (fx(CH_X0) - 0.1, fy(FPC_EXIT[1])),
           (fx(CH_X0) + 0.5, fy(CONN[1]))]
    for a, b in zip(pts, pts[1:]):
        line(pg, a[0], a[1], b[0], b[1], C_GRN, 1.4)
    line(pg, fx(CH_X0) + 0.5, fy(CONN[1]), fx(CONN_X0), fy(CONN[1]), C_GRN, 1.4)


    # front-shell changes (red): connector relief pocket + window enlargement
    rect(pg, fx(RELIEF[0]), fy(RELIEF[3]), fx(RELIEF[2]), fy(RELIEF[1]), C_HOLE, 0.45, True)
    pg.text(fx(RELIEF[0]) - 0.4, fy(RELIEF[3]) - 1.4, "前壳新增让位槽",
            size=2.9, col=C_HOLE)

    # screw posts / holes
    for cx, cy in ((4.7, 36.0), (55.3, 36.0)):
        pg.circle(fx(cx), fy(cy), 1.35, C_HOLE, 0.4)
        pg.circle(fx(cx), fy(cy), 3.0, C_REF, 0.28, dash="[0.9 0.9] 0")

    # dims
    pg.dim_h(fx(SCR_CX - WIN_W / 2), fx(SCR_CX + WIN_W / 2), fy(H) - 2.2, "34.6", 4.2)
    pg.dim_v(fy(SCR_CY + WIN_H / 2), fy(SCR_CY - WIN_H / 2), fx(W) + 5.0, "18.6", 4.2)
    pg.dim_h(fx(0.0), fx(W), fy(0.0) + 6.6, "60.0", 4.2)
    pg.dim_v(fy(H), fy(0.0), fx(0.0) - 6.6, "40.0", 4.2)
    pg.dim_h(fx(CONN_X0), fx(CONN_X1), fy(0.0) + 10.0, "6.5 座宽", 4.0)

    # badges
    badge(pg, 1, fx(SCR_CX), fy(SCR_CY))
    badge(pg, 2, fx(FPC_EXIT[0]), fy(FPC_EXIT[1]) + 2.4, 1.5)
    badge(pg, 3, fx(54.2), fy(33.8), 1.5)
    badge(pg, 4, fx(50.4), fy(20.4), 1.5)


def draw_section(pg):
    # y-z section, z along +x of the section, y up
    rect(pg, X(0), Y(H), X(1.5), Y(0), C_REF, 0.4)               # back plate
    rect(pg, X(1.5), Y(H), X(18.0), Y(0), (0.94, 0.94, 0.94), 0.0)        # cavity fill
    rect(pg, X(6.6), Y(35.0), X(16.1), Y(5.0), C_REF, 0.35, True)  # battery
    rect(pg, X(16.4), Y(37.5), X(18.0), Y(2.5), C_PCB, 0.5)      # PCB
    rect(pg, X(PAN_Z0), Y(SCR_CY + PAN_H / 2), X(PAN_Z1), Y(SCR_CY - PAN_H / 2),
         (0.07, 0.21, 0.31), 0.5)                                          # panel
    rect(pg, X(PLATE_Z0), Y(H), X(PLATE_Z1), Y(16.5), C_OUT, 0.45)  # bezel plate
    # window opening (drawn on the inner face of the plate)
    line(pg, X(PLATE_Z0), Y(SCR_CY + WIN_H / 2), X(PLATE_Z0), Y(SCR_CY - WIN_H / 2), C_HOLE, 0.8)
    # FPC connector (case x50..56 / y24..32) seen edge-on -> a small box at z18..19.4
    rect(pg, X(18.0), Y(32.0), X(19.4), Y(24.0), C_PCB, 0.5)
    # z legend beside the section (avoids overlapping dimension text)
    tx = SX - 40.0
    ty = Y(H) - 2.0
    legend = [
        ("面板 1.56  z19.40-20.96", C_TXT),
        ("窗框 1.04  z20.96-22.0", C_TXT),
        ("FPC 座 H2.0  z18.0-20.0", C_PCB),
        ("PCB 1.6  z16.4-18.0", C_PCB),
        ("电池 9.5  z6.6-16.1", C_TXT),
        ("泡棉槽 0.5  z20.96-21.46", C_DIM),
        ("后壳 1.5  z0-1.5", C_TXT),
    ]
    for i, (t, c) in enumerate(legend):
        pg.text(tx, ty + i * 4.6, t, size=3.5, col=c)
    # connector relief
    rect(pg, X(RELIEF_Z0), Y(32.6), X(RELIEF_Z1), Y(23.4), C_HOLE, 0.4, True)
    # dims
    # (z values are listed beside the section)

    pg.dim_h(X(0.0), X(22.0), Y(0.0) + 6.0, "22.0", 3.8)
    pg.text(SX, Y(H) - 1.8, "y-z 剖面 1:1（沿 +x 看；z 向右）", size=3.4, col=C_TXT)


def draw_text(pg):
    pg.text(FX - 2.0, 12.0,
            "c a r - e d c    V 4 . 3  屏仓草案（裸 FPC 屏 · 面板抬高 · 仅评审）",
            size=9.2, col=C_TXT)
    pg.text(250.0, 12.0, "1 : 1 顶视模板", size=9.0, col=C_TXT)
    pg.text(FX - 2.0, 17.2,
            "打印：A4 横向 / 100 %（实际大小）/ 不勾选“适合页面”；先用下方 60 mm 校核尺验证。",
            size=3.9, col=C_TXT)
    pg.text(FX - 2.0, 21.0,
            "LCM 36.86x19.75（玻璃 1.56，z19.40-20.96）；AA 32.83x17.65；窗口 34.6x18.6 R1；窗框 20.96-22.0（1.04）+ 0.5 泡棉槽。",
            size=3.9, col=C_DIM)
    pg.text(FX - 2.0, 24.6,
            "FPC 21.0 / 8P-0.5 右短边出（z20.2）→ 竖槽 x48.4-50.4（净 2.0）→ 座 x49.9-56.4 / y22.4-31.9（H2.0，口朝 -x）。",
            size=3.9, col=C_DIM)

    rows = [
        "后壳 1.5  z0-1.5；喇叭腔 z1.5-6.6（6.6cm³ 不动）",
        "电池 903040  z6.6-16.1（不动）",
        "PCB 1.6  z16.4-18.0（不动）",
        "屏下净高 1.40  z18.0-19.40（容 MCU/晶振/SOT-23）",
        "裸屏面板 1.56  z19.40-20.96（前面 20.96 贴 0.1 胶）",
        "前壳窗框 1.04  z20.96-22.0，背面泡棉槽 0.5 深",
        "泡棉槽 0.5  z20.96-21.46（窗+0.2..+3.0 环）",
        "总厚 22.0 保持；不做 21mm（需腔 5.1→4.6）",
        "FPC 21.0：竖槽内容量仅约 9-10mm（2 层，r>=0.8，见放大图）→ 需尾长缩到 <=8-10mm 或供应商预折；不占屏下元件区",
        "面板 36.86x19.75 装进旧 40x22 模块空腔（无需新增避让）",
    ]
    kx, ky = 150.0, 96.0
    pg.text(kx, ky, "屏仓 z 层叠（后→前，mm）", size=5.2, col=C_TXT)
    for i, s in enumerate(rows):
        pg.text(kx, ky + 5.2 + i * 3.9, s, size=3.6, col=C_TXT)

    notes = [
        "1. 本页为 v4.3 屏仓草案（面板抬高 19.40-20.96；FH20 A 深槽 z18-21 + 0.8x1.0 加强带；只评审、不打印壳体、不下单）。",
        "2. 前壳改动三处：① 窗口→34.6x18.6 R1 ② 连接器让位槽 x49.9-56.4 / y22.4-31.9 / z18.0-20.2（",
        "   H2.0 座）③ 窗框背面 0.5 深泡棉槽（窗+0.2..+3.0 环）。",
        "3. 面板 0.1 双面胶 + 泡棉槽内 0.5 泡棉压到窗框背面 z20.96；窗框 20.96-22.0（1.04）；屏下净高 1.40。",
        "4. FPC 21mm S 折结论：槽 2.0x9.6x3.0（r>=0.8）最多约 9-10mm，21mm 放不下 → 需尾长缩到 <=8-10mm 或供应商预折（详见 README + FPC 折法图）。",
        "5. 出线边固定右短边；若实物反了只转 180° 装配 + 固件转图，不改布局。",
        "6. 窗口与 AA 遮光边：左右 0.89，上下 0.48；屏框内边距边框：左右 1.13，上下 0.95。",
        "7. 让位槽三条边加 0.8x1.0 加强带（z20.0-21.0，高度受座顶 z20.0 限制）；座按 FH20 9.15x6.14xH2.0。",
    ]
    nx, ny = 150.0, 152.0
    pg.text(nx, ny, "注意（草案，仅评审；v3.3e 为当前有效交付）", size=5.0, col=C_TXT)
    for i, s in enumerate(notes):
        pg.text(nx, ny + 5.2 + i * 4.4, s, size=3.5, col=C_TXT)

    # 60 mm ruler
    ry = 196.0
    line(pg, 20.0, ry, 80.0, ry, C_DIM, 0.5)
    for i in range(7):
        x = 20.0 + i * 10.0
        line(pg, x, ry - 1.2, x, ry + 1.2, C_DIM, 0.45)
        pg.text(x, ry + 3.2, "%d" % (i * 10), size=3.6, col=C_DIM, ha="center")
    pg.text(83.0, ry + 3.2, "mm  校核尺（这段应为 60 mm）", size=3.8, col=C_DIM)

    # legend column
    lx, ly = 20.0, 92.0
    pg.text(lx, ly, "图例（1:1，可直接剪下比对）", size=5.2, col=C_TXT)
    items = [
        "窗口 34.6x18.6 R1（前壳，中心 30/27.25）",
        "裸屏面板 36.86x19.75（虚线）＋ AA 32.83x17.65",
        "屏仓让位 37.06x19.95（旧 40x22 模块空腔内，绿虚线）",
        "FPC 21.0 出右短边 → 竖槽 r>=0.8 S 折 → 连接器（容量见放大图）",
        "FPC 座 keepout case x50-56 / y24-32（口朝 -x）",
        "PCB 55x35（蓝虚线）＋ 2xM2 (4.7,36)/(55.3,36)",
        "前壳新增连接器让位槽 x49.6-56.2 / y23.4-32.6（红虚线）",
    ]
    for i, s in enumerate(items):
        pg.text(lx + 6.0, ly + 5.6 + i * 5.2, "%d. %s" % (i + 1, s), size=3.7, col=C_TXT)
        pg.badge(i + 1, lx + 1.6, ly + 5.0 + i * 5.2, 1.7)


# ---------------------------------------------------------------- DXF
def build_dxf(path):
    out = []
    out += ["0", "SECTION", "2", "HEADER", "9", "$ACADVER", "1", "AC1009",
            "9", "$INSUNITS", "70", "4", "0", "ENDSEC"]
    out += ["0", "SECTION", "2", "TABLES", "0", "TABLE", "2", "LAYER", "70", "5"]
    for name, color in (("OUTLINE", 7), ("WINDOW", 1), ("PANEL", 4),
                        ("PANEL_BAY", 3), ("FPC", 3), ("CONN", 5), ("TEXT", 7)):
        out += ["0", "LAYER", "2", name, "70", "0", "62", str(color), "6", "CONTINUOUS"]
    out += ["0", "ENDTAB", "0", "ENDSEC"]
    out += ["0", "SECTION", "2", "ENTITIES"]

    def line(x1, y1, x2, y2, layer):
        out.extend(["0", "LINE", "8", layer, "10", "%.4f" % x1, "20", "%.4f" % y1,
                    "30", "0", "11", "%.4f" % x2, "21", "%.4f" % y2, "31", "0"])

    def circle(cx, cy, r, layer):
        out.extend(["0", "CIRCLE", "8", layer, "10", "%.4f" % cx, "20", "%.4f" % cy,
                    "30", "0", "40", "%.4f" % r])

    def rect(x0, y0, x1, y1, layer):
        line(x0, y0, x1, y0, layer)
        line(x1, y0, x1, y1, layer)
        line(x1, y1, x0, y1, layer)
        line(x0, y1, x0, y0, layer)

    # device frame (DXF y up, device y up as well: y 0 at bottom)
    rect(0, 0, W, H, "OUTLINE")
    rect(SCR_CX - WIN_W / 2, SCR_CY - WIN_H / 2,
         SCR_CX + WIN_W / 2, SCR_CY + WIN_H / 2, "WINDOW")
    rect(SCR_CX - PAN_W / 2, SCR_CY - PAN_H / 2,
         SCR_CX + PAN_W / 2, SCR_CY + PAN_H / 2, "PANEL")
    rect(SCR_CX - BAY_W / 2, SCR_CY - BAY_H / 2,
         SCR_CX + BAY_W / 2, SCR_CY + BAY_H / 2, "PANEL_BAY")
    rect(CONN_X0, CONN_Y0, CONN_X1, CONN_Y1, "CONN")
    rect(RELIEF[0], RELIEF[1], RELIEF[2], RELIEF[3], "CONN")
    # FPC path
    line(FPC_EXIT[0], FPC_EXIT[1], CH_X0, FPC_EXIT[1], "FPC")
    line(CH_X0, FPC_EXIT[1], CH_X0, CONN[1], "FPC")
    line(CH_X0, CONN[1], CONN_X0, CONN[1], "FPC")
    # screw holes / posts
    for cx, cy in ((4.7, 36.0), (55.3, 36.0)):
        circle(cx, cy, 1.35, "OUTLINE")
        circle(cx, cy, 3.0, "PANEL")

    out += ["0", "ENDSEC", "0", "EOF"]
    with open(path, "w", encoding="ascii", newline="\r\n") as f:
        f.write("\n".join(out) + "\n")


def main():
    doc = fitz.open()
    pg = Page(doc)
    draw_top(pg)
    draw_section(pg)
    draw_text(pg)
    pdf = os.path.join(OUT, "draft_v4_3_screen_bay_1to1.pdf")
    png = os.path.join(PROBE, "draft_v4_3_screen_bay_1to1.png")
    pg.page.get_pixmap(dpi=120).save(png)
    doc.save(pdf)
    print("PDF :", pdf, os.path.getsize(pdf))
    print("PNG :", png)
    dxf = os.path.join(OUT, "draft_v4_3_screen_bay_1to1.dxf")
    build_dxf(dxf)
    print("DXF :", dxf, os.path.getsize(dxf))


if __name__ == "__main__":
    main()
