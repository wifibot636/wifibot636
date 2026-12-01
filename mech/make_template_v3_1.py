"""make_template_v3_1.py - car-edc V3.1 A4 1:1 template (review only, NOT printing).

V3.1 = SIQ-02FVS3-360 dial lies FLAT under the PCB: dia 14.5 disc, 4 mm high,
z 12.4..16.4; its rim protrudes 3 mm through a slot in the right wall
(slot z 12.4..16.4, y 2.45..17.55).  Adds the RGB light window (3 x dia 1.8 in
the bezel) and the SWD pogo window (5 x dia 1.8 in the back plate).  The PCB is
back to a plain 55 x 35 R2 frame (v3.0 edge notch is dropped).
"""
import os
import fitz

import make_template_v3 as t3
from make_template_v3 import (Page, P, STACK, MM, C_OUT, C_HOLE, C_REF, C_PCB,
                              C_DIM, C_TXT, C_BADGE, C_GRN)

HERE = os.path.dirname(os.path.abspath(__file__))
EXP = os.path.join(HERE, "exports")
PROBE = os.path.join(HERE, "probe")
PAGE_W, PAGE_H = 297.0, 210.0
W, H, D = P["W"], P["H"], P["D"]
DASH = "[1.2 0.9] 0"

P31 = dict(DIAL_CX=55.75, DIAL_CY=10.0, DIAL_R=7.25, DIAL_Z0=12.4,
           DIAL_Z1=16.4, SLOT_Y0=2.45, SLOT_Y1=17.55,
           RGB_X=4.0, RGB_YS=(19.0, 21.0, 23.0),
           POGO_X=5.2, POGO_YS=(14.92, 17.46, 20.0, 22.54, 25.08))

FX, FY = 20.0, 36.0          # front view origin (page mm)
SX, SY = 104.0, 36.0         # side view origin (page mm)
TX = 152.0                   # z-stack table left edge


def dashline(pg, x1, y1, x2, y2, col=C_REF, w=0.3, on=1.2, off=0.9):
    length = ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** 0.5
    if length == 0.0:
        return
    t = 0.0
    while t < length:
        t1 = min(t + on, length)
        pg.line(x1 + (x2 - x1) * t / length, y1 + (y2 - y1) * t / length,
                x1 + (x2 - x1) * t1 / length, y1 + (y2 - y1) * t1 / length,
                col, w)
        t += on + off


def fx(x):
    return FX + x


def fy(y):
    return FY + (H - y)


def sx(y):
    return SX + y


def sy(z):
    return SY + (D - z)


