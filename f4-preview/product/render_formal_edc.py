# -*- coding: utf-8 -*-
"""正式版 EDC 效果图 v2：60×40×18mm，含 1 元硬币比例参考。"""
import os
import math as _m
from PIL import Image, ImageDraw, ImageFilter, ImageFont

BASE = r"E:\6_harness\car-edc\f4-preview"
OUT = os.path.join(BASE, "render_formal_edc_v1.png")
S = 18.0

W, H = 2200, 1560
BG_TOP = (14, 15, 19)
BG_BOT = (26, 28, 34)
FONT = r"C:\Windows\Fonts\msyh.ttc"
FONT_B = r"C:\Windows\Fonts\msyhbd.ttc"


def font(size, bold=False):
    p = FONT_B if bold and os.path.exists(FONT_B) else FONT
    return ImageFont.truetype(p, size)


def vgrad(w, h, c1, c2):
    img = Image.new("RGB", (1, h))
    px = img.load()
    for y in range(h):
        t = y / max(h - 1, 1)
        px[0, y] = tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3))
    return img.resize((w, h))


def paste_rrect(base, box, rad, c1, c2, outline=None, ow=2):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    grad = vgrad(w, h, c1, c2)
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, w - 1, h - 1], radius=rad, fill=255)
    base.paste(grad, (x0, y0), mask)
    if outline:
        ImageDraw.Draw(base).rounded_rectangle([x0, y0, x1 - 1, y1 - 1], radius=rad, outline=outline, width=ow)


def shadow(base, box, rad, blur=26, alpha=150, dy=16):
    x0, y0, x1, y1 = box
    w, h = x1 - x0 + 80, y1 - y0 + 80
    lay = Image.new("L", (w, h), 0)
    ImageDraw.Draw(lay).rounded_rectangle([40, 40 + dy, 40 + (x1 - x0), 40 + dy + (y1 - y0)], radius=rad, fill=alpha)
    lay = lay.filter(ImageFilter.GaussianBlur(blur))
    base.paste(Image.new("RGB", (w, h), (0, 0, 0)), (x0 - 40, y0 - 40), lay)


def coin(img, cx, cy, r):
    sh = Image.new("L", (2 * r + 60, 2 * r + 60), 0)
    ImageDraw.Draw(sh).ellipse([30, 36, 30 + 2 * r, 36 + 2 * r], fill=140)
    sh = sh.filter(ImageFilter.GaussianBlur(14))
    img.paste(Image.new("RGB", sh.size, (0, 0, 0)), (cx - r - 30, cy - r - 30), sh)

    d = ImageDraw.Draw(img)
    for i in range(r, 0, -1):
        t = i / r
        d.ellipse([cx - i, cy - i, cx + i, cy + i],
                  fill=(int(212 - 46 * t), int(214 - 45 * t), int(220 - 45 * t)))
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(148, 150, 156), width=3)
    d.arc([cx - r + 5, cy - r + 5, cx + r - 5, cy + r - 5], 200, 340, fill=(246, 247, 251), width=5)
    d.ellipse([cx - r * 0.82, cy - r * 0.82, cx + r * 0.82, cy + r * 0.82], outline=(158, 160, 166), width=2)
    f1 = font(int(r * 0.60), bold=True)
    bb = d.textbbox((0, 0), "1元", font=f1)
    d.text((cx - (bb[2] - bb[0]) / 2 - bb[0], cy - (bb[3] - bb[1]) / 2 - bb[1] - r * 0.08), "1元", font=f1, fill=(74, 76, 82))
    f2 = font(int(r * 0.15))
    for txt, yy in (("中国人民银行", cy + r * 0.42), ("2019", cy - r * 0.52)):
        bb = d.textbbox((0, 0), txt, font=f2)
        d.text((cx - (bb[2] - bb[0]) / 2 - bb[0], yy), txt, font=f2, fill=(100, 102, 108))


