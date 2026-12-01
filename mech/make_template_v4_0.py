# -*- coding: utf-8 -*-
"""make_template_v4_0.py - car-edc V4.0 FPC bare-screen bay DRAFT, 1:1 A4 sheet.

Lead m03154: bare FPC panel (HDK same 8P 0.5), only a review draft:
  panel 19.39 x 36.28 x 1.4 (rotated: 36.28 wide x 19.39 high)
  AA 17.39 x 32.35 (rotated 32.35 x 17.39), FPC tail 20.09 from the short edge
  window ~35.6 x 18.6 R1, 1.2-1.5 light-shield border where possible
  foam / PSA presses the panel onto the front shell, 2.2 z reserved for FPC bend
  assess 22 -> 21 mm thickness; battery 903040 / speaker chamber unchanged

Outputs: exports/v4_0_screen_bay_1to1.pdf / .dxf, probe/v4_0_screen_bay_1to1.png
This is a DRAFT only - v3.3e shells / templates are NOT modified.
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
CX, CY = W / 2.0, H / 2.0

# --- v4.0 screen bay numbers (case frame, mm) ---------------------------------
SCR_CX, SCR_CY = 30.0, 27.25          # window centre (same as v3.x)
PAN_W, PAN_H, PAN_T = 36.28, 19.39, 1.4
AA_W, AA_H = 32.35, 17.39
WIN_W, WIN_H, WIN_R = 35.6, 18.6, 1.0
BAY_W, BAY_H = 36.68, 19.79          # 0.2 mm clearance per side
BAY_FLOOR_Z = 21.4                    # pocket floor = ring back face
PAN_Z0, PAN_Z1 = 20.0, 21.4          # panel back / front
PLATE_Z0, PLATE_Z1 = 20.5, 22.0      # existing front bezel plate
PCB_TOP = 18.0
FPC_GAP = PAN_Z0 - PCB_TOP           # 2.0
FPC_R = 0.8
FPC_TAIL = 20.09
CONN_CAND = [(40.0, 20.0), (30.0, 20.0)]
FPC_EXIT = (SCR_CX + PAN_W / 2.0, SCR_CY)   # (48.14, 27.25)

FX, FY = 22.0, 32.0                  # 1:1 top view origin (page mm)


def fx(x):
    return FX + x


def fy(y):
    return FY + (H - y)


def line(pg, x1, y1, x2, y2, col=C_OUT, w=0.4, dash=False):
    if dash:
        _dash(pg, x1, y1, x2, y2, col, w)
    else:
        pg.line(x1, y1, x2, y2, col, w)


def _dash(pg, x1, y1, x2, y2, col, w=0.3, on=1.2, off=0.9):
    import math
    L = math.hypot(x2 - x1, y2 - y1)
    if L <= 0:
        return
    n = max(1, int(L // (on + off)))
    ux, uy = (x2 - x1) / L, (y2 - y1) / L
    t = 0.0
    while t < L:
        a = t
        b = min(t + on, L)
        pg.line(x1 + ux * a, y1 + uy * a, x1 + ux * b, y1 + uy * b, col, w)
        t += on + off


def rrect(pg, cx, cy, w, h, r, col=C_OUT, width=0.5, dash=False):
    x0, x1 = fx(cx - w / 2.0), fx(cx + w / 2.0)
    y0, y1 = fy(cy + h / 2.0), fy(cy - h / 2.0)
    if not dash:
        pg.rrect(fx(cx), fy(cy), w, h, r, col, width)
        return
    # dashed rounded rectangle made of straight segments only (approx corners)
    _dash(pg, x0 + r, y0, x1 - r, y0, col, width)
    _dash(pg, x0 + r, y1, x1 - r, y1, col, width)
    _dash(pg, x0, y0 + r, x0, y1 - r, col, width)
    _dash(pg, x1, y0 + r, x1, y1 - r, col, width)


def draw_top(pg):
    # body outline
    pg.rrect(fx(CX), fy(CY), W, H, R, C_OUT, 0.6)
    # window (through the front bezel ring)
    rrect(pg, SCR_CX, SCR_CY, WIN_W, WIN_H, WIN_R, C_OUT, 0.6)
    # panel outline + bay pocket
    rrect(pg, SCR_CX, SCR_CY, PAN_W, PAN_H, 0.6, C_REF, 0.35, dash=True)
    rrect(pg, SCR_CX, SCR_CY, BAY_W, BAY_H, 0.6, C_GRN, 0.35, dash=True)
    # AA outline
    rrect(pg, SCR_CX, SCR_CY, AA_W, AA_H, 0.0, C_HOLE, 0.35, dash=True)
    # old module pocket outline (for comparison, v3.x 40 x 22)
    rrect(pg, SCR_CX, SCR_CY, 40.0, 22.0, 0.0, C_REF, 0.25, dash=True)
    # PCB footprint
    rrect(pg, 30.0, 20.0, 55.0, 35.0, 2.0, C_PCB, 0.3, dash=True)
    # FPC tail: from the panel short edge to candidate connectors
    ex, ey = FPC_EXIT
    line(pg, fx(ex), fy(ey), fx(ex), fy(20.0), C_GRN, 0.8)
    line(pg, fx(ex), fy(20.0), fx(40.0), fy(20.0), C_GRN, 0.8)
    line(pg, fx(40.0), fy(20.0), fx(CONN_CAND[0][0] + 2.0), fy(20.0), C_GRN, 0.8)
    for (cx, cy) in CONN_CAND:
        pg.rect(fx(cx) - 2.3, fy(cy) - 1.1, fx(cx) + 2.3, fy(cy) + 1.1, C_HOLE, 0.4)
    # bend radii markers
    pg.circle(fx(ex) - FPC_R, fy(20.0) + FPC_R, FPC_R, C_GRN, 0.3, dash="[0.9 0.9] 0")
    # labels
    # dims
    pg.dim_h(fx(12.2), fx(47.8), fy(0.0) + 2.4, "35.6", 4.2)
    pg.dim_v(fy(0.0), fy(H), fx(0.0) - 8.0, "40.0", 4.4)
    pg.dim_h(fx(0.0), fx(W), fy(0.0) + 6.6, "60.0", 4.2)
    pg.dim_v(fy(18.0), fy(36.8), fx(W) + 7.0, "18.6", 4.4)


def draw_section(pg):
    """y-z section (look from +x): z horizontal 0..22, y vertical 0..40."""
    ox, oy = 152.0, 92.0          # z0 at ox, y0 at oy (page mm), 1:1
    sc = 1.0

    def X(z):
        return ox + z * sc

    def Y(y):
        return oy - y * sc

    # back / front shell silhouettes
    pg.rect(X(0.0), Y(40.0), X(1.5), Y(0.0), C_REF, 0.4)          # back plate
    pg.rect(X(20.5), Y(40.0), X(22.0), Y(0.0), C_OUT, 0.5)        # bezel plate
    pg.rect(X(1.5), Y(40.0), X(20.5), Y(0.0), C_REF, 0.25)        # cavity outline
    # battery, PCB, speaker
    pg.rect(X(6.6), Y(35.0), X(16.1), Y(5.0), C_PCB, 0.3)
    pg.rect(X(16.4), Y(37.5), X(18.0), Y(2.5), C_PCB, 0.45)
    pg.rect(X(1.5), Y(23.0), X(5.6), Y(3.0), C_HOLE, 0.3)
    # panel + window ring + FPC
    pg.rect(X(PAN_Z0), Y(17.56), X(PAN_Z1), Y(36.95), C_GRN, 0.5)
    pg.rect(X(PAN_Z1), Y(18.0), X(22.0), Y(18.0), C_OUT, 0.3)     # ring front
    pg.rect(X(PAN_Z1), Y(36.8), X(22.0), Y(36.8), C_OUT, 0.3)
    # FPC ribbon in the 2.0 mm gap
    pg.line(X(PAN_Z0), Y(27.25), X(18.6), Y(27.25), C_GRN, 0.9)   # bend start
    pg.line(X(18.6), Y(27.25), X(18.6), Y(20.0), C_GRN, 0.9)
    pg.line(X(18.6), Y(20.0), X(18.0), Y(20.0), C_GRN, 0.9)
    pg.text(X(18.9), Y(28.4), "FPC r0.8 弯折", size=3.2, col=C_GRN)
    # z dims
    pg.dim_h(X(0.0), X(PAN_Z0), Y(40.0) - 6.0, "20.0", 3.8)
    pg.dim_h(X(PAN_Z0), X(22.0), Y(40.0) - 11.0, "2.0", 3.8)
    pg.text(X(0.0) - 6.0, Y(0.0) + 3.0, "z0 后外面", size=3.2, col=C_TXT)
    pg.text(X(22.0) + 1.0, Y(0.0) + 3.0, "z22 前面", size=3.2, col=C_TXT)
    pg.text(ox, oy + 5.0, "y-z 剖面 1:1（沿 +x 看；z 向右）", size=3.8, col=C_TXT)


def draw_text(pg):
    pg.text(FX - 2.0, 12.0,
            "c a r - e d c    V 4 . 0  屏仓草案（FPC 裸屏 · 仅评审）"
            "        1 : 1 顶视模板", size=9.2, col=C_TXT)
    pg.text(FX - 2.0, 17.2,
            "打印：A4 横向 / 100 %（实际大小）/ 不勾选“适合页面”；先用下方 60 mm 校核尺验证。", size=4.6, col=C_TXT)
    pg.text(FX - 2.0, 21.0,
            "面板 36.28x19.39x1.4 横放；AA 32.35x17.39；窗口 35.6x18.6 R1（z20.0-21.4）；"
            "FPC 弯折空间 z18-20 = 2.0（r0.8）。", size=3.9, col=C_DIM)
    pg.text(FX - 2.0, 24.6,
            "FPC 短边(x48.14)出 → 下折 → 板顶座；座建议 (40,20) 路径15.4；"
            "座居中 (30,20) 需 25.4 > 20.09 不可行。", size=3.9, col=C_DIM)

    # legend
    lx, ly = FX - 2.0, 84.5
    pg.text(lx, ly, "图例（1:1，可直接剪下比对）", size=5.2, col=C_TXT)
    items = [
        ("1", "窗口 35.6x18.6 R1（前壳面板开窗，遮光边 0.6–1.6）"),
        ("2", "面板 36.28x19.39x1.4（虚线）；AA 32.35x17.39"),
        ("3", "屏仓凹台 36.68x19.79（0.2/边），深 0.9；窗框余 0.6"),
        ("4", "FPC 尾 20.09（绿）：短边出 → 下折 → 板顶座"),
        ("5", "FPC 座候选 A (40,20) ✔ / B (30,20) ✘"),
        ("6", "PCB 55x35 R2（虚线）；旧模块占位 40x22（灰虚线，去掉）"),
    ]
    for i, (n, s) in enumerate(items):
        yy = ly + 5.6 + i * 5.2
        pg.badge(int(n), lx + 2.0, yy - 0.9)
        pg.text(lx + 5.6, yy, s, size=3.9, col=C_TXT)

    # z stack rows
    kx, ky = 152.0, 106.0
    pg.text(kx, ky, "屏仓 z 层叠（后→前，mm）", size=5.2, col=C_TXT)
    rows = [
        "后壳背板 1.5  z0-1.5；喇叭腔 z1.5-5.6；腔盖 z5.6-6.6",
        "电池 903040  z6.6-16.1（不变）",
        "PCB 1.6  z16.4-18.0（不变）",
        "FPC 弯折空间  z18.0-20.0（2.0mm，r0.8 需 ≥1.0）",
        "裸屏面板 1.4  z20.0-21.4（前面 z21.4 贴窗框背）",
        "前壳窗框 0.6  z21.4-22.0（开窗 35.6x18.6 R1）",
        "总厚 22.0 不变（v3.3e 壳体除前面板开窗/凹台外不改）",
        "22→21 评估：z18 以上只剩 3.0，屏 1.4+框 0.6=2.0，",
        "  FPC 只剩 1.0 < 2.0 需求；PCB 下移 1.0 会压电池 0.7",
        "  → 21mm 不可行；21.9 需窗框减到 0.5（可选）",
    ]
    for i, s in enumerate(rows):
        pg.text(kx, ky + 5.2 + i * 3.9, s, size=3.6, col=C_TXT)

    # notes
    nx, ny = 152.0, 152.0
    pg.text(nx, ny, "注意（草案，仅评审；v3.3e STL/模板未动）", size=5.0, col=C_TXT)
    notes = [
        "1. 屏用 0.2mm 双面胶 + 0.3 泡棉压在前壳窗框背面；四周 0.2 间隙。",
        "2. 窗框余料 0.6mm，推荐窗框内加 0.3 加强肋或后贴网片。",
        "3. FPC 不得穿 PCB 开孔：路径在板上方 2.0 空间内走，避开电池（z<16.1）。",
        "4. 遮光边：长边 1.63（AA 到窗口），短边仅 0.61（受面板 19.39 限制）。",
        "5. 待 hw 定 FPC 座最终位置/朝向；若座居中则面板/座需重新排布。",
        "6. 本草案先不动 v3.3e 的 STL 与模板；定稿后另出 v4.0 前壳。",
    ]
    for i, s in enumerate(notes):
        pg.text(nx, ny + 5.2 + i * 4.0, s, size=3.6, col=C_TXT)

    # 60 mm ruler
    ry = 196.0
    pg.line(FX, ry, FX + 60.0, ry, C_TXT, 0.6)
    for i in range(0, 61):
        hh = 2.2 if i % 10 == 0 else (1.2 if i % 5 == 0 else 0.7)
        pg.line(FX + i, ry, FX + i, ry - hh, C_TXT, 0.35)
        if i % 10 == 0:
            pg.text(FX + i, ry + 4.2, "%d" % i, size=3.6, col=C_TXT)
    pg.text(FX + 63.0, ry + 4.2, "mm  校核尺（这段应为 60 mm）", size=4.2, col=C_TXT)


def build_pdf(path_pdf, path_png):
    doc = fitz.open()
    pg = Page(doc)
    draw_top(pg)
    draw_section(pg)
    draw_text(pg)
    doc.save(path_pdf)
    page = doc[0]
    page.get_pixmap(dpi=120).save(path_png)
    doc.close()


class Dxf:
    def __init__(self):
        self.ent = []

    def line(self, x1, y1, x2, y2, layer="OUTLINE"):
        self.ent.append("0\nLINE\n8\n%s\n10\n%.4f\n20\n%.4f\n11\n%.4f\n21\n%.4f"
                        % (layer, x1, y1, x2, y2))

    def rect(self, x0, y0, x1, y1, layer="OUTLINE"):
        self.line(x0, y0, x1, y0, layer)
        self.line(x1, y0, x1, y1, layer)
        self.line(x1, y1, x0, y1, layer)
        self.line(x0, y1, x0, y0, layer)

    def circle(self, cx, cy, r, layer="HOLES"):
        self.ent.append("0\nCIRCLE\n8\n%s\n10\n%.4f\n20\n%.4f\n40\n%.4f"
                        % (layer, cx, cy, r))

    def text(self, x, y, s, layer="TEXT"):
        self.ent.append("0\nTEXT\n8\n%s\n10\n%.4f\n20\n%.4f\n40\n2.5\n1\n%s"
                        % (layer, x, y, s))

    def save(self, path):
        head = ["0", "SECTION", "2", "HEADER", "9", "$ACADVER", "1", "AC1009",
                "9", "$INSUNITS", "70", "4", "0", "ENDSEC",
                "0", "SECTION", "2", "TABLES", "0", "ENDSEC",
                "0", "SECTION", "2", "ENTITIES"]
        tail = ["0", "ENDSEC", "0", "EOF"]
        out = "\n".join(head) + "\n" + "\n".join(self.ent) + "\n" + "\n".join(tail) + "\n"
        with open(path, "w", encoding="ascii", newline="\n") as f:
            f.write(out)


def build_dxf(path):
    d = Dxf()
    # body outline (rect approximation of the R3 body, plus corner arcs skipped)
    d.rect(0.0, 0.0, W, H, "OUTLINE")
    d.rect(SCR_CX - WIN_W / 2, SCR_CY - WIN_H / 2,
           SCR_CX + WIN_W / 2, SCR_CY + WIN_H / 2, "WINDOW")
    d.rect(SCR_CX - PAN_W / 2, SCR_CY - PAN_H / 2,
           SCR_CX + PAN_W / 2, SCR_CY + PAN_H / 2, "PANEL")
    d.rect(SCR_CX - AA_W / 2, SCR_CY - AA_H / 2,
           SCR_CX + AA_W / 2, SCR_CY + AA_H / 2, "AA")
    d.rect(SCR_CX - BAY_W / 2, SCR_CY - BAY_H / 2,
           SCR_CX + BAY_W / 2, SCR_CY + BAY_H / 2, "BAY")
    for (cx, cy) in CONN_CAND:
        d.rect(cx - 2.3, cy - 1.1, cx + 2.3, cy + 1.1, "FPC")
    d.text(2, 38.0, "car-edc V4.0 screen-bay DRAFT - case frame, mm")
    d.save(path)


def main():
    os.makedirs(EXP, exist_ok=True)
    os.makedirs(PROBE, exist_ok=True)
    pdf = os.path.join(EXP, "v4_0_screen_bay_1to1.pdf")
    png = os.path.join(PROBE, "v4_0_screen_bay_1to1.png")
    dxf = os.path.join(EXP, "v4_0_screen_bay_1to1.dxf")
    build_pdf(pdf, png)
    build_dxf(dxf)
    print("PDF :", pdf, os.path.getsize(pdf))
    print("PNG :", png)
    print("DXF :", dxf, os.path.getsize(dxf))


if __name__ == "__main__":
    main()
