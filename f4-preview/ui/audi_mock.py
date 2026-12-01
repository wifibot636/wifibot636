# -*- coding: utf-8 -*-
"""audi_mock.py -- 奥迪 Virtual Cockpit 风格仪表盘版式草图（320x172）。

用 lcd_font.c 里的 ascii_1206 / 1608 / 2412 / 3216 字模，1:1 复算像素，
输出 4 帧 2x2 拼图 f4-audi-mock.png，方便在改 C 代码前先看效果。
"""
import os
import re
import math

import numpy as np
from PIL import Image, ImageDraw

D = os.path.dirname(os.path.abspath(__file__))
FONT_C = r"E:\6_harness\car-edc\f4_vcp_dash\Components\Devices\SPI_LCD\lcd_font.c"

W, H = 320, 172
SC = 3

# ---- 颜色（RGB565） --------------------------------------------------------
C_BG     = 0x0000
C_WHITE  = 0xFFFF
C_SILVER = 0xC618
C_RING   = 0x39E7
C_GRAY   = 0x39E7
C_DIM    = 0x2104
C_RED    = 0xF800
C_AMBER  = 0xFD20
C_FUEL   = 0xFFFF

G1_CX, G2_CX, G_CY = 76, 244, 92
R_OUT, R_TICK_IN, R_LABEL = 58, 51, 44
R_NDL_IN, R_NDL_OUT = 20, 56
SWEEP = 240.0

D2R = math.pi / 180.0


def parse_fonts():
    src = open(FONT_C, "r", encoding="utf-8", errors="ignore").read()
    fonts = {}
    for name, size in (("ascii_1206", 12), ("ascii_1608", 16),
                       ("ascii_2412", 48), ("ascii_3216", 64)):
        m = re.search(r"const unsigned char %s\[\]\[%d\]=\{(.*?)\n\};" % (name, size),
                      src, re.S)
        glyphs = []
        for entry in re.finditer(r"\{([0-9A-Fa-fx,]+)\}", m.group(1)):
            vals = [int(v, 16) for v in entry.group(1).split(",") if v.strip()]
            if len(vals) == size:
                glyphs.append(vals)
        fonts[name] = glyphs
    return fonts


FONTS = parse_fonts()


class Font:
    def __init__(self, name, w, h):
        self.name, self.w, self.h = name, w, h
        self.glyphs = FONTS[name]

    def bits(self, ch):
        i = ord(ch) - 32
        g = self.glyphs[i if 0 <= i < len(self.glyphs) else 0]
        bpr = (self.w + 7) // 8
        out = np.zeros((self.h, self.w), dtype=bool)
        for row in range(self.h):
            for b in range(bpr):
                d = g[row * bpr + b]
                for bit in range(8):
                    x = b * 8 + bit
                    if x < self.w:
                        out[row, x] = bool(d & 1)
                    d >>= 1
        return out


F1206 = Font("ascii_1206", 6, 12)
F1608 = Font("ascii_1608", 8, 16)
F2412 = Font("ascii_2412", 12, 24)
F3216 = Font("ascii_3216", 16, 32)