def main():
    img = vgrad(W, H, BG_TOP, BG_BOT)
    d = ImageDraw.Draw(img)

    glow = Image.new("L", (900, 760), 0)
    ImageDraw.Draw(glow).ellipse([80, 120, 820, 680], fill=48)
    glow = glow.filter(ImageFilter.GaussianBlur(120))
    img.paste(Image.new("RGB", glow.size, (62, 72, 92)), (220, 120), glow)

    # 标题
    f = font(46, bold=True)
    d.text((120, 46), "EDC 汽车仪表玩具 · 正式版效果图", font=f, fill=(238, 240, 246))
    f = font(23)
    d.text((122, 112), '60 × 40 × 18 mm   ·   1.47" 320×172 横屏   ·   5 键   ·   15mm 喇叭   ·   1000mAh', font=f, fill=(150, 154, 164))

    # ---------------- 正面 ----------------
    FW, FH = int(60 * S), int(40 * S)
    fx, fy = 130, 214
    box = (fx, fy, fx + FW, fy + FH)
    shadow(img, box, rad=40, blur=30, alpha=170, dy=18)
    paste_rrect(img, box, 40, (60, 62, 70), (30, 31, 37), outline=(94, 97, 106), ow=2)

    sw, sh = int(34.5 * S), int(18.5 * S)
    sx = fx + (FW - sw) // 2
    sy = fy + int(3.5 * S)  # 与结构模板一致：屏窗中心距顶 12.75mm
    bez = (sx - 12, sy - 12, sx + sw + 12, sy + sh + 12)
    d.rounded_rectangle(bez, radius=14, fill=(8, 8, 10), outline=(72, 74, 82), width=2)
    vc = Image.open(os.path.join(BASE, "f4-audi-mock.png")).crop((0, 0, 960, 516)).resize((sw, sh), Image.LANCZOS)
    img.paste(vc, (sx, sy))
    gl = Image.new("L", (sw, sh), 0)
    ImageDraw.Draw(gl).polygon([(0, 0), (sw * 0.55, 0), (0, sh * 0.75)], fill=26)
    img.paste(Image.new("RGB", (sw, sh), (255, 255, 255)), (sx, sy), gl)
    d.rectangle([sx, sy, sx + sw, sy + sh], outline=(40, 42, 48), width=1)

    br = int(8.5 * S / 2)
    pitch = int(11 * S)
    by = fy + int(28 * S)
    labels = ["左转", "油门", "刹车", "右转", "点火"]
    for i in range(5):
        cx = fx + FW // 2 + (i - 2) * pitch
        d.ellipse([cx - br - 4, by - br + 8, cx + br + 6, by + br + 16], fill=(12, 12, 14))
        for rr in range(br, 0, -1):
            t = rr / br
            d.ellipse([cx - rr, by - rr, cx + rr, by + rr],
                      fill=(int(98 - 40 * t), int(100 - 42 * t), int(108 - 46 * t)))
        d.ellipse([cx - br, by - br, cx + br, by + br], outline=(152, 156, 166), width=2)
        d.arc([cx - br + 5, by - br + 5, cx + br - 5, by + br - 5], 205, 335, fill=(202, 206, 216), width=3)
        f = font(17)
        bb = d.textbbox((0, 0), labels[i], font=f)
        d.text((cx - (bb[2] - bb[0]) / 2, by + br + 24), labels[i], font=f, fill=(178, 182, 192))

    for k, c in enumerate([(232, 44, 44), (242, 152, 32), (62, 202, 92)]):
        cy = fy + int(21 * S) + k * 26
        d.rounded_rectangle([fx + 10, cy, fx + 26, cy + 14], radius=6, fill=c)
        d.rounded_rectangle([fx + 10, cy, fx + 26, cy + 14], radius=6, outline=(20, 20, 22), width=1)

    f = font(15)
    d.text((fx + FW - 132, fy + FH - 36), "EDC-1", font=f, fill=(96, 100, 110))

    # 尺寸标注（宽在标题下方、高在左侧）
    y = 182
    d.line([fx, y, fx + FW, y], fill=(150, 154, 164), width=2)
    for xx, sgn in ((fx, 1), (fx + FW, -1)):
        d.line([xx, y - 8, xx, y + 8], fill=(150, 154, 164), width=2)
        d.line([xx, y, xx + 12 * sgn, y - 7], fill=(150, 154, 164), width=2)
        d.line([xx, y, xx + 12 * sgn, y + 7], fill=(150, 154, 164), width=2)
    f = font(22)
    bb = d.textbbox((0, 0), "60.0 mm", font=f)
    d.rectangle([(fx + fx + FW) / 2 - (bb[2] - bb[0]) / 2 - 10, y - 32, (fx + fx + FW) / 2 + (bb[2] - bb[0]) / 2 + 10, y - 5], fill=(14, 15, 19))
    d.text(((fx + fx + FW) / 2 - (bb[2] - bb[0]) / 2, y - 30), "60.0 mm", font=f, fill=(210, 214, 224))

    timg = Image.new("RGBA", (130, 32), (14, 15, 19, 255))
    ImageDraw.Draw(timg).text((4, 1), "40.0 mm", font=font(22), fill=(210, 214, 224))
    timg = timg.rotate(90, expand=True)
    d.line([fx - 56, fy, fx - 56, fy + FH], fill=(150, 154, 164), width=2)
    for yy in (fy, fy + FH):
        d.line([fx - 64, yy, fx - 48, yy], fill=(150, 154, 164), width=2)
    img.paste(timg, (fx - 56 - timg.width // 2, fy + FH // 2 - timg.height // 2), timg)

    # ---------------- 背面 ----------------
    BK = 0.55
    bwi, bhi = int(60 * S * BK), int(40 * S * BK)
    bx, byy = 1380, 214
    bbox = (bx, byy, bx + bwi, byy + bhi)
    shadow(img, bbox, rad=24, blur=20, alpha=110, dy=10)
    paste_rrect(img, bbox, 24, (56, 58, 66), (28, 29, 35), outline=(90, 93, 102), ow=2)

    # 电池（内置）说明
    f = font(14)
    d.text((bx + 14, byy + 12), "内置 1000mAh 电池", font=f, fill=(126, 130, 140))

    # 喇叭 Ø15
    spr = int(7.5 * S * BK)
    spx = bx + bwi - int(18 * S * BK)
    spy = byy + bhi - int(18 * S * BK)
    d.ellipse([spx - spr, spy - spr, spx + spr, spy + spr], fill=(20, 21, 25), outline=(126, 130, 138), width=2)
    for ring in (0.55, 0.78):
        d.ellipse([spx - spr * ring, spy - spr * ring, spx + spr * ring, spy + spr * ring], outline=(84, 87, 94), width=1)
    for k in range(16):
        a = 2 * _m.pi * k / 16
        hx = spx + int(_m.cos(a) * spr * 0.72)
        hy = spy + int(_m.sin(a) * spr * 0.72)
        d.ellipse([hx - 2, hy - 2, hx + 2, hy + 2], fill=(8, 8, 10))
    f = font(15)
    d.text((spx - spr, spy + spr + 6), "Ø15 喇叭", font=f, fill=(172, 176, 186))

    for cx, cy in ((bx + 18, byy + 18), (bx + bwi - 18, byy + 18), (bx + 18, byy + bhi - 18), (bx + bwi - 18, byy + bhi - 18)):
        d.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], outline=(122, 125, 132), width=2)
        d.ellipse([cx - 2, cy - 2, cx + 2, cy + 2], fill=(72, 74, 80))
    f = font(20, bold=True)
    d.text((bx, byy + bhi + 14), "背面（示意）", font=f, fill=(162, 166, 176))

    # ---------------- 侧面 ----------------
    sw2 = int(60 * S * BK)
    sh2 = int(18 * S * BK)
    sx2, sy2 = 1380, 660
    shadow(img, (sx2, sy2, sx2 + sw2, sy2 + sh2), rad=14, blur=14, alpha=95, dy=6)
    paste_rrect(img, (sx2, sy2, sx2 + sw2, sy2 + sh2), 14, (54, 56, 64), (26, 27, 33), outline=(90, 93, 102), ow=2)
    usb_w, usb_h = int(9 * S * BK), int(3.5 * S * BK)
    ux = sx2 + sw2 - int(12 * S * BK) - usb_w
    uy = sy2 + sh2 // 2 - usb_h // 2
    d.rounded_rectangle([ux, uy, ux + usb_w, uy + usb_h], radius=4, fill=(8, 8, 10), outline=(122, 126, 134), width=1)
    f = font(14)
    d.text((ux + 6, uy - 22), "USB-C", font=f, fill=(172, 176, 186))
    sw_w = int(13 * S * BK)
    sxx = ux - 30 - sw_w
    d.rounded_rectangle([sxx, uy - 2, sxx + sw_w, uy + usb_h + 2], radius=4, fill=(8, 8, 10), outline=(122, 126, 134), width=1)
    d.text((sxx - 2, uy - 22), "开关", font=f, fill=(172, 176, 186))
    f = font(20, bold=True)
    d.text((sx2, sy2 + sh2 + 12), "侧面：厚 18.0 mm", font=f, fill=(162, 166, 176))

    # ---------------- RS 皮肤 ----------------
    rw, rh = 480, 258
    rx, ry = 1380, 890
    rs = Image.open(os.path.join(BASE, "f4-rs-mock2.png")).crop((1008, 0, 1968, 516)).resize((rw, rh), Image.LANCZOS)
    d.rectangle([rx - 8, ry - 8, rx + rw + 8, ry + rh + 8], fill=(8, 8, 10), outline=(82, 85, 92), width=2)
    img.paste(rs, (rx, ry))
    f = font(18)
    d.text((rx, ry + rh + 14), "RS 皮肤（待机长按点火切换）", font=f, fill=(152, 156, 166))

    # ---------------- 硬币 ----------------
    coin(img, 470, 1230, int(12.5 * S))
    f = font(21)
    d.text((176, 1486), "1 元硬币（Ø25mm）作为比例参考", font=f, fill=(172, 176, 186))

    # ---------------- 参数 ----------------
    specs = [
        "整机 60.0 × 40.0 × 18.0 mm",
        "屏幕 1.47\" 320×172 横屏",
        "按键 5 × Ø8.5（左转/油门/刹车/右转/点火）",
        "喇叭 Ø15（后盖右下）",
        "电池 903040 1000mAh，续航约 3~4h",
        "USB-C：DFU 升级 + CDC 日志",
        "调试：5pin SWD pogo",
        "预计整机重量 ~100~115 g",
    ]
    f = font(19)
    y = 1200
    for s in specs:
        d.text((1380, y), "· " + s, font=f, fill=(190, 194, 204))
        y += 33

    f = font(16)
    d.text((120, 1530), "注：效果图基于 v0.3.1 契约与当前 UI 渲染，非最终实物。", font=f, fill=(96, 100, 110))

    img.save(OUT)
    print("saved", OUT, img.size)


if __name__ == "__main__":
    main()
