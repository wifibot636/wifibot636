# -*- coding: utf-8 -*-
"""背景照片 + 第一人称座舱 概念图
- 背景方案：程序化 A / 照片（RGB565+Bayer）/ 照片（16 色索引）
- 座舱：两种仪表盘（Binnacle 双圆表 / 全数字条）
"""
import math
import os
from PIL import Image, ImageDraw, ImageFont

D = r"E:\6_harness\car-edc\f4-preview\product"
W, H = 320, 172
F_CN = "C:/Windows/Fonts/msyh.ttc"
F_CNB = "C:/Windows/Fonts/msyhbd.ttc"
F_MONO = "C:/Windows/Fonts/consola.ttf"
F_MONOB = "C:/Windows/Fonts/consolab.ttf"
BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]


def f(p, s):
    try:
        return ImageFont.truetype(p, s)
    except Exception:
        return ImageFont.load_default()


def hx(s):
    if isinstance(s, tuple):
        return s
    s = s.lstrip("#")
    return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))


def mix(a, b, k):
    return tuple(int(a[i] + (b[i] - a[i]) * k) for i in range(3))


def dith(y, x):
    return BAYER[y % 4][x % 4] / 16.0


def photo_band(path, band_y=0.0, sat=1.0, quant="565"):
    im = Image.open(path).convert("RGB")
    w, h = im.size
    # 取图片上半部（天空+山脊）等比缩到 320 宽
    top = im.crop((0, 0, w, int(h * 0.62)))
    scale = 320.0 / top.width
    top = top.resize((320, max(1, int(top.height * scale))), Image.LANCZOS)
    if sat != 1.0:
        g = top.convert("L")
        top = Image.blend(top, Image.merge("RGB", (g, g, g)), 1.0 - sat)
    y0 = int(top.height * band_y)
    band = top.crop((0, y0, 320, min(top.height, y0 + 64)))
    if band.height < 64:
        band = band.resize((320, 64), Image.LANCZOS)
    px = band.load()
    for y in range(64):
        for x in range(320):
            r, g, b = px[x, y]
            if quant == "565":
                rb = (r / 8.0) + (dith(y, x) - 0.5) * 0.55
                gb = (g / 4.0) + (dith(y, x) - 0.5) * 0.55
                bb = (b / 8.0) + (dith(y, x) - 0.5) * 0.55
                px[x, y] = (max(0, min(255, int(round(rb) * 8))),
                            max(0, min(255, int(round(gb) * 4))),
                            max(0, min(255, int(round(bb) * 8))))
    if quant == "16":
        band = band.convert("P", palette=Image.ADAPTIVE, colors=16).convert("RGB")
    return band


