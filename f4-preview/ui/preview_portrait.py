# -*- coding: utf-8 -*-
"""把 dashboard.c v0.2（竖屏 172x320）的布局在 PC 上预览，改布局不用上板。
字体直接从 car-edc\f4_kit_147\Components\Devices\SPI_LCD\lcd_font.c 解析。
"""
import math
import os
import re
from PIL import Image, ImageDraw

LCD_DIR = r"E:\6_harness\car-edc\f4_kit_147\Components\Devices\SPI_LCD"
OUT = r"E:\6_harness\car-edc\f4-preview\f4-dashboard-portrait.png"

src = open(os.path.join(LCD_DIR, "lcd_font.c"), "r", encoding="utf-8", errors="replace").read()


def parse_array(name):
    m = re.search(r"\b" + name + r"\s*\[[^\]]*\]\s*\[\s*(\d+)\s*\]\s*=\s*\{(.*?)\n\};", src, re.S)
    if not m:
        raise SystemExit("array not found: " + name)
    body = m.group(2)
    vals = [int(x, 16) for x in re.findall(r"0[xX]([0-9a-fA-F]{2})", body)]
    per = int(m.group(1))
    n = len(vals) // per
    return [vals[i * per:(i + 1) * per] for i in range(n)]


FONTS = {
    "1206": (parse_array("ascii_1206"), 6, 12),
    "1608": (parse_array("ascii_1608"), 8, 16),
    "3216": (parse_array("ascii_3216"), 16, 32),
}

# ---- 布局常量（与 dashboard.c 保持一致） ----
W, H = 172, 320
SCALE = 3
CX, CY = 86, 108
R_OUT, R_IN, R_LABEL = 70, 62, 77
START, SWEEP = 135.0, 270.0
RPM_MAX, REDLINE = 8000.0, 6300.0
BOT_Y = 196


def rgb565(c):
    r = ((c >> 11) & 0x1F) * 255 // 31
    g = ((c >> 5) & 0x3F) * 255 // 63
    b = (c & 0x1F) * 255 // 31
    return (r, g, b)


C = dict(
    bg=0x10C5, panel=0x1082, cyan=0x07FF, cyan_dim=0x0248, magenta=0xF81F,
    red=0xF800, red_dim=0x8000, white=0xFFFF, label=0x8C71, dim=0x4A69,
    amber=0xFD20, green=0x07E0, black=0x0000,
)

img = Image.new("RGB", (W, H), rgb565(C["bg"]))
px = img.load()
d = ImageDraw.Draw(img)


