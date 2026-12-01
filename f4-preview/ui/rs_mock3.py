# -*- coding: utf-8 -*-
"""RS v3 mock：45° 斜边转速带（贴近奥迪 RS 原版）。渲染 2 帧 320x172。"""
import os, re
from PIL import Image, ImageDraw

OUTDIR = os.path.dirname(os.path.abspath(__file__))
FONT_C = r"E:\6_harness\car-edc\f4_vcp_dash\Components\Devices\SPI_LCD\lcd_font.c"
SRC = open(FONT_C, "r", encoding="utf-8", errors="ignore").read()

def load(name):
    m = re.search(name + r"\[\]\[[0-9]+\]\s*=\s*\{(.*?)\};", SRC, re.S)
    body = m.group(1)
    body = re.sub(r"/\*.*?\*/", "", body, flags=re.S)
    body = re.sub(r"//.*", "", body)
    vals = [int(x, 16) for x in re.findall(r"0x([0-9a-fA-F]{2})", body)]
    return vals

F = {
    "1206": (6, 12, 12, load("ascii_1206")),
    "1608": (8, 16, 16, load("ascii_1608")),
    "2412": (12, 24, 48, load("ascii_2412")),
    "3216": (16, 32, 64, load("ascii_3216")),
}

img = Image.new("RGB", (320, 172), (0, 0, 0))
dr = ImageDraw.Draw(img)

WHITE = (255, 255, 255)
GRAY = (170, 170, 170)
DIM = (70, 70, 70)
RED = (255, 24, 24)
AMBER = (255, 190, 40)
GREEN = (0, 220, 60)

def text(x, y, s, fkey, col=WHITE, scale=1):
    w, h, nb, data = F[fkey]
    nbc = (w + 7) // 8
    for ch in s:
        c = ord(ch)
        if c < 32 or c > 127:
            c = 32
        idx = (c - 32) * nb
        if idx + nb > len(data):
            continue
        for r in range(h):
            for bc in range(nbc):
                row = data[idx + r * nbc + bc]
                for b in range(8):
                    bit = bc * 8 + b
                    if bit >= w:
                        continue
                    if (row >> b) & 1:
                        if scale == 1:
                            dr.point((x + bit, y + r), col)
                        else:
                            dr.rectangle([x + bit * scale, y + r * scale,
                                          x + bit * scale + scale - 1,
                                          y + r * scale + scale - 1], col)
        x += w * scale

def text_center(cx, y, s, fkey, col=WHITE, scale=1):
    w = F[fkey][0] * len(s) * scale
    text(cx - w // 2, y, s, fkey, col, scale)

def disc(cx, cy, r, col):
    dr.ellipse([cx - r, cy - r, cx + r, cy + r], col)

# ---- 路径：A -> B 45° -> C 斜角 -> D 水平
A = (52, 140); B = (116, 76); C = (136, 60); D = (296, 60)
def seglen(p, q):
    return ((p[0]-q[0])**2 + (p[1]-q[1])**2) ** 0.5
L_AB = seglen(A, B); L_BC = seglen(B, C); L_CD = seglen(C, D)
L = L_AB + L_BC + L_CD

def path(s):
    if s <= L_AB:
        t = s / L_AB
        return (A[0] + (B[0]-A[0]) * t, A[1] + (B[1]-A[1]) * t)
    s -= L_AB
    if s <= L_BC:
        t = s / L_BC
        return (B[0] + (C[0]-B[0]) * t, B[1] + (C[1]-B[1]) * t)
    s -= L_BC
    t = min(s / L_CD, 1.0)
    return (C[0] + (D[0]-C[0]) * t, C[1] + (D[1]-C[1]) * t)

def rpm_pt(rpm):
    return path(min(max(rpm / 8000.0, 0.0), 1.0) * L)

def dir_at(rpm):
    x0, y0 = rpm_pt(max(rpm - 50, 0)); x1, y1 = rpm_pt(min(rpm + 50, 8000))
    return (x1 - x0, y1 - y0)

N = 400
def tube():
    pts = [path(i / (N - 1) * L) for i in range(N)]
    # 第一遍：外轮廓
    for i, (x, y) in enumerate(pts):
        rpm = i / (N - 1) * 8000
        disc(x, y, 9, RED if rpm >= 6300 else WHITE)
    disc(A[0], A[1] + 2, 9, WHITE)
    # 第二遍：内芯挖空
    for i, (x, y) in enumerate(pts):
        rpm = i / (N - 1) * 8000
        disc(x, y, 7, (70, 0, 0) if rpm >= 6300 else (0, 0, 0))
    disc(A[0], A[1] + 2, 7, (0, 0, 0))

tube()

# 数字
for i in range(9):
    rpm = i * 1000
    x, y = rpm_pt(rpm)
    s = str(i)
    if i <= 3:
        text(x - 26, y - 8, s, "1608", RED if i >= 7 else WHITE)
    else:
        text(x - 4, y - 26, s, "1608", RED if i >= 7 else WHITE)

# 指针（跨管身）
rpm = 6500
x, y = rpm_pt(rpm)
dx, dy = dir_at(rpm)
n = (dx * dx + dy * dy) ** 0.5
px, py = -dy / n, dx / n
for k in range(-9, 10):
    c = RED if rpm < 6300 else WHITE
    dr.point((x + px * k, y + py * k), c)
for k in range(-7, 8):
    c = WHITE if rpm < 6300 else RED
    dr.point((x + px * k, y + py * k), c)
disc(x, y, 2, WHITE)

# 顶部：RS 徽标 / 转向 / 换挡灯 / 警告
text(4, 2, "RS", "1608", WHITE)
dr.rectangle([6, 18, 25, 19], RED)
text(100, 4, "<", "1608", AMBER)
text(124, 4, ">", "1608", DIM)
text(20, 24, "RS MODE", "1206", DIM)
thr = [3600, 4000, 4400, 4800, 5200, 5600, 6000]
for i, t in enumerate(thr):
    x = 168 + i * 17
    col = WHITE
    if rpm >= t:
        col = GREEN if i < 4 else (AMBER if i < 5 else RED)
    else:
        col = (40, 40, 40)
    dr.rectangle([x, 4, x + 12, 11], col)
disc(308, 10, 6, RED)
text(306, 6, "!", "1206", WHITE)

# 车速 / 挡位
text_center(196, 72, "180", "3216", WHITE, 2)
text_center(196, 146, "km/h", "1206", GRAY)
text_center(272, 84, "5", "2412", WHITE, 2)
text_center(272, 138, "GEAR", "1206", GRAY)
text(30, 146, "OFF", "1206", GRAY)
text(96, 158, "ODO 14362", "1206", GRAY)
text(8, 118, "BRAKE", "1206", RED)

out = os.path.join(OUTDIR, "f4-rs-mock3.png")
img.resize((320 * 3, 172 * 3), Image.NEAREST).save(out)
print("saved", out)