def sample_horizon(im_band):
    px = im_band.load()
    rs = gs = bs = 0
    n = 0
    for y in range(52, 64):
        for x in range(0, 320, 4):
            r, g, b = px[x, y]
            rs += r
            gs += g
            bs += b
            n += 1
    return (rs // n, gs // n, bs // n)


def draw_road(im, fog, curve=0.0, anim=0.0):
    px = im.load()
    for y in range(64, 150):
        t = (y - 64) / 86.0
        hw = 6 + 119 * (t ** 1.5)
        cx = 160 + curve * (t ** 2) * 42
        base = mix((44, 44, 52), fog, 0.55 * ((1 - t) ** 2))
        for x in range(int(cx - hw - 8), int(cx + hw + 8)):
            if 0 <= x < W:
                px[x, y] = base
        z = 1.0 / (t + 0.05)
        seg = int(z * 0.20 + anim)
        for x in range(int(cx - hw - 7), int(cx + hw + 7)):
            if not (0 <= x < W):
                continue
            if cx - hw <= x <= cx + hw:
                continue
            c = (194, 84, 62) if seg % 2 == 0 else (228, 218, 198)
            px[x, y] = mix(c, fog, 0.6 * ((1 - t) ** 2))
        if int(z * 0.9 + anim) % 2 == 0:
            for xx in range(int(cx) - 1, int(cx) + 2):
                if 0 <= xx < W:
                    px[xx, y] = mix((232, 223, 200), fog, 0.55 * ((1 - t) ** 2))
        for xx in (int(cx - hw), int(cx + hw)):
            if 0 <= xx < W:
                px[xx, y] = mix((232, 223, 200), fog, 0.55 * ((1 - t) ** 2))
    # AI 车
    d = ImageDraw.Draw(im)
    t = 0.58
    hw = 6 + 119 * (t ** 1.5)
    cx = 160 + curve * (t ** 2) * 42
    cy = int(64 + t * 86)
    d.ellipse([cx - 14, cy + 1, cx + 14, cy + 5], fill=mix((10, 10, 14), fog, 0.2))
    d.rectangle([cx - 12, cy - 8, cx + 12, cy], fill=(34, 30, 40))
    d.rectangle([cx - 8, cy - 11, cx + 8, cy - 8], fill=(52, 46, 60))
    d.rectangle([cx - 10, cy - 2, cx - 6, cy], fill=(230, 40, 40))
    d.rectangle([cx + 6, cy - 2, cx + 10, cy], fill=(230, 40, 40))


def draw_cockpit(im, cluster="round", brake=False):
    d = ImageDraw.Draw(im)
    # 车顶内衬
    d.rectangle([0, 0, W - 1, 6], fill=(12, 13, 16))
    d.rectangle([0, 6, W - 1, 8], fill=(30, 31, 37))
    # A 柱
    d.polygon([(0, 0), (26, 0), (13, 130), (0, 130)], fill=(10, 11, 14))
    d.polygon([(W - 1, 0), (W - 27, 0), (W - 14, 130), (W - 1, 130)], fill=(10, 11, 14))
    d.line([(26, 0), (13, 130)], fill=(46, 48, 57), width=1)
    d.line([(W - 27, 0), (W - 14, 130)], fill=(46, 48, 57), width=1)
    # 后视镜
    d.rounded_rectangle([138, 2, 182, 10], 2, fill=(14, 15, 19), outline=(52, 55, 64))
    d.rectangle([142, 4, 178, 8], fill=(32, 40, 48))
    # 仪表台
    d.rectangle([0, 130, W - 1, H - 1], fill=(20, 21, 26))
    d.line([(0, 130), (W - 1, 130)], fill=(50, 52, 61), width=1)
    d.line([(0, 133), (W - 1, 133)], fill=(30, 32, 39), width=1)
    # 仪表罩 + 黑玻璃
    d.rounded_rectangle([40, 88, 280, 136], 10, fill=(14, 15, 20), outline=(46, 49, 58))
    d.rounded_rectangle([44, 92, 276, 132], 8, fill=(8, 9, 13))
    if cluster == "round":
        # 大转速表（左）
        cx, cy, r = 104, 112, 33
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(84, 88, 102), width=1)
        for k in range(13):
            a = math.radians(-210 + k * 20)
            col = (224, 60, 48) if k >= 9 else (214, 218, 226)
            d.line([cx + math.cos(a) * (r - 7), cy + math.sin(a) * (r - 7),
                    cx + math.cos(a) * (r - 2), cy + math.sin(a) * (r - 2)], fill=col, width=1)
        d.arc([cx - r, cy - r, cx + r, cy + r], -210, 80, fill=(238, 240, 246), width=2)
        d.arc([cx - r, cy - r, cx + r, cy + r], 80, 120, fill=(216, 58, 46), width=3)
        d.text((cx - 9, cy - 9), "7", font=f(F_MONOB, 15), fill=(238, 240, 246))
        d.text((cx - 14, cy + 8), "RPM", font=f(F_MONO, 7), fill=(132, 138, 148))
        # 车速（右大数字）
        d.text((146, 94), "132", font=f(F_MONOB, 30), fill=(242, 233, 216))
        d.text((150, 122), "km/h", font=f(F_MONO, 8), fill=(150, 156, 166))
        # 挡位
        d.text((234, 96), "4", font=f(F_MONOB, 26), fill=(242, 233, 216))
        d.text((232, 122), "GEAR", font=f(F_MONO, 7), fill=(150, 156, 166))
        # 换挡灯
        for i in range(6):
            col = (96, 220, 110) if i < 3 else ((250, 190, 60) if i < 5 else (230, 60, 50))
            d.rectangle([146 + i * 9, 88, 151 + i * 9, 91], fill=col)
    else:
        d.text((52, 94), "132", font=f(F_MONOB, 30), fill=(242, 233, 216))
        d.text((56, 122), "km/h", font=f(F_MONO, 8), fill=(150, 156, 166))
        d.rectangle([122, 104, 236, 109], fill=(38, 40, 48))
        d.rectangle([122, 104, 122 + int(114 * 0.62), 109], fill=(224, 96, 58))
        d.text((122, 111), "RPM", font=f(F_MONO, 7), fill=(132, 138, 148))
        d.text((242, 94), "4", font=f(F_MONOB, 30), fill=(242, 233, 216))
        d.text((240, 122), "GEAR", font=f(F_MONO, 7), fill=(150, 156, 166))
        for i in range(6):
            col = (96, 220, 110) if i < 3 else ((250, 190, 60) if i < 5 else (230, 60, 50))
            d.rectangle([56 + i * 9, 88, 61 + i * 9, 91], fill=col)
    # 方向盘：顶部弧线压住仪表台边，两侧握把
    d.arc([40, 128, 280, 330], 196, 344, fill=(11, 12, 16), width=16)
    d.arc([44, 132, 276, 326], 196, 344, fill=(40, 42, 50), width=3)
    d.arc([54, 142, 266, 316], 200, 340, fill=(22, 23, 30), width=10)
    d.line([(160, 150), (160, 176)], fill=(24, 25, 32), width=13)
    d.line([(104, 146), (142, 158)], fill=(24, 25, 32), width=9)
    d.line([(216, 146), (178, 158)], fill=(24, 25, 32), width=9)
    if brake:
        d.text((60, 140), "BRAKE", font=f(F_MONO, 9), fill=(220, 60, 50))


