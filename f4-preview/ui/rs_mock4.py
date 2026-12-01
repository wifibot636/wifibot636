# -*- coding: utf-8 -*-
"""RS v2.4 mock：填充式转速带 + 左侧竖排换挡灯 + 紧凑布局。"""
import os, re
from PIL import Image, ImageDraw

OUT = r"E:\6_harness\car-edc\f4-preview"
FONT_C = r"E:\6_harness\car-edc\f4_vcp_dash\Components\Devices\SPI_LCD\lcd_font.c"
SRC = open(FONT_C, "r", encoding="utf-8", errors="ignore").read()

def load(name):
    m = re.search(name + r"\[\]\[[0-9]+\]\s*=\s*\{(.*?)\};", SRC, re.S)
    body = re.sub(r"/\*.*?\*/", "", m.group(1), flags=re.S)
    body = re.sub(r"//.*", "", body)
    return [int(x, 16) for x in re.findall(r"0x([0-9a-fA-F]{2})", body)]

F = {
    "1206": (6, 12, 12, load("ascii_1206")),
    "1608": (8, 16, 16, load("ascii_1608")),
    "2412": (12, 24, 48, load("ascii_2412")),
    "3216": (16, 32, 64, load("ascii_3216")),
}

img = Image.new("RGB", (320, 172), (0, 0, 0))
dr = ImageDraw.Draw(img)
WHITE = (255, 255, 255); GRAY = (150, 150, 150); DIM = (60, 60, 60)
RED = (255, 24, 24); DARKRED = (90, 0, 0); AMBER = (255, 190, 40); GREEN = (0, 220, 60)

def text(x, y, s, fkey, col=WHITE, scale=1):
    w, h, nb, data = F[fkey]; nbc = (w + 7) // 8
    for ch in s:
        c = ord(ch)
        if c < 32 or c > 127: c = 32
        idx = (c - 32) * nb
        for r in range(h):
            for bc in range(nbc):
                row = data[idx + r * nbc + bc]
                for b in range(8):
                    bit = bc * 8 + b
                    if bit >= w: continue
                    if (row >> b) & 1:
                        if scale == 1:
                            dr.point((x + bit, y + r), col)
                        else:
                            dr.rectangle([x + bit * scale, y + r * scale,
                                          x + bit * scale + scale - 1,
                                          y + r * scale + scale - 1], col)
        x += w * scale

def tcenter(cx, y, s, fkey, col=WHITE, scale=1):
    text(cx - F[fkey][0] * len(s) * scale // 2, y, s, fkey, col, scale)

def disc(cx, cy, r, col):
    dr.ellipse([cx - r, cy - r, cx + r, cy + r], col)

# 路径
A = (48, 130); B = (104, 74); C = (120, 60); D = (272, 60)
def sl(p, q): return ((p[0]-q[0])**2 + (p[1]-q[1])**2) ** 0.5
L_AB = sl(A, B); L_BC = sl(B, C); L_CD = sl(C, D); L = L_AB + L_BC + L_CD
def path(s):
    if s <= L_AB:
        t = s / L_AB; return (A[0] + (B[0]-A[0])*t, A[1] + (B[1]-A[1])*t)
    s -= L_AB
    if s <= L_BC:
        t = s / L_BC; return (B[0] + (C[0]-B[0])*t, B[1] + (C[1]-B[1])*t)
    s -= L_BC
    t = min(s / L_CD, 1.0); return (C[0] + (D[0]-C[0])*t, C[1])
def rp(rpm): return path(min(max(rpm / 8000.0, 0.0), 1.0) * L)

RPM = 6500
N = 500
pts = [path(i / (N - 1) * L) for i in range(N)]
# 外轮廓
for i, (x, y) in enumerate(pts):
    rpm = i / (N - 1) * 8000
    disc(x, y, 9, RED if rpm >= 6300 else WHITE)
# 内芯：填充到 RPM，其余挖空
for i, (x, y) in enumerate(pts):
    rpm = i / (N - 1) * 8000
    if rpm <= RPM:
        disc(x, y, 7, RED if rpm >= 6300 else (189, 195, 189))
    else:
        disc(x, y, 7, DARKRED if rpm >= 6300 else (0, 0, 0))

# 数字
for i in range(1, 9):
    x, y = rp(i * 1000)
    if i <= 3:
        text(x - 24, y - 12, str(i), "1608", WHITE)
    else:
        text(x - 5, y - 28, str(i), "1608", RED if i >= 7 else WHITE)

# 顶部：徽标 / 转向 / 警告
text(4, 2, "RS", "1608", WHITE)
dr.rectangle([6, 18, 25, 19], RED)
text(100, 4, "<", "1608", AMBER)
text(124, 4, ">", "1608", DIM)
text(20, 24, "RS MODE", "1206", DIM)
disc(308, 10, 6, (40, 40, 40))
disc(308, 10, 5, (0, 0, 0))

# 左侧竖排换挡灯
thr = [3600, 4000, 4400, 4800, 5200, 5600, 6000]
for i, t in enumerate(thr):
    y = 40 + i * 13
    if RPM >= t:
        col = GREEN if i < 4 else (AMBER if i == 4 else RED)
    else:
        col = (35, 35, 35)
    dr.rectangle([15, y, 23, y + 8], col)

# 车速 / 挡位
tcenter(176, 74, "158", "3216", WHITE, 2)
tcenter(176, 142, "km/h", "1206", GRAY)
tcenter(290, 84, "5", "2412", WHITE, 2)
tcenter(290, 138, "GEAR", "1206", GRAY)
text(24, 138, "OFF", "1206", GRAY)
text(102, 158, "ODO 14362", "1206", GRAY)

out = os.path.join(OUT, "f4-rs-mock4.png")
img.resize((320 * 3, 172 * 3), Image.NEAREST).save(out)
print("saved", out)