def pix(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        px[x, y] = rgb565(c)


def rect(x, y, w, h, c):
    for j in range(h):
        for i in range(w):
            pix(int(x + i), int(y + j), c)


def glyph(ch, fname, scale, color, x, y):
    arr, w, h = FONTS[fname]
    idx = ord(ch) - 32
    if idx < 0 or idx >= len(arr):
        return
    bpr = (w + 7) // 8
    g = arr[idx]
    for row in range(h):
        for col in range(w):
            if g[row * bpr + (col >> 3)] & (1 << (col & 7)):
                for sy in range(scale):
                    for sx in range(scale):
                        pix(int(x + col * scale + sx), int(y + row * scale + sy), color)


def text(x, y, s, fname, color, scale=1):
    w = FONTS[fname][1] * scale
    for i, ch in enumerate(s):
        glyph(ch, fname, scale, color, x + i * w, y)


def text_c(cx, y, s, fname, color, scale=1):
    w = len(s) * FONTS[fname][1] * scale
    text(int(cx - w // 2), y, s, fname, color, scale)


def disc(cx, cy, r, color):
    for j in range(-r, r + 1):
        dx = int(math.sqrt(max(r * r - j * j, 0)))
        rect(cx - dx, cy + j, 2 * dx + 1, 1, color)


def arc_ring(r_in, r_out, t0, t1, color):
    steps = max(2, int(abs((t1 - t0) * SWEEP) * 2))
    for i in range(steps + 1):
        deg = START + (t0 + (t1 - t0) * i / steps) * SWEEP
        rad = math.radians(deg)
        for r in range(r_in, r_out + 1):
            pix(int(CX + r * math.cos(rad)), int(CY + r * math.sin(rad)), color)


def tick(t, r1, r2, color, w=1):
    deg = START + t * SWEEP
    rad = math.radians(deg)
    for k in range(w):
        for r in range(r1, r2 + 1):
            pix(int(CX + r * math.cos(rad)), int(CY + r * math.sin(rad)) + k, color)


# ---- 场景：三帧用于对比 ----
def draw_scene(kmh, rpm, gear, fuel, odo, turn, blink, warn, brake):
    d.rectangle([0, 0, W, H], fill=rgb565(C["bg"]))
    # 顶部状态条
    rect(0, 0, W, 20, C["bg"])

    def arrow(cx, cy, left, on):
        col = C["amber"] if on else C["dim"]
        for h in range(8):
            if left:
                rect(cx - 9 + h, cy - h, 1, 2 * h + 1, col)
            else:
                rect(cx + 8 - h, cy - h, 1, 2 * h + 1, col)

    arrow(14, 11, True, turn == 1 and blink)
    arrow(158, 11, False, turn == 2 and blink)
    disc(86, 10, 6, C["red"] if warn else 0x3000)

    # 圆环
    disc(CX, CY, R_IN - 6, C["panel"])
    arc_ring(R_IN, R_OUT, 0.0, 1.0, C["cyan_dim"])
    arc_ring(R_IN, R_OUT, REDLINE / RPM_MAX, 1.0, C["red_dim"])
    for i in range(33):
        t = i / 32.0
        if i % 4 == 0:
            tick(t, R_IN - 8, R_OUT + 2, C["white"], 2)
        else:
            tick(t, R_IN - 3, R_OUT, C["label"], 1)
    for i in range(9):
        t = i / 8.0
        deg = START + t * SWEEP
        rad = math.radians(deg)
        x = int(CX + R_LABEL * math.cos(rad))
        y = int(CY + R_LABEL * math.sin(rad))
        text_c(x, y - 6, str(i), "1206", C["red"] if i >= 7 else C["label"])

    frac = min(max(rpm / RPM_MAX, 0.0), 1.0)
    arc_ring(R_IN, R_OUT, 0.0, frac, C["cyan"])
    if frac > REDLINE / RPM_MAX:
        arc_ring(R_IN, R_OUT, REDLINE / RPM_MAX, frac, C["red"])
    deg = START + frac * SWEEP
    rad = math.radians(deg)
    for k in range(3):
        for r in range(30, R_IN - 3):
            pix(int(CX + r * math.cos(rad)), int(CY + r * math.sin(rad)) + (k - 1), C["magenta"])

    text_c(CX, CY - 30, "%u" % int(kmh + 0.5), "3216", C["white"], 2)
    text_c(CX, CY + 36, "km/h", "1608", C["label"], 1)
    text_c(CX, 181, "RPM %4u" % int(rpm + 0.5), "1206", C["label"], 1)

    # 底部
    rect(0, BOT_Y, W, H - BOT_Y, C["bg"])
    text(20, BOT_Y + 8, str(gear), "3216", C["white"], 2)
    text(24, BOT_Y + 76, "GEAR", "1206", C["label"], 1)
    fx, fy, fw, fh = 92, BOT_Y + 28, 70, 12
    text(fx, BOT_Y + 12, "FUEL", "1206", C["label"], 1)
    rect(fx, fy, fw, fh, C["dim"])
    fill = int(fw * fuel / 100.0)
    if fill > 2:
        rect(fx + 1, fy + 1, fill - 2, fh - 2, C["red"] if fuel < 15 else C["cyan"])
    text(fx, BOT_Y + 48, "ODO %5u" % int(odo), "1608", C["label"], 1)
    text(fx, BOT_Y + 68, "EDC-1", "1206", C["dim"], 1)
    if brake:
        text(20, BOT_Y + 92, "BRAKE", "1608", C["red"], 1)


scenes = [
    (0, 850, 1, 78, 14356, 0, 0, 0, 0),
    (97, 4376, 3, 78, 14356, 1, 1, 0, 0),
    (104, 4814, 3, 77, 14357, 2, 1, 1, 1),
]
tiles = []
for s in scenes:
    draw_scene(*s)
    tiles.append(img.copy())

sheet = Image.new("RGB", (W * SCALE * 3 + 40, H * SCALE + 20), (24, 24, 28))
for i, t in enumerate(tiles):
    sheet.paste(t.resize((W * SCALE, H * SCALE), Image.NEAREST), (10 + i * (W * SCALE + 10), 10))
sheet.save(OUT)
print("saved", OUT, sheet.size)
