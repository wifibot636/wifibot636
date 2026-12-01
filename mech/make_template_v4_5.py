# -*- coding: utf-8 -*-
"""make_template_v4_5.py - 1:1 A4 top-view template for the v4.5 screen bay.

v4.5 = v4.4 carrier frame thinned to 0.9 + 0.3 compressed foam ring; smaller
panel 36.28 x 19.36 (cavity 36.6 x 19.7).  Draft only: NOT for production.
"""
import os

import fitz

from make_template_v3 import (Page, MM, C_OUT, C_HOLE, C_REF, C_PCB, C_DIM,
                              C_TXT, C_BADGE, C_GRN)

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "exports", "_draft_v4_5")
PROBE = os.path.join(HERE, "probe", "_draft")
os.makedirs(OUT, exist_ok=True)
os.makedirs(PROBE, exist_ok=True)

W, H, D = 60.0, 40.0, 22.0
CX, CY = 30.0, 27.25
PAN_W, PAN_H, PAN_T = 36.28, 19.36, 1.56
CAR_W, CAR_H = 36.6, 19.7
CAV_W, CAV_H = 36.60, 19.70
AA_W, AA_H = 32.35, 17.39
WIN_W, WIN_H, WIN_R = 34.6, 18.6, 1.0
PAN_Z0, PAN_Z1 = 19.40, 20.96
PLATE_Z0, PLATE_Z1 = 20.96, 22.0
CAR_Z0, CAR_Z1 = 18.2, 19.10
CO_W, CO_H = 33.0, 16.0
SLOT = (46.5, 22.4, 48.2, 32.4)      # open through-slot in the carrier right border
TABS = [(8.0, 34.0, 12.4, 37.0), (47.6, 34.0, 52.0, 37.0)]
POSTS = [(10.2, 35.5), (49.8, 35.5)]
POST_R, SCREW_R = 2.3, 1.1
FPC_TAIL = 20.09
CONN_X0, CONN_X1 = 49.9, 56.4
CONN_Y0, CONN_Y1 = 22.4, 31.9
CONN_H = 2.0

FX, FY = 22.0, 34.0
SX, SY = 118.0, 46.0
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


def rrect(pg, cx, cy, w, h, r, col, width=0.35, dashed=False):
    if not dashed:
        pg.rrect(cx, cy, w, h, r, col, width)
        return
    sh = pg.page.new_shape()
    path = sh.draw_rect(fitz.Rect((cx - w / 2) * MM2, (cy - h / 2) * MM2,
                                  (cx + w / 2) * MM2, (cy + h / 2) * MM2))
    sh.finish(color=col, width=width, dashes="[0.9 0.9] 0")
    sh.commit()


def brect(pg, x0, y0, x1, y1, col=C_REF, w=0.35):
    """Axis-aligned rectangle in page mm (x0<x1, y0<y1)."""
    pg.rect(x0, y0, x1, y1, col, w)


def draw_top(pg):
    # body + window + cavity + panel
    rrect(pg, fx(CX), fy(CY), W, H, 3.0, C_OUT, 0.9)
    rrect(pg, fx(CX), fy(CY), WIN_W, WIN_H, WIN_R, C_HOLE, 0.5)
    rrect(pg, fx(CX), fy(CY), CAV_W, CAV_H, 1.2, C_REF, 0.3, True)
    rrect(pg, fx(CX), fy(CY), PAN_W, PAN_H, 0.8, C_REF, 0.35, True)
    rrect(pg, fx(CX), fy(CY), AA_W, AA_H, 0.5, C_REF, 0.25, True)
    # carrier frame
    rrect(pg, fx(CX), fy(CY), CAR_W, CAR_H, 1.2, C_GRN, 0.8)
    rrect(pg, fx(CX), fy(CY), CO_W, CO_H, 1.2, C_GRN, 0.45, True)
    # FPC through-slot (green thick, open at the outer edge)
    brect(pg, fx(SLOT[0]), fy(SLOT[3]), fx(SLOT[2]), fy(SLOT[1]), C_GRN, 0.9)
    for (x0, y0, x1, y1) in TABS:
        brect(pg, fx(x0), fy(y1), fx(x1), fy(y0), C_GRN, 0.6)
    for (x, y) in POSTS:
        pg.circle(fx(x), fy(y), SCREW_R, C_HOLE, 0.7)
        line(pg, fx(x - POST_R), fy(y), fx(x + POST_R), fy(y), C_REF, 0.25, "[0.8 0.8] 0")
        line(pg, fx(x), fy(y - POST_R), fx(x), fy(y + POST_R), C_REF, 0.25, "[0.8 0.8] 0")
    # connector keepout
    rrect(pg, fx((CONN_X0 + CONN_X1) / 2), fy((CONN_Y0 + CONN_Y1) / 2),
          CONN_X1 - CONN_X0, CONN_Y1 - CONN_Y0, 0.4, C_PCB, 0.45, True)
    # dims
    pg.dim_h(fx(0), fx(W), fy(0) + 8.0, "60.0", size=5.2)
    pg.dim_v(fy(0), fy(H), fx(0) - 8.0, "40.0", size=5.2)
    pg.dim_h(fx(CX - WIN_W / 2), fx(CX + WIN_W / 2), fy(CY + WIN_H / 2) + 1.6, "34.6", size=4.6)
    pg.dim_v(fy(CY - WIN_H / 2), fy(CY + WIN_H / 2), fx(CX - WIN_W / 2) - 2.6, "18.6", size=4.6)
    pg.dim_h(fx(CX - CAR_W / 2), fx(CX + CAR_W / 2), fy(CY - CAR_H / 2) - 1.6, "36.6 压框", size=4.6)
    pg.text(fx(46.2), fy(20.4), "FPC 槽 1.7×10", size=3.0, col=C_GRN)
    pg.text(fx(CONN_X0), fy(21.2), "FH20 座 9.15×6.14×H2.0", size=3.2, col=C_PCB)
    pg.text(fx(14.5), fy(CY + 4.2), "压框开口 33×16", size=3.6, col=C_GRN)


