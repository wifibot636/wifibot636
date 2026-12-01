# -*- coding: utf-8 -*-
"""RS 表盘草图 v3：按用户参考图做奥迪 RS「曲棍球棍」转速带（320x172 1:1），2 帧对比。"""
import os
import re
import math
from PIL import Image, ImageDraw

ROOT = r"E:\6_harness\car-edc\f4_vcp_dash\Components\Devices\SPI_LCD"
OUT = r"E:\6_harness\car-edc\f4-preview\f4-rs-mock.png"
SRC = os.path.join(ROOT, "lcd_font.c")
txt = open(SRC, encoding="utf-8", errors="ignore").read()


def load(name):
    m = re.search(name + r"\s*\[\s*\]\s*\[\s*\d+\s*\]\s*=\s*\{(.*?)\};", txt, re.S)
    return bytes(int(h, 16) for h in re.findall(r"0x([0-9A-Fa-f]{2})", m.group(1)))


FONTS = {
    "1206": (6, 12, load("ascii_1206")),
    "1608": (8, 16, load("ascii_1608")),
    "2412": (12, 24, load("ascii_2412")),
    "3216": (16, 32, load("ascii_3216")),
}
S = 3
W, H = 320, 172
WHITE = (255, 255, 255)
GRAY = (150, 150, 150)
DIM = (48, 48, 48)
RED = (235, 28, 28)
GREEN = (40, 220, 80)
AMBER = (255, 190, 40)
BLACK = (0, 0, 0)

CX0, CY0 = 108, 150          # 转速带起点（OFF）
BEND_Y = 64                   # 水平段中心线
END_X = 296
VTOT, HTOT = CY0 - BEND_Y, END_X - CX0
VMAX = 8000.0
V_BEND = 4000.0
TUBE = 16


def new_frame():
    return Image.new("RGB", (W * S, H * S), BLACK)


def px(d, x, y, c):
    x = int(round(x)); y = int(round(y))
    if 0 <= x < W and 0 <= y < H:
        d.rectangle([x * S, y * S, x * S + S - 1, y * S + S - 1], fill=c)


def text(d, x, y, s, f, c):
    fw, fh, data = FONTS[f]
    row = (fw + 7) // 8
    for ch in s:
        idx = ord(ch) - 32
        base = idx * row * fh
        for r in range(fh):
            for b in range(fw):
                if data[base + r * row + (b >> 3)] & (1 << (b & 7)):
                    px(d, x + b, y + r, c)
        x += fw


def text2x(d, x, y, s, f, c):
    fw, fh, data = FONTS[f]
    row = (fw + 7) // 8
    for ch in s:
        idx = ord(ch) - 32
        base = idx * row * fh
        for r in range(fh):
            for b in range(fw):
                if data[base + r * row + (b >> 3)] & (1 << (b & 7)):
                    for dy in range(2):
                        for dx in range(2):
                            px(d, x + b * 2 + dx, y + r * 2 + dy, c)
        x += fw * 2


def rpm_path(v):
    if v <= V_BEND:
        return CX0, CY0 - (v / V_BEND) * VTOT, True
    t = min(1.0, (v - V_BEND) / (VMAX - V_BEND))
    return CX0 + t * HTOT, BEND_Y, False