def draw_front(pg):
    pg.rrect(fx(W / 2), fy(H / 2), W, H, P["R"], C_OUT, 0.5)
    pg.rrect(fx(P["SCR_CX"]), fy(P["SCR_CY"]), P["WIN_W"], P["WIN_H"], 1.0,
             C_OUT, 0.5)
    # deck aperture (front shell rim) + PCB reference
    pg.rect(fx(P["WALL"]), fy(P["DECK_Y1"]), fx(W - P["WALL"]),
            fy(P["DECK_Y0"]), C_REF, 0.3, DASH)
    pg.rect(fx(2.5), fy(P["DECK_Y1"]), fx(57.5), fy(P["DECK_Y0"]),
            C_PCB, 0.3, DASH)
    # dial slot in the right wall
    pg.rect(fx(W - P["WALL"]), fy(P31["SLOT_Y1"]), fx(W), fy(P31["SLOT_Y0"]),
            C_DIM, 0.38, DASH)
    # SWD pogo window in the back plate (hidden)
    pg.rect(fx(3.6), fy(P31["POGO_YS"][-1] + 1.0), fx(6.8),
            fy(P31["POGO_YS"][0] - 1.0), C_GRN, 0.32, DASH)
    # RGB light window + recess
    for y in P31["RGB_YS"]:
        pg.circle(fx(P31["RGB_X"]), fy(y), 0.9, C_HOLE, 0.4)
    pg.rect(fx(P31["RGB_X"] - 1.5), fy(P31["RGB_YS"][-1] + 1.1),
            fx(P31["RGB_X"] + 1.5), fy(P31["RGB_YS"][0] - 1.1), C_REF, 0.3,
            DASH)
    # 2 x M2 self-tapping (top) - hole + boss
    for (mx, my) in P["POST_XY"]:
        pg.circle(fx(mx), fy(my), P["SCR_HOLE_D"] / 2.0, C_HOLE, 0.45)
        pg.circle(fx(mx), fy(my), 3.0, C_REF, 0.3, DASH)
    # long-lever microswitches (body + lever footprint)
    for (mx, my) in P["MSW_XY"]:
        pg.rect(fx(mx - 6.4), fy(my + 2.9), fx(mx + 6.4), fy(my - 2.9),
                C_OUT, 0.35)
        pg.rect(fx(mx - 1.5), fy(my + 1.5), fx(mx + 1.5), fy(my - 1.5),
                C_OUT, 0.3, DASH)
    # start / mode tact switches
    for (tx_, ty_) in P["TACT_XY"]:
        pg.rect(fx(tx_ - 2.55), fy(ty_ + 2.55), fx(tx_ + 2.55),
                fy(ty_ - 2.55), C_OUT, 0.35)
    # dimensions
    pg.dim_h(fx(0), fx(W), fy(0) + 6.5, "60.0")
    pg.dim_v(fy(H), fy(0), fx(0) - 7.0, "40.0")
    pg.dim_h(fx(P["SCR_CX"] - P["WIN_W"] / 2), fx(P["SCR_CX"] + P["WIN_W"] / 2),
             fy(H) - 3.0, "34.5 屏窗", 5.2)
    pg.dim_v(fy(P["SCR_CY"] + P["WIN_H"] / 2), fy(P["SCR_CY"] - P["WIN_H"] / 2),
             fx(W - P["WALL"]) + 4.5, "18.5")
    # badges
    pg.badge(1, fx(P["SCR_CX"]), fy(P["SCR_CY"]), 1.9)
    pg.badge(2, fx(46.0), fy(11.6), 1.9)
    pg.badge(3, fx(36.0), fy(15.9), 1.9)
    pg.badge(4, fx(W) + 8.5, fy(P31["DIAL_CY"]), 1.9)
    pg.badge(5, fx(P31["RGB_X"]), fy(P31["RGB_YS"][-1]) + 4.2, 1.9)
    pg.badge(6, fx(9.6), fy(20.0), 1.9)
    pg.text(fx(W / 2), fy(0) + 13.0,
            "前视 1:1（正面：屏窗 / 半开放甲板 / 右壁拨盘槽 / RGB / SWD 窗口）",
            5.6, C_TXT, "center")


def draw_side(pg):
    pg.rect(sx(0), sy(D), sx(H), sy(0), C_OUT, 0.5)
    dashline(pg, sx(0), sy(18.0), sx(H), sy(18.0), C_REF, 0.3)   # front plate
    for z in (1.5, 5.6, 6.6, 16.4):
        dashline(pg, sx(P["WALL"]), sy(z), sx(H - P["WALL"]), sy(z), C_REF,
                 0.25)
    # flat dial under the PCB (4 mm high) + disc centre mark
    pg.rect(sx(P31["SLOT_Y0"]), sy(P31["DIAL_Z1"]), sx(P31["SLOT_Y1"]),
            sy(P31["DIAL_Z0"]), C_DIM, 0.42, DASH)
    pg.cross_dummy = None
    pg.circle(sx(P31["DIAL_CY"]), sy((P31["DIAL_Z0"] + P31["DIAL_Z1"]) / 2.0),
              0.7, C_DIM, 0.3)
    # side-wall ports (on the far / left wall - dashed here)
    pg.rect(sx(2.0), sy(19.5), sx(11.0), sy(16.0), C_GRN, 0.4, DASH)
    pg.rect(sx(12.0), sy(19.5), sx(16.0), sy(15.5), C_REF, 0.4, DASH)
    pg.text(sx(0.0), sy(0.0) + 8.0, "USB-C 9.0x3.5 / 开关 13x6（左壁，虚线）",
            4.8, C_TXT)
    # total depth
    pg.dim_v(sy(D), sy(0), sx(H) + 3.0, "")
    pg.text(sx(H) + 4.6, sy(D / 2.0) + 1.0, "22.0", 5.6, C_DIM)
    # z stack table, 2.2:1
    sc = 2.2
    pg.text(TX, SY - 2.0, "z 层叠 2.2:1（后→前，mm）", 5.4, C_TXT)
    for name, z0, z1 in STACK:
        ya = SY + (D - z1) * sc
        yb = SY + (D - z0) * sc
        pg.rect(TX, ya, TX + 7.0, yb, C_REF, 0.3)
        if (z1 - z0) >= 1.0:
            pg.text(TX + 8.5, (ya + yb) / 2.0 + 0.8,
                    "%s  %.1f-%.1f" % (name, z0, z1), 4.9, C_TXT)
    pg.text(sx(H / 2.0), sy(0) + 13.0,
            "右视 1:1（厚 22，拨盘平贴 z12.4-16.4）", 5.6, C_TXT, "center")