def draw_section(pg):
    # y-z section, 1:1 (horizontal = z 0..22, vertical = y 0..40)
    def srect(z0, z1, y0, y1, col, w=0.4):
        brect(pg, X(z0), Y(y1), X(z1), Y(y0), col, w)

    srect(0.0, 22.0, 0.0, 40.0, C_REF, 0.45)         # outline
    srect(0.0, 1.5, 0.0, 40.0, C_REF)                # back plate
    srect(1.5, 5.6, 3.0, 27.0, C_REF, 0.3)           # speaker chamber
    srect(6.6, 16.1, 8.0, 35.0, C_REF)               # battery 903040
    srect(16.4, 18.0, 2.5, 37.5, C_REF)              # PCB
    srect(18.0, 19.5, 0.0, 16.5, C_REF, 0.3)         # deck rim
    srect(CAR_Z0, CAR_Z1, 17.5, 37.0, C_GRN)           # carrier frame 0.9
    srect(CAR_Z1, PAN_Z0, 17.62, 36.88, C_BADGE)       # 0.3 compressed foam ring
    srect(19.4, 20.96, 17.57, 36.93, C_PCB)          # panel
    srect(20.96, 22.0, 17.5, 37.0, C_REF)            # bezel
    pg.dim_v(Y(0), Y(22.0), X(22.0) + 5.0, "22.0", size=4.8)
    pg.text(X(0) - 11.0, Y(20.5), "z=0", size=3.8, col=C_TXT)
    pg.text(X(0) - 11.0, Y(1.5), "z=22", size=3.8, col=C_TXT)
    pg.text(X(0), SY - 3.4, "y-z 剖面 1:1（沿 +x 看；z 向右、y 向上）", size=3.6, col=C_TXT)