def tube(d, color, thick, x0, y0, x1, y1):
    """沿折线画粗线段（垂直段 + 水平段 + 圆角端点用方块近似）"""
    d.rectangle([(x0 - thick // 2) * S, y1 * S, (x0 + thick // 2) * S - 1, y0 * S], fill=color)
    d.rectangle([x0 * S, (y1 - thick // 2) * S, x1 * S, (y1 + thick // 2) * S - 1], fill=color)


def rs_frame(kmh, rpm, gear, fuel, boost, odo, turn, brake):
    im = new_frame()
    d = ImageDraw.Draw(im)

    # 转速带：白管 + 红区 + 黑内芯
    tube(d, WHITE, TUBE, CX0, CY0, END_X, BEND_Y)
    xr, _, _ = rpm_path(6300)
    d.rectangle([xr * S, (BEND_Y - TUBE // 2) * S, END_X * S, (BEND_Y + TUBE // 2) * S - 1], fill=RED)
    tube(d, BLACK, TUBE - 8, CX0, CY0, END_X, BEND_Y)

    # 数字 0..8
    for v in range(0, 9000, 1000):
        x, y, vert = rpm_path(v)
        s = str(v // 1000)
        c = RED if v >= 6300 else WHITE
        if vert:
            text(d, x - 30, y - 6, s, "1608", c)
        else:
            text(d, x - 4, y - 24, s, "1608", c)
    text(d, CX0 - 4, CY0 + 2, "OFF", "1206", GRAY)

    # 指针：横跨管身的小红条 + 白芯
    x, y, vert = rpm_path(rpm)
    if vert:
        d.rectangle([(x - 11) * S, y * S, (x + 11) * S - 1, y * S + S - 1], fill=RED)
        d.rectangle([(x - 8) * S, y * S, (x + 8) * S - 1, y * S + S - 1], fill=WHITE)
    else:
        d.rectangle([x * S, (y - 11) * S, x * S + S - 1, (y + 11) * S - 1], fill=RED)
        d.rectangle([x * S, (y - 8) * S, x * S + S - 1, (y + 8) * S - 1], fill=WHITE)

    # 顶部：RS 徽标 / 转向箭头 / 警告灯
    text(d, 6, 4, "RS", "1608", RED)
    d.rectangle([6 * S, 22 * S, 28 * S - 1, 23 * S], fill=RED)
    if turn == 1:
        for i in range(6):
            px(d, 118 - i, 12 - i, AMBER)
            px(d, 118 - i, 12 + i, AMBER)
        d.rectangle([111 * S, 11 * S, 112 * S - 1, 13 * S - 1], fill=AMBER)
    elif turn == 2:
        for i in range(6):
            px(d, 118 + i, 12 - i, AMBER)
            px(d, 118 + i, 12 + i, AMBER)
        d.rectangle([124 * S, 11 * S, 125 * S - 1, 13 * S - 1], fill=AMBER)
    if rpm >= 6300:
        for deg in range(0, 360, 8):
            a = math.radians(deg)
            px(d, 302 + 5 * math.sin(a), 11 + 5 * math.cos(a), RED)
        text(d, 299, 7, "!", "1206", WHITE)

    # 换挡灯
    for i in range(7):
        x0 = 168 + i * 17
        thr = 3600 + i * 380
        if rpm >= thr:
            c = GREEN if thr < 5000 else (AMBER if thr < 5800 else RED)
        else:
            c = (26, 26, 26)
        if rpm >= 6300 and i >= 5 and (int(rpm) // 100) % 2 == 0:
            c = RED
        d.rectangle([x0 * S, 30 * S, (x0 + 12) * S - 1, 37 * S - 1], fill=c)

    # 中央：大车速 + km/h + 挡位
    sw = 32 * len(str(int(kmh)))
    text2x(d, 150 + (96 - sw) // 2, 82, str(int(kmh)), "3216", WHITE)
    text(d, 162, 148, "km/h", "1206", GRAY)
    text2x(d, 276, 82, str(gear), "2412", WHITE)
    text(d, 270, 134, "GEAR", "1206", GRAY)

    # 左侧：FUEL / BOOST / BRAKE / RS MODE
    text(d, 6, 50, "FUEL", "1206", GRAY)
    d.rectangle([6 * S, 64 * S, 74 * S - 1, 72 * S - 1], outline=DIM)
    d.rectangle([7 * S, 65 * S, (7 + int(66 * fuel / 100.0)) * S - 1, 71 * S - 1], fill=WHITE)
    text(d, 6, 88, "BOOST", "1206", GRAY)
    d.rectangle([6 * S, 102 * S, 74 * S - 1, 110 * S - 1], outline=DIM)
    bw = int(66 * min(1.0, boost))
    if bw > 0:
        d.rectangle([7 * S, 103 * S, (7 + bw) * S - 1, 109 * S - 1],
                    fill=RED if boost > 1.2 else AMBER)
    if brake:
        text(d, 6, 122, "BRAKE", "1206", RED)
    text(d, 6, 140, "RS MODE", "1206", RED)

    # 底部：ODO
    text(d, 200, 158, "ODO %5d" % int(odo), "1608", GRAY)

    return im


frames = [
    dict(kmh=0, rpm=850, gear=1, fuel=78, boost=0.2, odo=14356, turn=0, brake=0),
    dict(kmh=180, rpm=6500, gear=5, fuel=77, boost=1.3, odo=14362, turn=1, brake=0),
]
im = Image.new("RGB", (W * S * 2 + 12, H * S + 24), (16, 16, 16))
for i, f in enumerate(frames):
    im.paste(rs_frame(**f), (i * (W * S + 12) + 6, 12))
im.save(OUT)
print("saved", OUT, im.size)