def draw_text(pg):
    pg.text(20.0, 13.0, "c a r - e d c    V3.1 赛车版结构（60 x 40 x 22）"
            " 第一版评审 · 不打印", 8.0, C_TXT)
    pg.text(20.0, 19.0, "打印：A4 横向 / 100 %（实际大小）/ 不要勾选“适合页面”；"
            "先用下方 60 mm 校核尺验证", 5.6, C_TXT)
    pg.text(20.0, 24.0, "用途：剪下拿在手里比握感、比拇指到拨盘/微动的位置；"
            "1:1 校核屏窗、甲板与右壁拨盘槽", 5.6, C_TXT)
    pg.text(20.0, 29.0, "注：拨盘按“轴垂直板面、平贴装 PCB 背面”假设出图，"
            "待 hw footprint 3D 确认", 5.6, C_DIM)

    pg.text(20.0, 96.0, "图例（1:1，可剪下试摆）", 6.4, C_TXT)
    legend = [
        "1  屏窗 34.5x18.5 R1（屏下压 1.2 边框）",
        "2  长柄微动 x2（油门左/刹车右）本体 12.8x5.8x7.3 + 柄 ~10",
        "3  启动/模式 2x5.1 轻触（露头无帽）",
        "4  拨盘 Ø14.5 平贴 z12.4-16.4，右壁槽 y2.45-17.55",
        "5  RGB 导光窗 3xØ1.8 @x4（y19/21/23，内凹 0.6）",
        "6  SWD pogo 窗 5xØ1.8 @x5.2（内凹 0.5）",
    ]
    for i, s in enumerate(legend):
        pg.text(20.0, 102.0 + i * 4.2, s, 5.2, C_TXT)

    pg.text(112.0, 96.0, "关键尺寸（mm，待实测复核）", 6.4, C_TXT)
    key = [
        "外形 60 x 40 x 22，四角 R3，壁厚 1.5",
        "屏窗 34.5 x 18.5，中心距上边 12.75",
        "甲板开口 56 x 14（y2.5-16.5），PCB 55x35x1.6 居中",
        "拨盘 Ø14.5 平贴：盘心 (55.75,10)，z12.4-16.4（4 mm）",
        "右壁槽 4 mm 高 x y2.45-17.55，盘缘露出 3 mm",
        "微动中心 (14,7)/(46,7)，柄朝上约 10 mm",
        "轻触 5.1x5.1 @ (24,12.5)/(36,12.5)",
        "2 x M2 自攻 @ (4.7,36)/(55.3,36) + 后侧卡扣",
    ]
    for i, s in enumerate(key):
        pg.text(112.0, 102.0 + i * 4.2, s, 5.2, C_TXT)

    pg.text(232.0, 96.0, "注意", 6.4, C_TXT)
    note = [
        "结构评审稿，器件外形（拨盘/微动/屏模块）",
        "均按规格书推算，未拿到实物实测值。",
        "XH2.54 直插（J6/JP1/JP2）按 DNP，",
        "量产前改卧贴/1.25 小座。",
        "J2 电池改裸焊线盘（线侧出）。",
        "3D 评审图：exports\\render_v3_1_*.png",
    ]
    for i, s in enumerate(note):
        pg.text(232.0, 102.0 + i * 4.2, s, 5.0, C_TXT)

    rx, ry = 20.0, 190.0
    pg.line(rx, ry, rx + 60.0, ry, C_OUT, 0.4)
    for i in range(61):
        h = 3.0 if i % 10 == 0 else (2.0 if i % 5 == 0 else 1.2)
        pg.line(rx + i, ry, rx + i, ry - h, C_OUT, 0.3)
    pg.text(rx + 60.0 + 3.0, ry + 1.0, "mm  校核尺（应为 60 mm）", 5.4)


