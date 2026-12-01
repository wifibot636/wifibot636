# -*- coding: utf-8 -*-
"""赛车 demo 座舱方案对比：无座舱 / 完整座舱 / 轻座舱（320×172，2x 预览）"""
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

P = r"E:\6_harness\car-edc\f4-preview\product"
sys.path.insert(0, P)
import render_racing_dusk_A as A  # noqa: E402

W, H = 320, 172
F_CN = "C:/Windows/Fonts/msyh.ttc"
F_CNB = "C:/Windows/Fonts/msyhbd.ttc"
F_MONO = "C:/Windows/Fonts/consola.ttf"
F_MONOB = "C:/Windows/Fonts/consolab.ttf"


def f(p, s):
    try:
        return ImageFont.truetype(p, s)
    except Exception:
        return ImageFont.load_default()


def scene():
    im = A.draw_scene(0.28, 0.20)
    return im.convert("RGB").resize((W, H), Image.NEAREST)


def draw_pillars(d, top=26, bottom=13, ybot=130, roof=7, mirror=True):
    d.rectangle([0, 0, W - 1, roof], fill=(12, 13, 16))
    d.line([(0, roof), (W - 1, roof)], fill=(30, 31, 37))
    for sx in (0, W - 1):
        sgn = 1 if sx == 0 else -1
        x1 = sx
        x2 = sx + sgn * top
        x3 = sx + sgn * bottom
        d.polygon([(x1, 0), (x2, 0), (x3, ybot), (x1, ybot)], fill=(10, 11, 14))
        d.line([(x2, 0), (x3, ybot)], fill=(46, 48, 57))
    if mirror:
        d.rounded_rectangle([138, 2, 182, 10], 2, fill=(14, 15, 19), outline=(52, 55, 64))
        d.rectangle([142, 4, 178, 8], fill=(32, 40, 48))


def tach(d, cx, cy, r, big=True):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(84, 88, 102))
    for k in range(13):
        a = math.radians(-210 + k * 20)
        col = (224, 60, 48) if k >= 9 else (214, 218, 226)
        d.line([cx + math.cos(a) * (r - (7 if big else 4)), cy + math.sin(a) * (r - (7 if big else 4)),
                cx + math.cos(a) * (r - 2), cy + math.sin(a) * (r - 2)], fill=col)
    d.arc([cx - r, cy - r, cx + r, cy + r], -210, 85, fill=(238, 240, 246), width=2)
    d.arc([cx - r, cy - r, cx + r, cy + r], 85, 120, fill=(216, 58, 46), width=3)
    d.text((cx - (9 if big else 6), cy - (9 if big else 6)), "7",
           font=f(F_MONOB, 15 if big else 10), fill=(238, 240, 246))
    if big:
        d.text((cx - 15, cy + 8), "RPM", font=f(F_MONO, 6), fill=(132, 138, 148))


def cockpit_full(im, brake=False):
    d = ImageDraw.Draw(im)
    draw_pillars(d, top=26, bottom=13, ybot=118, roof=7)
    # 仪表台（从 y=118 开始，仪表集成在台面里）
    d.rectangle([0, 118, W - 1, H - 1], fill=(20, 21, 26))
    d.line([(0, 118), (W - 1, 118)], fill=(52, 54, 63))
    d.line([(0, 121), (W - 1, 121)], fill=(30, 32, 39))
    d.rounded_rectangle([28, 122, 292, 170], 8, fill=(10, 11, 15), outline=(46, 49, 58))
    tach(d, 86, 144, 22)
    d.text((120, 122), "132", font=f(F_MONOB, 26), fill=(242, 233, 216))
    d.text((124, 150), "km/h", font=f(F_MONO, 7), fill=(150, 156, 166))
    for i in range(6):
        col = (96, 220, 110) if i < 3 else ((250, 190, 60) if i < 5 else (230, 60, 50))
        d.rectangle([186 + i * 9, 124, 190 + i * 9, 127], fill=col)
    d.text((250, 116), "4", font=f(F_MONOB, 28), fill=(242, 233, 216))
    d.text((248, 150), "GEAR", font=f(F_MONO, 7), fill=(150, 156, 166))
    # 方向盘只露下沿
    d.arc([24, 148, 296, 360], 200, 340, fill=(11, 12, 16), width=15)
    d.arc([28, 152, 292, 356], 200, 340, fill=(40, 42, 50), width=3)
    d.arc([38, 162, 282, 346], 202, 338, fill=(22, 23, 30), width=9)
    d.line([(160, 154), (160, 176)], fill=(24, 25, 32), width=12)
    if brake:
        d.text((34, 124), "BRAKE", font=f(F_MONO, 9), fill=(220, 60, 50))
    return im


