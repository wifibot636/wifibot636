# -*- coding: utf-8 -*-
"""EDC 汽车仪表玩具：整体结构图 + 电路系统框图（单张总览）。"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 2600, 1780
BG = (14, 16, 19)
PANEL = (21, 24, 29)
PANEL_LINE = (44, 50, 58)
TXT = (232, 236, 242)
DIM = (150, 158, 170)
ACC = (224, 96, 58)
CYAN = (60, 176, 216)
GRN = (64, 192, 128)
AMB = (224, 160, 48)
PUR = (122, 108, 240)
PNK = (208, 90, 128)
GRY = (144, 152, 166)

FONT_PATHS = [
    r"C:\Windows\Fonts\msyhbd.ttc", r"C:\Windows\Fonts\msyh.ttc",
    r"C:\Windows\Fonts\simhei.ttf", r"C:\Windows\Fonts\consola.ttf",
]
_cache = {}

def f(sz, bold=False):
    key = (sz, bold)
    if key in _cache:
        return _cache[key]
    paths = ([FONT_PATHS[0]] if bold else []) + FONT_PATHS[2:] + [FONT_PATHS[1]]
    for p in paths:
        try:
            ft = ImageFont.truetype(p, sz)
            _cache[key] = ft
            return ft
        except Exception:
            continue
    ft = ImageFont.load_default()
    _cache[key] = ft
    return ft

img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img)

def text(x, y, s, sz=16, color=TXT, bold=False, anchor="la"):
    d.text((x, y), s, font=f(sz, bold), fill=color, anchor=anchor)

def rr(box, r=10, fill=PANEL, outline=PANEL_LINE, w=1):
    d.rounded_rectangle(box, radius=r, fill=fill, outline=outline, width=w)

def dashed_line(pts, color, width=2, dash=9, gap=7):
    import math
    for i in range(len(pts) - 1):
        x1, y1 = pts[i]
        x2, y2 = pts[i + 1]
        L = math.hypot(x2 - x1, y2 - y1)
        if L < 1:
            continue
        dx, dy = (x2 - x1) / L, (y2 - y1) / L
        t = 0.0
        while t < L:
            t2 = min(t + dash, L)
            d.line([(x1 + dx * t, y1 + dy * t), (x1 + dx * t2, y1 + dy * t2)], fill=color, width=width)
            t += dash + gap

def arrow(pts, color=DIM, width=2, dash=False, head=9):
    if dash:
        dashed_line(pts, color, width)
    else:
        d.line(pts, fill=color, width=width, joint="curve")
    x1, y1 = pts[-2]
    x2, y2 = pts[-1]
    import math
    ang = math.atan2(y2 - y1, x2 - x1)
    a1 = ang + math.radians(150)
    a2 = ang - math.radians(150)
    d.polygon([(x2, y2),
               (x2 + head * math.cos(a1), y2 + head * math.sin(a1)),
               (x2 + head * math.cos(a2), y2 + head * math.sin(a2))], fill=color)

def block(x, y, w, h, title, lines, accent, dashed=False, title_sz=20, line_sz=15, lh=23):
    rr((x, y, x + w, y + h), 12, (27, 31, 38) if not dashed else (22, 26, 32),
       (70, 78, 92) if dashed else (52, 60, 70), 1)
    d.rounded_rectangle((x, y, x + 6, y + h), 3, fill=accent)
    text(x + 18, y + 12, title, title_sz, TXT, True)
    yy = y + 12 + title_sz + 8
    for s in lines:
        text(x + 18, yy, s, line_sz, DIM)
        yy += lh
    return (x, y, x + w, y + h)

def dim_h(x1, x2, y, label):
    arrow([(x1, y), (x2, y)], GRY, 2, head=8)
    arrow([(x2, y), (x1, y)], GRY, 2, head=8)
    t = f(18)
    tw = d.textlength(label, font=t)
    d.rectangle((x1 + (x2 - x1) / 2 - tw / 2 - 8, y - 13, x1 + (x2 - x1) / 2 + tw / 2 + 8, y + 13), fill=BG)
    text((x1 + x2) / 2, y, label, 18, DIM, anchor="mm")

def dim_v(x, y1, y2, label):
    arrow([(x, y1), (x, y2)], GRY, 2, head=8)
    arrow([(x, y2), (x, y1)], GRY, 2, head=8)
    t = f(18)
    tw = d.textlength(label, font=t)
    d.rectangle((x - 13, (y1 + y2) / 2 - tw / 2 - 8, x + 13, (y1 + y2) / 2 + tw / 2 + 8), fill=BG)
    d.text((x, (y1 + y2) / 2), label, font=t, fill=DIM, anchor="mm")
    # outer ticks
    d.line([(x - 12, y1), (x + 12, y1)], fill=GRY, width=2)
    d.line([(x - 12, y2), (x + 12, y2)], fill=GRY, width=2)

# ---------------- 标题 ----------------
text(56, 34, "EDC 汽车仪表玩具 · 整体结构与电路总览", 46, TXT, True)
text(58, 96, "STM32F411CEU6 · 1.47\" 320×172 · 结构 v0.6 讨论版（60×40×22，无键帽 + 长柄微动 + 拨杆/拨轮预留）· 2026-11-30",
     21, DIM)
text(W - 56, 44, "FORMAL / VALIDATION 两版本共用引脚", 20, GRY, anchor="ra")
text(W - 56, 74, "结构与电路为规划稿，未打样/未下单", 20, GRY, anchor="ra")

# ================= A 面板：结构 =================
AX, AY, AW, AH = 50, 150, 1210, 1560
rr((AX, AY, AX + AW, AY + AH), 16, (18, 21, 25), (46, 52, 62), 2)
text(AX + 28, AY + 18, "A · 整体结构（半开放甲板 v0.6）", 27, TXT, True)
text(AX + 28, AY + 52, "无键帽：轻触开关直接露头；油门/刹车用长柄微动；拨杆/拨轮按版本选装", 15, DIM)

S = 12
FX = AX + 70
FY = AY + 96
FW, FH = 60 * S, 40 * S
rr((FX, FY, FX + FW, FY + FH), 18, (46, 50, 58), (92, 98, 112), 2)
# 上壳（屏幕区）
rr((FX + 6, FY + 6, FX + FW - 6, FY + 23 * S), 14, (58, 62, 72), (112, 118, 132), 2)
sw, sh = 34.5 * S, 18.5 * S
sx = FX + (FW - sw) / 2
sy = FY + 3.5 * S
rr((sx - 5, sy - 5, sx + sw + 5, sy + sh + 5), 6, (26, 29, 36), (120, 126, 140), 2)
d.rounded_rectangle((sx, sy, sx + sw, sy + sh), radius=3, fill=(4, 6, 10))
cx0 = sx + 10
cy0 = sy + sh / 2
d.arc((cx0, cy0 - 30, cx0 + 60, cy0 + 30), 200, 340, fill=(210, 225, 235), width=3)
text(cx0 + 30, cy0 - 2, "132", 20, (235, 240, 245), True, anchor="mm")
text(cx0 + 30, cy0 + 16, "km/h", 8, DIM, anchor="mm")
gx = sx + sw - 64
d.arc((gx, cy0 - 26, gx + 56, cy0 + 26), 200, 340, fill=(210, 225, 235), width=3)
text(gx + 28, cy0 - 2, "4", 22, TXT, True, anchor="mm")
text(gx + 28, cy0 + 16, "GEAR", 7, DIM, anchor="mm")

# 开放甲板（PCB 外露）
DX0, DY0 = FX + 10, FY + 23 * S + 6
DX1, DY1 = FX + FW - 10, FY + FH - 10
d.rounded_rectangle((DX0, DY0, DX1, DY1), radius=6, fill=(22, 44, 32), outline=(64, 150, 104), width=2)
for i in range(16):
    x = DX0 + 14 + i * (DX1 - DX0 - 28) // 16
    d.line([(x, DY0 + 8), (x + 7, DY1 - 8)], fill=(30, 60, 42), width=2)
for i in range(26):
    x = DX0 + 10 + (i * 37) % (DX1 - DX0 - 20)
    y = DY0 + 8 + ((i * 53) % (DY1 - DY0 - 16))
    d.rectangle((x, y, x + 8, y + 5), fill=(52, 96, 68))
# 1.5mm 凸边
d.rounded_rectangle((DX0 - 4, DY0 - 4, DX1 + 4, DY1 + 4), radius=8, outline=(150, 156, 168), width=2)

# 无帽轻触（3 个，直接露头）
tact = 5.1 * S
tow = FY + 31 * S
for i, tag in enumerate(["左转", "右转", "点火"]):
    bx = FX + (28 + i * 6.5) * S
    d.rectangle((bx - tact / 2, tow - tact / 2, bx + tact / 2, tow + tact / 2), fill=(96, 102, 116), outline=(178, 184, 198), width=2)
    d.ellipse((bx - 3, tow - 3, bx + 3, tow + 3), fill=(152, 158, 172))
    text(bx, tow + tact / 2 + 9, tag, 10, DIM, anchor="ma")

# 长柄微动（油门/刹车，3 脚 SPST-NO，柄朝上）
for i, tag in enumerate(["油门", "刹车"]):
    mx = FX + (10 + i * 9) * S
    my0 = FY + 29 * S
    d.rounded_rectangle((mx - 3 * S, my0, mx + 3 * S, my0 + 6.0 * S), radius=4, fill=(28, 30, 36), outline=(150, 156, 170), width=2)
    lx = mx - 3.6 * S
    ly = my0 - 2.2 * S
    d.line([(mx, my0 + 5 * S), (lx, ly)], fill=(56, 58, 68), width=9)
    d.line([(mx, my0 + 5 * S), (lx, ly)], fill=(122, 126, 138), width=3)
    d.ellipse((lx - 5, ly - 5, lx + 5, ly + 5), fill=(190, 70, 52))
    text(mx - 2, my0 + 7.6 * S, tag, 11, DIM, anchor="ma")

# 转向拨杆（V2 选装，虚线示意）
tx = FX + 47 * S
ty = FY + 32 * S
d.ellipse((tx - 13, ty - 13, tx + 13, ty + 13), outline=(150, 156, 168), width=2)
d.line([(tx, ty), (tx, ty - 36)], fill=(150, 156, 168), width=4)
d.ellipse((tx - 9, ty - 48, tx + 9, ty - 30), outline=(200, 170, 60), width=2)
text(tx, ty + 26, "拨杆 V2", 10, GRY, anchor="ma")

# 拨轮编码器（侧置，14.5mm）
ex = FX + FW - 26
ey0, ey1 = FY + 26 * S, FY + 35 * S
d.rounded_rectangle((ex - 12, ey0, ex + 12, ey1), radius=8, fill=(64, 68, 80), outline=(172, 178, 192), width=2)
for i in range(7):
    yy = ey0 + 6 + i * (ey1 - ey0 - 12) // 6
    d.line([(ex - 8, yy), (ex + 8, yy)], fill=(122, 128, 142), width=2)
text(ex - 42, ey1 + 10, "拨轮 V3", 10, GRY, anchor="la")

dim_h(FX, FX + FW, FY - 8, "60.0 mm")
dim_v(FX - 34, FY, FY + FH, "40")
text(FX + FW - 160, FY + FH + 26, "前视（12 px/mm）", 13, GRY)

# 右侧说明
cx = FX + FW + 26
notes = [
    ("半开放甲板 + 无键帽", GRN),
    ("· 上壳只包屏幕 + 电池仓", TXT),
    ("· 按键区开放，PCB 当甲板", TXT),
    ("· 3 个 5.1mm 轻触露头", TXT),
    ("· 1.5mm 凸边，SMT 贴背面", TXT),
    ("", TXT),
    ("油门 / 刹车：长柄微动", AMB),
    ("· 3 脚 SPST-NO，柄朝上", TXT),
    ("· 原视频同款，行程 2~3mm", TXT),
    ("· PB10 油门 / PB14 刹车", TXT),
    ("· 寿命 ≥10 万次，可换 D2FC", DIM),
    ("", TXT),
    ("转向拨杆 V2 / 拨轮 V3", PUR),
    ("· MT-0-123 / SIQ 拨轮", TXT),
    ("· 共用 PCB 预留，V1 不贴", TXT),
    ("· 赛车 1 格 = 12° 直映射", DIM),
]
yy = FY + 2
for s_, c_ in notes:
    text(cx, yy, s_, 12 if s_ else 6, c_, bold=(c_ in (GRN, AMB, PUR)))
    yy += 22 if s_ else 6

# 侧视剖面（22mm）
SY = FY + FH + 104
rr((FX, SY, FX + FW, SY + 22 * S), 14, (40, 44, 52), (84, 90, 104), 2)
layers = [("前壳 1.5（仅屏区）", 1.5, (70, 76, 90)), ("屏 2.5", 2.5, (30, 44, 62)),
          ("PCB 1.6", 1.6, (40, 76, 58)), ("电池 9.0", 9.0, (56, 84, 52)),
          ("后壳 1.5", 1.5, (70, 76, 90)), ("喇叭腔 5.9", 5.9, (48, 52, 62))]
y = SY
for name, mm, c in layers:
    hh = mm * S
    d.rectangle((FX + 2, y, FX + FW - 2, y + hh), fill=c)
    d.line([(FX, y), (FX + FW, y)], fill=(120, 126, 140), width=1)
    y += hh
ly = SY - 4
for name, mm, c in layers:
    d.rectangle((FX + FW + 24, ly, FX + FW + 38, ly + 12), fill=c, outline=(120, 126, 140))
    text(FX + FW + 48, ly - 3, name, 14, DIM)
    ly += 25
dim_v(FX - 34, SY, SY + 22 * S, "22")
text(FX + 120, SY + 22 * S + 10, "侧视剖面（前壳只在屏幕区，按键区开放 → PCB 外露）", 14, GRY)

# 三版本控制方案
TL = SY + 22 * S + 46
text(FX, TL, "三版本控制方案（共用同一块 PCB，固件配置区分）", 18, TXT, True)
cols = [
    ("V1 · EDC 自动挡", GRN, ["3 无帽轻触：左转/右转/点火", "2 长柄微动：油门/刹车", "自动换挡 + 发动机声浪"]),
    ("V2 · EDC 手动挡", AMB, ["V1 + MT-0-123 转向拨杆", "左右转按键改由拨杆承担", "手动挡拨片或按键"]),
    ("V3 · 赛车游戏", PUR, ["V2 基础 + 拨轮编码器", "拨轮当方向盘（1 格 12°）", "MAX98357A 声浪 + 竞速 HUD"]),
]
for i, (title, c, lines) in enumerate(cols):
    bx = FX + i * 300
    d.rounded_rectangle((bx, TL + 30, bx + 284, TL + 150), radius=8, fill=(26, 30, 36), outline=(56, 62, 72), width=1)
    d.rounded_rectangle((bx, TL + 30, bx + 5, TL + 150), radius=2, fill=c)
    text(bx + 16, TL + 40, title, 15, c, True)
    for j, s_ in enumerate(lines):
        text(bx + 16, TL + 64 + j * 24, "· " + s_, 13, DIM)

# 关键件
PL = TL + 176
text(FX, PL, "关键件 / 开孔", 18, TXT, True)
items_l = ["上壳 1.5mm（只包屏幕 + 电池）", "PCB 55×35×1.6 双层（嘉立创 SMT）",
           "3 × 5.1mm 轻触（无帽，直接露头）", "2 × 长柄微动（油门 / 刹车）"]
items_r = ["后壳 1.5mm + Ø20 喇叭腔 / 孔阵", "电池 903040 1000mAh 9×30×40",
           "USB-C 侧置 / 电源开关 / SWD pogo", "MT-0-123 拨杆 / SIQ 拨轮（按版本）"]
for i, s_ in enumerate(items_l):
    text(FX, PL + 30 + i * 25, "· " + s_, 14, DIM)
for i, s_ in enumerate(items_r):
    text(FX + 560, PL + 30 + i * 25, "· " + s_, 14, DIM)
text(FX, PL + 140, "注：v0.6 讨论稿（无键帽 + 长柄微动；22mm 为 20mm 喇叭留腔）；尺寸待卡尺实测。", 14, GRY)

# ================= B 面板：电路 =================
BX, BY, BW, BH = 1290, 150, 1260, 1560
rr((BX, BY, BX + BW, BY + BH), 16, (18, 21, 25), (46, 52, 62), 2)
text(BX + 28, BY + 18, "B · 电路系统框图", 27, TXT, True)
text(BX + 28, BY + 54, "正式版 PCB v1 规划 · 引脚以 pinmap v0.2 为准", 18, DIM)

MCU = (1740, 760, 2060, 980)  # x1,y1,x2,y2
# 先画外设块
display_box = block(BX + 30, BY + 110, 320, 150, "1.47\" ST7789 320×172", [
    "SPI3 · 24 Mbit/s", "PB3 SCK / PB5 MOSI", "PA15 CS / PB4 DC", "PB6 RST / PB7 BL"], CYAN, title_sz=18)
usb_box = block(BX + 790, BY + 110, 320, 160, "USB-C 16P（侧置）", [
    "PA11 DM / PA12 DP", "CC1/CC2 5.1k 下拉", "DFU 固件升级", "CDC 串口日志"], PUR)
swd_box = block(BX + 430, BY + 110, 300, 110, "SWD 5pin pogo", [
    "PA13 SWDIO / PA14 SWCLK", "NRST / 3V3 / GND"], GRY)


# 电源链
px, pw = BX + 30, 300
py = BY + 280
chain = [("USB-C VBUS 5V", 58), ("SS14 肖特基", 62), ("TP4056 500mA 充电", 74),
         ("903040 1000mAh 电池", 92), ("AO3401 理想二极管", 74), ("ME6211 3.3V 500mA", 78)]
pboxes = []
for name, hh in chain:
    b = block(px, py, pw, hh, name, [], AMB, title_sz=17)
    pboxes.append(b)
    py += hh + 20
# 链内箭头
for i in range(len(pboxes) - 1):
    a = pboxes[i]
    b = pboxes[i + 1]
    arrow([((a[0] + a[2]) / 2, a[3] + 2), ((b[0] + b[2]) / 2, b[1] - 2)], AMB, 2, head=8)
text(px + 10, py + 6, "→ 3V3 供 MCU / 屏 / 按键 / RGB", 16, AMB)
text(px + 10, py + 32, "BAT_SENSE PA3（100k/100k 分压）", 16, DIM)
text(px + 10, py + 56, "NTC 10k 贴电池 · 充电温度保护", 16, DIM)

# 按键块
btn_box = block(BX + 30, BY + 1000, 330, 230, "5 键 + 模式 / 拨杆（V1/V2）", [
    "左转 PB2   右转 PB1", "油门 PB10  刹车 PB14", "点火 PC13  模式 PA8（可选）",
    "V2 拨杆 MT-0-123 替代左/右转（DNP 二选一）"], GRN, title_sz=18)
# 编码器 DNP
enc_box = block(BX + 410, BY + 1000, 300, 170, "拨轮编码器（V3 预留）", [
    "SIQ-02FVS3-360 · 14.5mm 拨轮", "A PA6 / B PA7 正交（24°/格）", "按下 PB0 · 焊位预留，V1/V2 不贴"], GRY, dashed=True)

# 音频块
audio_box = block(BX + 790, BY + 780, 380, 220, "MAX98357A（I2S2）", [
    "PB13 BCLK / PB12 LRCK", "PB15 DIN · GAIN 9dB", "SD → 3V3（使能）", "20mm 4Ω 喇叭 OUT±"], ACC)
# RGB 块
rgb_box = block(BX + 790, BY + 430, 380, 150, "RGB 状态灯（共阳）", [
    "PA0 R / PA1 G / PA2 B", "串 330Ω~1k，低电平点亮", "待机蓝 / 行车绿 / 刹车红"], PNK)

# MCU 主块（最后画，压住连线）
rr(MCU, 16, (34, 38, 46), ACC, 2)
d.rounded_rectangle((MCU[0], MCU[1], MCU[2], MCU[1] + 8), 4, fill=ACC)
text((MCU[0] + MCU[2]) / 2, MCU[1] + 30, "STM32F411CEU6", 25, TXT, True, anchor="ma")
text((MCU[0] + MCU[2]) / 2, MCU[1] + 64, "UFQFPN48 · 96MHz", 17, DIM, anchor="ma")
text((MCU[0] + MCU[2]) / 2, MCU[1] + 88, "512KB Flash / 128KB RAM", 17, DIM, anchor="ma")
text((MCU[0] + MCU[2]) / 2, MCU[1] + 112, "BOARD_FORMAL / BOARD_VALIDATION", 15, GRY, anchor="ma")

# ---- 连线 ----
# 显示
arrow([(display_box[2] + 2, 300), (1700, 300), (1700, 800), (MCU[0] - 2, 800)], CYAN, 2, head=8)
text(1708, 520, "SPI3 24Mbit", 15, CYAN)
# USB
arrow([(MCU[2] + 2, 800), (2068, 800), (2068, 340), (usb_box[0] - 2, 340)], PUR, 2, head=8)
text(2010, 232, "USB FS", 15, PUR)
# SWD
arrow([(1870, swd_box[3] + 2), (1870, MCU[1] - 2)], GRY, 2, head=8)
text(1880, 540, "SWD 调试", 15, GRY)
# I2C1 预留单独注在面板底部
# 电源 3V3
arrow([(pboxes[-1][2] + 2, (pboxes[-1][1] + pboxes[-1][3]) / 2), (1650, (pboxes[-1][1] + pboxes[-1][3]) / 2),
       (1650, 860), (MCU[0] - 2, 860)], AMB, 2, head=8)
text(1666, 902, "3V3", 15, AMB)
# 电池 → 功放 VIN
arrow([(pboxes[3][2] + 2, (pboxes[3][1] + pboxes[3][3]) / 2), (1660, (pboxes[3][1] + pboxes[3][3]) / 2),
       (1660, 1080), (audio_box[0] - 2, 1080)], AMB, 2, head=8)
text(1780, 1062, "VBAT 3.0~4.2V → 功放 VIN", 15, AMB)
# 按键
arrow([(btn_box[2] + 2, 1180), (1696, 1180), (1696, 940), (MCU[0] - 2, 940)], GRN, 2, head=8)
text(1610, 922, "GPIO 输入", 15, GRN)
# 编码器（虚线）
arrow([((enc_box[0] + enc_box[2]) / 2, enc_box[1] - 2), ((enc_box[0] + enc_box[2]) / 2, MCU[3] + 2)], GRY, 2, dash=True, head=8)
text((enc_box[0] + enc_box[2]) / 2 + 8, 1000, "PA6/PA7/PB0", 15, GRY)
# 音频
arrow([(MCU[2] + 2, 920), (2082, 920), (2082, 880), (audio_box[0] - 2, 880)], ACC, 2, head=8)
text(2060, 900, "I2S2", 15, ACC)
# RGB
arrow([(1990, MCU[1] - 2), (1990, 700), (2074, 700), (2074, 680), (rgb_box[0] - 2, 680)], PNK, 2, head=8)
text(2080, 664, "RGB", 15, PNK)
# 图例/说明
lgx, lgy = BX + 30, BY + 1300
d.line([(lgx, lgy), (lgx + 60, lgy)], fill=DIM, width=2)
text(lgx + 70, lgy - 10, "板内连接（实线）", 15, DIM)
dashed_line([(lgx + 260, lgy), (lgx + 320, lgy)], DIM, 2)
text(lgx + 330, lgy - 10, "可选 / 预留（虚线）", 15, DIM)
text(lgx, lgy + 40, "验证板 = 现成 F411 开发板 + 杜邦线，引脚映射与本图一致（BOARD_VALIDATION）；正式版 = 定制 2 层 PCB（BOARD_FORMAL）。", 16, GRY)
text(lgx, lgy + 68, "音频器件已购：MAX98357A + 20mm 4Ω 喇叭；USB-C 走 STM32 内置 DFU 升级，SWD 5pin 用于调试。", 16, GRY)
text(lgx, lgy + 96, "电流预算：屏 ~25mA、MCU ~35mA、功放（中音）~120mA、RGB ~6mA；1000mAh 续航约 3~4h。", 16, GRY)
text(lgx, lgy + 124, "I2C1 PB8/PB9 预留（AS5600 磁编码器备选）；UART1 PA9/PA10 测试点。", 16, GRY)

# 底部页脚
text(56, H - 34, "文件：docs/pinmap.md（引脚唯一事实源）· docs/interface-mech-hw.md（结构契约）· BOM-v0.3.md", 15, GRY)
text(W - 56, H - 34, "EDC Project · 结构与电路总览 v1", 15, GRY, anchor="ra")

out = r"E:\6_harness\car-edc\f4-preview\product\render_system_overview.png"
img.save(out)
print("saved", out, img.size)