def draw_text(pg):
    t = 11.0
    pg.text(FX - 2.0, t, "c a r - e d c    V 4 . 5    屏仓草案（裸 FPC 屏 + 0.9 压框 + 压缩泡棉）    仅评审",
            size=9.0, col=C_TXT)
    pg.text(FX - 2.0, t + 5.2,
            "打印：A4 横向 / 100 %（实际大小）/ 不要勾选“适合页面”；先用下方 60 mm 校核尺验证。本页 1:1，可剪下比对压框 / 螺孔 / 开口。",
            size=4.3, col=C_TXT)
    pg.text(FX - 2.0, t + 10.2,
            "面板 36.28×19.36×1.56（玻璃底 z19.40、顶 z20.96，屏下净高 1.40）；屏腔 36.6×19.7；"
            "窗口 34.6×18.6 R1；屏腔 36.6×19.7；压框 36.6×19.7×0.9（z18.2–19.1，开口 33×16，0.3 泡棉槽）+0.3 压缩泡棉；2×M2×3.0 自攻（导孔至 21.9）。",
            size=3.8, col=C_TXT)

    items = [
        ("1", "窗口 34.6×18.6 R1；窗框 1.04（z20.96-22.0），背面 0.2 遮光让位"),
        ("2", "裸屏面板 36.28×19.36×1.56（AA 32.35×17.39），z19.40-20.96"),
        ("3", "3D 打印压框 36.6×19.7×0.9；开口 33×16；正面 0.3 泡棉槽 + 0.3 压缩泡棉"),
        ("4", "压框 FPC 通过槽 1.7×10（x46.5-48.2 / y22.4-32.4，通到外缘）"),
        ("5", "2×M2×3.0 自攻：tab 上 Ø2.2 通孔 + Ø3.6×0.5 沉孔，拧入前壳 Ø4.6 吊柱（导孔至 21.9）"),
        ("6", "FH20 座 9.15×6.14×H2.0（x49.9-56.4 / y22.4-31.9，口朝 −x，插入 4.5）"),
        ("7", "FPC 20.09：开口内 180° 回折两层（2t+r≈1.1 < 1.4）→ 槽 → 90° → 插入"),
        ("8", "屏投影区正面器件 ≤1.3（hw2）"),
    ]
    ly = 88.0
    pg.text(FX - 2.0, ly - 2.6, "图例（1 : 1，可直接剪下比对）", size=5.8, col=C_TXT)
    for (n, txt) in items:
        pg.badge(int(n), FX + 3.2, ly + 2.4, 1.6)
        pg.text(FX + 6.4, ly + 2.9, txt, size=3.4, col=C_TXT)
        ly += 5.0

    kx, ky = 158.0, 86.0
    pg.text(kx, ky - 2.6, "关键尺寸 / 间隙自检（mm）", size=5.4, col=C_TXT)
    rows = [
        "整机 60×40×22（厚度不变）",
        "面板 36.28×19.36×1.56；屏下净高 1.40",
        "压框 36.6×19.7×0.9（z18.2-19.1）",
        "开口 33×16；泡棉槽 0.3（z18.8-19.1）+ 0.3 压缩泡棉（19.1-19.4）",
        "FPC 槽 1.7×10 @ x46.5-48.2 / y22.4-32.4",
        "吊柱 Ø4.6 @ (10.2,35.5)/(49.8,35.5)",
        "吊柱 z19.4-20.96；导孔 Ø1.6 至 z21.9（0.1 顶皮）",
        "螺钉 2×M2×3.0（螺纹 18.7-21.7，导孔 21.9，留 0.1 顶皮）",
        "FPC 20.09；折弯 r≥0.5，层间 0.60",
        "让位槽 x49.9-56.4 / y22.4-31.9 / z18-21",
        "窗框 1.04（z20.96-22.0）",
        "v3.3e 有效；本页 v4.5 草案，不打印不下单",
    ]
    for i, txt in enumerate(rows):
        pg.text(kx, ky + 3.6 + i * 4.6, txt, size=3.2, col=C_TXT)

    nx, ny = 158.0, 152.0
    pg.text(nx, ny, "注意（v4.5 草案；v3.3e 为有效交付）", size=5.0, col=C_TXT)
    notes = [
        "1. 装配：前壳 → 放屏（前表面贴窗框背 20.96）→ 压框（正面 0.3 压缩泡棉压屏背）→ 2×M2×3.0。",
        "2. 压框正面 0.3 泡棉槽；贴 0.3 压缩泡棉（装入后顶面 19.40 与屏背齐平）。",
        "3. 压框打印方向：背面 z18.2 朝下。",
        "4. FPC：右短边出 → 180° 回折 → 通过槽 → 90° → FH20 4.5。",
        "5. 若折弯困难：窗框 1.04 → 0.9（净空 1.54），复核强度与 0.2 让位。"
        "6. M2×3.0 螺纹 18.7–21.7，导孔 21.9；若换 M2×2.5 可不加深导孔（仍 21.4）。",
        "6. 屏投影区正面器件 ≤1.3（hw2）。",
    ]
    for i, txt in enumerate(notes):
        pg.text(nx, ny + 4.8 + i * 4.6, txt, size=3.2, col=C_TXT)

    ry = 198.0
    pg.text(FX - 2.0, ry - 2.6, "0", size=4.2, col=C_TXT)
    for k in range(61):
        x = fx(k)
        h = 2.2 if k % 10 == 0 else (1.4 if k % 5 == 0 else 0.8)
        line(pg, x, ry, x, ry + h, C_OUT, 0.35)
        if k % 10 == 0:
            pg.text(x - 1.4, ry + 3.0, str(k), size=3.8, col=C_TXT)
    line(pg, fx(0), ry, fx(60), ry, C_DIM, 0.5)
    pg.text(fx(60) + 2.0, ry + 1.0, "mm  校核尺（这段应为 60 mm）", size=4.2, col=C_TXT)


def build_pdf():
    doc = fitz.open()
    pg = Page(doc)
    draw_top(pg)
    draw_section(pg)
    draw_text(pg)
    pdf = os.path.join(OUT, "draft_v4_5_screen_bay_1to1.pdf")
    png = os.path.join(PROBE, "draft_v4_5_screen_bay_1to1.png")
    doc.save(pdf)
    page = doc[0]
    page.get_pixmap(dpi=120).save(png)
    doc.close()
    return pdf, png


def main():
    pdf, png = build_pdf()
    print("PDF :", pdf, os.path.getsize(pdf))
    print("PNG :", png)


if __name__ == "__main__":
    main()