def cockpit_light(im):
    d = ImageDraw.Draw(im)
    draw_pillars(d, top=15, bottom=8, ybot=150, roof=4, mirror=False)
    d.rectangle([0, 150, W - 1, H - 1], fill=(20, 21, 26))
    d.line([(0, 150), (W - 1, 150)], fill=(50, 52, 61))
    d.line([(0, 153), (W - 1, 153)], fill=(30, 32, 39))
    d.rounded_rectangle([16, 146, 304, 172], 6, fill=(10, 11, 15), outline=(46, 49, 58))
    tach(d, 44, 159, 16, big=False)
    d.text((66, 149), "132", font=f(F_MONOB, 20), fill=(242, 233, 216))
    d.text((68, 165), "km/h", font=f(F_MONO, 7), fill=(150, 156, 166))
    d.text((246, 150), "4", font=f(F_MONOB, 18), fill=(242, 233, 216))
    d.text((244, 165), "GEAR", font=f(F_MONO, 6), fill=(150, 156, 166))
    for i in range(6):
        col = (96, 220, 110) if i < 3 else ((250, 190, 60) if i < 5 else (230, 60, 50))
        d.rectangle([110 + i * 8, 150, 114 + i * 8, 153], fill=col)
    d.rectangle([110, 158, 224, 163], fill=(38, 40, 48))
    d.rectangle([110, 158, 110 + int(114 * 0.62), 163], fill=(224, 96, 58))
    return im


def hud_none(im):
    d = ImageDraw.Draw(im)
    d.rectangle([0, 150, W - 1, H - 1], fill=(12, 13, 17))
    d.text((10, 152), "160", font=f(F_MONOB, 22), fill=(240, 235, 224))
    d.text((12, 154 + 22), "km/h", font=f(F_MONO, 7), fill=(140, 146, 156))
    d.text((96, 154), "5", font=f(F_MONOB, 20), fill=(240, 235, 224))
    d.text((94, 154 + 22), "GEAR", font=f(F_MONO, 6), fill=(140, 146, 156))
    d.rectangle([130, 158, 250, 163], fill=(38, 40, 48))
    d.rectangle([130, 158, 130 + int(120 * 0.62), 163], fill=(224, 96, 58))
    for i in range(6):
        col = (96, 220, 110) if i < 3 else ((250, 190, 60) if i < 5 else (230, 60, 50))
        d.rectangle([258 + i * 8, 154, 262 + i * 8, 157], fill=col)
    return im


def main():
    base = scene()
    variants = [
        ("① 现在 demo：无座舱（HUD 条）", hud_none(base.copy()), "路面可视 64..150，86 行"),
        ("② 完整座舱 A（仪表集成在仪表台）", cockpit_full(base.copy()), "路面可视 64..118，54 行；A 柱/车顶/后视镜/圆形转速表/方向盘"),
        ("③ 轻座舱", cockpit_light(base.copy()), "路面可视 64..150，86 行；细 A 柱+迷你仪表条"),
    ]
    S = 2
    PW, PH = W * S, H * S
    margin, gap = 26, 16
    sheet_w = margin * 2 + PW * 3 + gap * 2
    sheet_h = 118 + PH + 60
    sheet = Image.new("RGB", (sheet_w, sheet_h), (6, 7, 10))
    d = ImageDraw.Draw(sheet)
    d.text((margin, 14), "赛车 demo · 座舱方案对比（320×172 实机分辨率，2x）",
           font=f(F_CNB, 28), fill=(240, 238, 234))
    d.text((margin, 54), "同一程序化黄昏 A 背景；区别只在座舱叠加层与可见路面高度",
           font=f(F_CN, 14), fill=(150, 156, 166))
    for i, (name, im, note) in enumerate(variants):
        x = margin + i * (PW + gap)
        sheet.paste(im.resize((PW, PH), Image.NEAREST), (x, 96))
        d.rectangle([x, 96, x + PW, 96 + PH], outline=(52, 56, 64), width=2)
        d.text((x, 96 + PH + 8), name, font=f(F_CNB, 17), fill=(226, 174, 120))
        d.text((x, 96 + PH + 30), "· " + note, font=f(F_CN, 12), fill=(150, 156, 166))
    out = os.path.join(P, "render_race_cockpit_options.png")
    sheet.save(out)
    print("saved", out, sheet.size)


if __name__ == "__main__":
    main()