def build_pdf(path_pdf, path_png):
    doc = fitz.open()
    pg = Page(doc)
    draw_text(pg)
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
    out = ["0", "SECTION", "2", "HEADER", "9", "$ACADVER", "1", "AC1009",
           "9", "$INSUNITS", "70", "4", "9", "$MEASUREMENT", "70", "1",
           "0", "ENDSEC", "0", "SECTION", "2", "TABLES", "0", "TABLE",
           "2", "LAYER", "70", "4",
           "0", "LAYER", "2", "OUTLINE", "70", "0", "62", "7", "6", "CONTINUOUS",
           "0", "LAYER", "2", "HOLES", "70", "0", "62", "1", "6", "CONTINUOUS",
           "0", "LAYER", "2", "REF", "70", "0", "62", "8", "6", "DASHED",
           "0", "ENDTAB", "0", "ENDSEC", "0", "SECTION", "2", "ENTITIES"]

    def line(x1, y1, x2, y2, layer="OUTLINE"):
        out.extend(["0", "LINE", "8", layer, "10", "%.4f" % x1, "20",
                    "%.4f" % y1, "30", "0", "11", "%.4f" % x2, "21",
                    "%.4f" % y2, "31", "0"])

    def circle(cx, cy, r, layer="HOLES"):
        out.extend(["0", "CIRCLE", "8", layer, "10", "%.4f" % cx, "20",
                    "%.4f" % cy, "30", "0", "40", "%.4f" % r])

    def rect(x0, y0, x1, y1, layer="OUTLINE"):
        line(x0, y0, x1, y0, layer)
        line(x1, y0, x1, y1, layer)
        line(x1, y1, x0, y1, layer)
        line(x0, y1, x0, y0, layer)

    ox, oy = 20.0, 20.0
    rect(ox, oy, ox + W, oy + H)
    rect(ox + P["SCR_CX"] - P["WIN_W"] / 2, oy + P["SCR_CY"] - P["WIN_H"] / 2,
         ox + P["SCR_CX"] + P["WIN_W"] / 2, oy + P["SCR_CY"] + P["WIN_H"] / 2)
    rect(ox + P["WALL"], oy + P["DECK_Y0"], ox + W - P["WALL"],
         oy + P["DECK_Y1"], "REF")
    rect(ox + W - P["WALL"], oy + P31["SLOT_Y0"], ox + W,
         oy + P31["SLOT_Y1"], "REF")
    for y in P31["RGB_YS"]:
        circle(ox + P31["RGB_X"], oy + y, 0.9)
    for y in P31["POGO_YS"]:
        circle(ox + P31["POGO_X"], oy + y, 0.9)
    for (mx, my) in P["POST_XY"]:
        circle(ox + mx, oy + my, P["SCR_HOLE_D"] / 2.0)
    sx0 = 100.0
    rect(sx0, oy, sx0 + H, oy + D, "REF")
    out.extend(["0", "ENDSEC", "0", "EOF"])
    with open(path, "w", encoding="ascii", newline="\n") as f:
        f.write("\n".join(out) + "\n")
    print("DXF :", path, os.path.getsize(path))


def main():
    pdf = os.path.join(EXP, "front_template_1to1_v3_1.pdf")
    png = os.path.join(PROBE, "template_preview_v3_1.png")
    dxf = os.path.join(EXP, "front_template_1to1_v3_1.dxf")
    build_pdf(pdf, png)
    build_dxf(dxf)
    with open(dxf, "rb") as f:
        data = f.read()
    with open(os.path.join(EXP, "case_v3_1_openings.dxf"), "wb") as f:
        f.write(data)
    print("DXF :", os.path.join(EXP, "case_v3_1_openings.dxf"), len(data))


if __name__ == "__main__":
    main()