def c565(c):
    return np.array([(c >> 11 & 31) * 255 // 31,
                     (c >> 5 & 63) * 255 // 63,
                     (c & 31) * 255 // 31], dtype=np.uint8)


class Cv:
    def __init__(self):
        self.px = np.zeros((H, W), dtype=np.uint32)

    def pix(self, x, y, c):
        if 0 <= x < W and 0 <= y < H:
            self.px[y, x] = c

    def rect(self, x, y, w, h, c):
        x0, y0 = max(x, 0), max(y, 0)
        x1, y1 = min(x + w, W), min(y + h, H)
        if x1 > x0 and y1 > y0:
            self.px[y0:y1, x0:x1] = c

    def line(self, x0, y0, x1, y1, t, c):
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        half = t // 2
        for i in range(steps + 1):
            x = round(x0 + (x1 - x0) * i / steps)
            y = round(y0 + (y1 - y0) * i / steps)
            self.rect(x - half, y - half, t, t, c)

    def disc(self, cx, cy, r, c):
        for dy in range(-r, r + 1):
            dx = int(math.sqrt(max(r * r - dy * dy, 0)) + 0.5)
            self.rect(cx - dx, cy + dy, 2 * dx + 1, 1, c)

    def text(self, x, y, s, f, fg, bg=None, scale=1):
        for i, ch in enumerate(s):
            b = f.bits(ch)
            for yy in range(f.h):
                for xx in range(f.w):
                    if b[yy, xx]:
                        self.rect(x + i * f.w * scale + xx * scale,
                                  y + yy * scale, scale, scale, fg)

    def tcenter(self, cx, cy, s, f, fg, scale=1):
        w = len(s) * f.w * scale
        self.text(cx - w // 2, cy - f.h * scale // 2, s, f, fg, scale=scale)

    def img(self):
        out = np.zeros((H, W, 3), dtype=np.uint8)
        for y in range(H):
            for x in range(W):
                out[y, x] = c565(int(self.px[y, x]))
        return out


def val2deg(vmax, v):
    return -SWEEP / 2 + SWEEP * (v / vmax)


def gauge(cv, cx, cy, vmax, step, label_step, label_div, redline, value, digits):
    # 外圈细弧
    for i in range(0, 241):
        a = -SWEEP / 2 + SWEEP * i / 240.0
        x = cx + round(R_OUT * math.sin(a * D2R))
        y = cy - round(R_OUT * math.cos(a * D2R))
        cv.pix(x, y, C_GRAY)
    # 红线弧（在刻度外侧，加粗）
    for i in range(0, 241):
        a = -SWEEP / 2 + SWEEP * i / 240.0
        v = vmax * (a + SWEEP / 2) / SWEEP
        if v >= redline:
            for r in (R_OUT, R_OUT - 2):
                x = cx + round(r * math.sin(a * D2R))
                y = cy - round(r * math.cos(a * D2R))
                cv.pix(x, y, C_RED)
    # 刻度 + 数字
    v = 0
    while v <= vmax:
        a = val2deg(vmax, v)
        sa, ca = math.sin(a * D2R), math.cos(a * D2R)
        cv.line(cx + round(R_TICK_IN * sa), cy - round(R_TICK_IN * ca),
                cx + round(R_OUT * sa), cy - round(R_OUT * ca),
                2, C_RED if v >= redline else C_WHITE)
        v += step
    v = 0
    while v <= vmax:
        a = val2deg(vmax, v)
        sa, ca = math.sin(a * D2R), math.cos(a * D2R)
        lv = v // label_div if label_div > 1 else v
        cv.tcenter(cx + round(R_LABEL * sa), cy - round(R_LABEL * ca),
                   str(int(lv)), F1206, C_SILVER)
        v += label_step
    # 指针：红色主体 + 内段白芯 + 中心环
    a = val2deg(vmax, value) * D2R
    sa, ca = math.sin(a), math.cos(a)
    cv.line(cx + round(R_NDL_IN * sa), cy - round(R_NDL_IN * ca),
            cx + round(R_NDL_OUT * sa), cy - round(R_NDL_OUT * ca), 2, C_RED)
    rw = R_NDL_OUT - 10
    cv.line(cx + round(R_NDL_IN * sa), cy - round(R_NDL_IN * ca),
            cx + round(rw * sa), cy - round(rw * ca), 1, C_WHITE)
    cv.disc(cx, cy, 3, C_RING)
    cv.disc(cx, cy, 2, C_BG)


def draw_frame(cv, kmh, rpm, gear, fuel, turn, blink, warn, brake, odo):
    cv.px[:, :] = C_BG
    gauge(cv, G1_CX, G_CY, 240, 20, 40, 1, 220, kmh, 3)
    gauge(cv, G2_CX, G_CY, 8000, 1000, 1000, 1000, 6300, rpm, 1)

    # 速度数字 + 单位
    cv.tcenter(G1_CX, G_CY - 2, "%d" % kmh, F3216, C_WHITE)
    cv.tcenter(G1_CX, G_CY + 22, "km/h", F1206, C_SILVER)
    # 挡位
    cv.tcenter(G2_CX, G_CY - 4, str(gear), F2412, C_WHITE, scale=2)
    cv.tcenter(G2_CX, G_CY + 24, "GEAR", F1206, C_SILVER)

    # 转向灯
    for side, x in ((1, 146), (2, 174)):
        on = (turn == side) and blink
        col = C_AMBER if on else C_DIM
        cv.line(x - 5, 14, x + 5, 14, 3, col)
        cv.line(x - 5, 14, x + 1, 8, 3, col)
        cv.line(x - 5, 14, x + 1, 20, 3, col)
    # FUEL
    cv.tcenter(160, 32, "FUEL", F1206, C_SILVER)
    cv.rect(142, 42, 36, 6, C_GRAY)
    cv.rect(143, 43, 34, 4, C_BG)
    cv.rect(143, 43, 34 * fuel // 100, 4, C_FUEL)
    # ODO
    cv.tcenter(160, 56, "ODO", F1206, C_SILVER)
    cv.tcenter(160, 72, "%05d" % odo, F1608, C_WHITE)
    # 红色装饰线 + 型号
    cv.rect(148, 90, 24, 2, C_RED)
    cv.tcenter(160, 100, "EDC-1", F1206, C_DIM)
    # 警告灯
    if warn:
        cv.disc(300, 12, 5, C_RED)
        cv.rect(299, 9, 2, 4, C_WHITE)
        cv.pix(300, 15, C_WHITE)
    else:
        for i in range(0, 360, 6):
            cv.pix(300 + round(5 * math.sin(i * D2R)),
                   12 - round(5 * math.cos(i * D2R)), C_DIM)
    # 刹车
    if brake:
        cv.tcenter(160, 140, "BRAKE", F1608, C_RED)
    # 左上角品牌
    cv.text(8, 6, "EDC", F1206, C_WHITE)
    cv.rect(8, 20, 26, 2, C_RED)


def sheet(frames, path):
    imgs = [Image.fromarray(f) for f in frames]
    w, h = W * SC, H * SC
    canvas = Image.new("RGB", (w * 2 + 30, h * 2 + 30), (24, 24, 24))
    for i, im in enumerate(imgs):
        im = im.resize((w, h), Image.NEAREST)
        x = (i % 2) * (w + 10) + 10
        y = (i // 2) * (h + 10) + 10
        canvas.paste(im, (x, y))
    canvas.save(path)
    print("saved", path, canvas.size)


def main():
    frames = []
    states = [
        dict(kmh=0,   rpm=850,  gear=1, fuel=78, turn=0, blink=0, warn=0, brake=0, odo=14356),
        dict(kmh=68,  rpm=4200, gear=2, fuel=76, turn=2, blink=1, warn=0, brake=0, odo=14356),
        dict(kmh=132, rpm=5600, gear=4, fuel=74, turn=1, blink=1, warn=0, brake=0, odo=14357),
        dict(kmh=96,  rpm=3100, gear=3, fuel=70, turn=0, blink=0, warn=1, brake=1, odo=14358),
    ]
    for st in states:
        cv = Cv()
        draw_frame(cv, **st)
        frames.append(cv.img())
    sheet(frames, os.path.join(D, "f4-audi-mock.png"))


if __name__ == "__main__":
    main()