def hud_overlay(im2):
    ov = Image.new("RGBA", im2.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    for yy in range(164 * 2, H * 2):
        a = int(200 * (yy - 164 * 2) / (H * 2 - 164 * 2))
        od.rectangle([0, yy, W * 2, yy], fill=(6, 7, 10, a))
    im2.alpha_composite(ov)
    return im2


def frame(bg, cluster="round", photo=None, quant=None):
    im = Image.new("RGB", (W, H), (8, 9, 12))
    if photo:
        band = photo_band(photo, 0.0, sat=(0.9 if quant == "565" else 0.75), quant=quant)
        im.paste(band, (0, 0))
        fog = sample_horizon(band)
        px = im.load()
        for y in range(48, 88):
            k = max(0.0, 1.0 - abs(y - 66) / 22.0) * 0.55
            for x in range(W):
                r, g, b = px[x, y]
                px[x, y] = (int(r + (fog[0] - r) * k), int(g + (fog[1] - g) * k), int(b + (fog[2] - b) * k))
    else:
        import render_racing_dusk_A as A
        a = A.draw_scene(0.0, 0.0)
        im.paste(a.crop((0, 0, W, 64)), (0, 0))
        fog = hx("#E08A6A")
    draw_road(im, fog)
    draw_cockpit(im, cluster)
    im2 = im.resize((W * 2, H * 2), Image.NEAREST)
    return hud_overlay(im2.convert("RGBA"))


def main():
    ph = os.path.join(D, "_photo_1018.jpg")
    frames = [
        ("程序化背景（现有 A 方案）", frame(None, "round")),
        ("照片背景 · RGB565+Bayer", frame(None, "round", photo=ph, quant="565")),
        ("照片背景 · 16 色索引", frame(None, "round", photo=ph, quant="16")),
    ]
    cocks = [
        ("座舱 A · 双圆表 + 方向盘", frame(None, "round", photo=ph, quant="565")),
        ("座舱 B · 全数字条 + 方向盘", frame(None, "digital", photo=ph, quant="565")),
    ]
    PW, PH = W * 2, H * 2
    margin, gap = 30, 18
    sheet_w = margin * 2 + PW * 3 + gap * 2
    sheet_h = 132 + PH + 74 + PH + 110
    sheet = Image.new("RGB", (sheet_w, sheet_h), (6, 7, 10))
    d = ImageDraw.Draw(sheet)
    d.text((margin, 16), "背景照片 + 第一人称座舱 · 概念验证", font=f(F_CNB, 32), fill=(240, 238, 234))
    d.text((margin, 58), "上排：背景方案对比（程序化 / 照片 565 / 照片 16 色）；下排：两种仪表盘座舱（方向盘 + A 柱 + 后视镜 + 仪表台）",
           font=f(F_CN, 15), fill=(150, 156, 166))
    for i, (name, im) in enumerate(frames):
        x = margin + i * (PW + gap)
        sheet.paste(im, (x, 120))
        d.rectangle([x, 120, x + PW, 120 + PH], outline=(52, 56, 64), width=2)
        d.text((x, 120 + PH + 8), name, font=f(F_CNB, 18), fill=(226, 174, 120))
    for i, (name, im) in enumerate(cocks):
        x = margin + i * (PW + gap)
        sheet.paste(im, (x, 120 + PH + 40))
        d.rectangle([x, 120 + PH + 40, x + PW, 120 + PH + 40 + PH], outline=(52, 56, 64), width=2)
        d.text((x, 120 + PH + 40 + PH + 8), name, font=f(F_CNB, 18), fill=(226, 174, 120))
    y0 = 120 + PH + 40 + PH + 58
    notes = [
        "照片背景：可行。照片压成 320×64、RGB565+Bayer 后 ≈40KB/张；16 色索引 ≈20KB。三套场景 120KB 以内，内部 512KB Flash 够用，不需要外加 Flash。",
        "但照片是‘画’在玻璃上的静态层：远山/天空不能随弯道视差移动，所以只建议放远景（天空/山脊）；路边树、招牌要单独做视差层，否会‘贴纸感’。",
        "编码器 SIQ-02FVS3-360：14.5mm 拨轮、6PIN、360° 内 15 个脉冲（24°/格，A/B 正交）。转向映射：1 格=12°（1 圈=180°），满舵 ±180°≈2 圈；24° 一格太粗，游戏里要加速度平滑。",
        "顺带发现：原视频的 ① 大件就是这种 14.5mm 拨轮编码器，②③ 是带长柄的微动 —— 原作者大概率也在做赛车游戏，不只是仪表盘。",
    ]
    yy = y0
    for ln in notes:
        d.text((margin, yy), "· " + ln, font=f(F_CN, 14), fill=(160, 166, 176))
        yy += 22
    out = os.path.join(D, "render_photo_cockpit.png")
    sheet.save(out)
    print("saved", out, sheet.size)


if __name__ == "__main__":
    main()
