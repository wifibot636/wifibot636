# -*- coding: utf-8 -*-
"""按 rs_dash.c 的新几何 1:1 复算 RS 皮肤（320x172），2 帧拼图，供上板前检查版式。"""
import os, re
from PIL import Image, ImageDraw

D = r"E:\6_harness\car-edc\f4_vcp_dash\Components\Devices\SPI_LCD\lcd_font.c"
src = open(D, encoding="utf-8", errors="ignore").read()

def load(arr, per):
    m = re.search(r"%s\[.*?\]\[%d\]\s*=\s*\{(.*?)\n\};" % (arr, per), src, re.S)
    vals = [int(v, 16) for v in re.findall(r"0[xX][0-9a-fA-F]+", m.group(1))]
    return [vals[i*per:(i+1)*per] for i in range(len(vals)//per)]

FONTS = {
    "1206": (6, 12, load("ascii_1206", 12)),
    "1608": (8, 16, load("ascii_1608", 16)),
    "2412": (12, 24, load("ascii_2412", 48)),
    "3216": (16, 32, load("ascii_3216", 64)),
}
WHITE, RED, BLACK, DIM, DIM2, REDDIM, AMBER, GREEN = (0xFFFF, 0xF800, 0, 0x2104, 0x2945, 0x4000, 0xFD20, 0x07E0)

img = Image.new("RGB", (320*2+16, 172), (0, 0, 0))
d = ImageDraw.Draw(img)

def rgb(c):
    return (((c >> 11) & 31) * 255 // 31, ((c >> 5) & 63) * 255 // 63, (c & 31) * 255 // 31)

def put(x, y, c, ox=0):
    if 0 <= x < 320 and 0 <= y < 172:
        d.point((ox+x, y), rgb(c))

def rect(x, y, w, h, c, ox=0):
    if w > 0 and h > 0:
        d.rectangle([ox+x, y, ox+x+w-1, y+h-1], fill=rgb(c))

def ch(x, y, c, font, fg, sc=1, ox=0):
    fw, fh, data = FONTS[font]
    if c < ' ' or c > '~': c = ' '
    b = data[ord(c)-32]
    bpr = (fw+7)//8
    for row in range(fh):
        for bi in range(bpr):
            v = b[row*bpr+bi]
            for bit in range(8):
                if bi*8+bit >= fw: break
                if v & 1:
                    for sy in range(sc):
                        for sx in range(sc):
                            put(x+(bi*8+bit)*sc+sx, y+row*sc+sy, fg, ox)
                v >>= 1

def text(x, y, s, font, fg, ox=0):
    for c in s:
        ch(x, y, c, font, fg, 1, ox)
        x += FONTS[font][0]

def text2(cx, cy, s, font, fg, sc, ox=0):
    fw, fh = FONTS[font][0], FONTS[font][1]
    x = cx - len(s)*fw*sc//2
    y = cy - fh*sc//2
    for c in s:
        ch(x, y, c, font, fg, sc, ox)
        x += fw*sc

LEG_X, BEND_Y, END_X, BOT_Y, TUBE, CORE, RED_X = 88, 60, 296, 140, 16, 8, 208

def frame(kmh, rpm, gear, turn, warn, brake, odo, ox):
    def px_x(r):
        if r < 4000: return LEG_X
        return LEG_X + (min(r, 8000)-4000)*(END_X-LEG_X)//4000
    def px_y(r):
        if r > 4000: return BEND_Y
        return BOT_Y - int(r)*(BOT_Y-BEND_Y)//4000
    rect(LEG_X-TUBE//2, BEND_Y, TUBE, BOT_Y-BEND_Y+1, WHITE, ox)
    rect(LEG_X-CORE//2, BEND_Y, CORE, BOT_Y-BEND_Y+1, BLACK, ox)
    rect(LEG_X-TUBE//2, BEND_Y-TUBE//2, END_X-LEG_X+TUBE, TUBE, WHITE, ox)
    rect(LEG_X-CORE//2, BEND_Y-CORE//2, END_X-LEG_X+CORE, CORE, BLACK, ox)
    rect(RED_X, BEND_Y-TUBE//2, END_X-RED_X+TUBE, TUBE, RED, ox)
    rect(RED_X, BEND_Y-CORE//2, END_X-RED_X+CORE, CORE, BLACK, ox)
    for i in range(4):
        text(LEG_X-22, px_y(i*1000)-8, str(i), "1608", WHITE, ox)
    for i in range(4, 9):
        text(px_x(i*1000)-4, BEND_Y-26, str(i), "1608", RED if i*1000 >= 6300 else WHITE, ox)
    text(6, 2, "RS", "1608", WHITE, ox)
    rect(6, 18, 20, 2, RED, ox)
    text(100, 2, "<", "1608", DIM2 if turn != 1 else AMBER, ox)
    text(124, 2, ">", "1608", DIM2 if turn != 2 else AMBER, ox)
    if warn:
        d.ellipse([ox+302, 4, ox+314, 16], fill=rgb(RED))
        rect(ox+307, 7, 2, 4, WHITE)
    else:
        d.ellipse([ox+302, 4, ox+314, 16], outline=rgb(DIM2))
    for i in range(7):
        on = rpm >= [3600, 4000, 4400, 4800, 5200, 5600, 6000][i]
        rect(150+i*18, 8, 12, 8, (GREEN if i < 4 else AMBER if i < 6 else RED) if on else DIM, ox)
    text(164, 142, "km/h", "1206", DIM2, ox)
    text(252, 132, "GEAR", "1206", DIM2, ox)
    text(20, 24, "RS MODE", "1206", DIM2, ox)
    text(58, 142, "OFF", "1206", DIM2, ox)
    text(92, 142, "ODO %5d" % odo, "1206", DIM2, ox)
    text2(176, 106, str(kmh), "3216", WHITE, 2, ox)
    text2(274, 100, str(gear), "2412", WHITE, 2, ox)
    x, y = px_x(rpm), px_y(rpm)
    if rpm < 4000:
        rect(LEG_X-8, y-1, 16, 3, RED, ox)
        rect(LEG_X-7, y, 14, 1, WHITE, ox)
    else:
        rect(x-1, BEND_Y-8, 3, 16, RED, ox)
        rect(x, BEND_Y-7, 1, 14, WHITE, ox)
    if brake:
        text(20, 120, "BRAKE", "1206", RED, ox)

frame(60, 2200, 3, 0, 0, 0, 14356, 0)
frame(180, 6500, 5, 1, 1, 1, 14362, 336)

out = img.resize((img.width*3, img.height*3), Image.NEAREST)
out.save(r"E:\6_harness\car-edc\f4-preview\f4-rs-mock2.png")
print("saved", out.size)
