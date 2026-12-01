# -*- coding: utf-8 -*-
"""A 方案 · 车手第一视角（拟真向）概念图：黄昏公路 / 夜雨公路 + 仪表盘融合三选。
所有场景先在 320x172 逻辑分辨率绘制，再 2x 放大；HUD/文字在 2x 画布上绘制。
"""
import math
import os
import random
from PIL import Image, ImageDraw, ImageFont

D = r"E:\6_harness\car-edc\f4-preview\product"
LW, LH = 320, 172
S = 2

F_MONO = "C:/Windows/Fonts/consola.ttf"
F_MONOB = "C:/Windows/Fonts/consolab.ttf"
F_CN = "C:/Windows/Fonts/msyh.ttc"
F_CNB = "C:/Windows/Fonts/msyhbd.ttc"


def f(p, s):
    try:
        return ImageFont.truetype(p, s)
    except Exception:
        return ImageFont.load_default()


def scene(night=False, curve=-0.12, anim=0.0):
    im = Image.new("RGB", (LW, LH), (6, 8, 12))
    d = ImageDraw.Draw(im)
    hy = 56
    # 天空（多段渐变：深蓝→靛→地平线暖色）
    for y in range(hy):
        t = y / hy
        if night:
            col = (int(4 + 8 * t), int(7 + 12 * t), int(16 + 30 * t))
        else:
            tt = t ** 0.85
            top = (12, 22, 56)
            mid = (58, 64, 112)
            bot = (214, 130, 86)
            if tt < 0.55:
                k = tt / 0.55
                col = tuple(int(top[i] + (mid[i] - top[i]) * k) for i in range(3))
            else:
                k = (tt - 0.55) / 0.45
                col = tuple(int(mid[i] + (bot[i] - mid[i]) * k) for i in range(3))
        d.rectangle([0, y, LW, y], col)
    if not night:
        # 落日光晕
        for k in range(9):
            r = 6 + k * 3
            a = 1.0 - k / 9
            d.ellipse([198 - r, hy - 6 - r, 198 + r, hy - 6 + r],
                      fill=(int(160 + 60 * a), int(80 + 50 * a), int(46 + 10 * a)))
        d.rectangle([0, hy, LW, hy + 1], (120, 70, 60))
        for cx, cy, rx, ry, c in [(60, 12, 40, 4, (78, 70, 88)), (150, 24, 52, 5, (92, 82, 98)), (250, 8, 34, 3, (70, 64, 82))]:
            d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=c)
    else:
        for k in range(60):
            r = random.Random(k)
            d.point((r.randrange(0, LW), r.randrange(0, int(hy * 0.75))), fill=(170, 180, 200))
    # 远山（三层）
    rnd = random.Random(11)
    for frac, col in [(0.0, (30, 36, 50)), (0.22, (22, 28, 40)), (0.44, (15, 20, 30))]:
        pts = [(0, hy)]
        x = 0
        y = hy
        while x < LW:
            x += rnd.randint(14, 34)
            y = hy - int((0.30 + rnd.random() * 0.70) * 26 * (1 - frac * 0.5))
            pts.append((x, y))
        pts += [(LW, hy)]
        d.polygon(pts, fill=col)
    # 路 + 路基
    for y in range(hy, LH):
        t = (y - hy) / (LH - hy)
        off = curve * (t ** 2) * 120
        hw = 6 + 150 * (t ** 1.55)
        z = 1.0 / max(t, 1e-3)
        seg = int(z * 0.55 + anim)
        cx = LW / 2 + off
        if night:
            ground = (10, 16, 14) if seg % 2 == 0 else (12, 20, 16)
            road = (26, 28, 34) if seg % 2 == 0 else (29, 31, 38)
        else:
            ground = (34, 48, 32) if seg % 2 == 0 else (38, 54, 36)
            road = (48, 50, 56) if seg % 2 == 0 else (52, 54, 60)
        d.rectangle([0, y, LW, y], ground)
        d.rectangle([cx - hw, y, cx + hw, y], road)
        if (int(z * 0.9 + anim)) % 2 == 0:
            d.rectangle([cx - 1, y, cx + 1, y], (218, 222, 228) if not night else (150, 158, 172))
        d.rectangle([cx - hw - 3, y, cx - hw, y], (196, 44, 44) if seg % 2 == 0 else (230, 232, 236))
        d.rectangle([cx + hw, y, cx + hw + 3, y], (196, 44, 44) if seg % 2 == 0 else (230, 232, 236))
        if night:
            # 湿滑反光带
            if seg % 2 == 0:
                d.rectangle([cx - hw * 0.25, y, cx + hw * 0.25, y], (40, 44, 58))
    # 护栏
    for side in (-1, 1):
        for k in range(10):
            t = (k + 1) / 11.0
            y = hy + int((LH - hy - 30) * (t ** 1.25))
            x = LW / 2 + side * (18 + 140 * (t ** 1.6)) + curve * (t ** 2) * 120
            h = int(2 + 12 * t)
            d.rectangle([x, y - h, x + 1, y], fill=(104, 108, 116) if not night else (40, 44, 52))
    # 前车
    ty = hy + int((LH - hy - 40) * 0.38)
    t = (ty - hy) / (LH - hy)
    chw = 6 + 150 * (t ** 1.55)
    ccx = LW / 2 + curve * (t ** 2) * 120
    d.rectangle([ccx - 9, ty - 6, ccx + 9, ty + 6], fill=(120, 124, 132))
    d.rectangle([ccx - 9, ty - 2, ccx + 9, ty + 2], fill=(86, 90, 98))
    d.rectangle([ccx - 9, ty - 6, ccx - 5, ty - 3], fill=(255, 40, 40))
    d.rectangle([ccx + 5, ty - 6, ccx + 9, ty - 3], fill=(255, 40, 40))
    # 相机暗角
    return im


def cluster(im2x, speed=132, gear=4, rpm=4200, turn=None, night=False):
    d = ImageDraw.Draw(im2x)
    Wp = LW * S
    bar_y = 126 * S
    d.rectangle([0, bar_y, Wp, LH * S], fill=(5, 6, 9))
    d.rectangle([0, bar_y, Wp, bar_y + 2], fill=(170, 28, 28))
    # 车速
    d.text((12 * S, bar_y + 6 * S), f"{speed:3d}", font=f(F_MONOB, 26 * S), fill=(238, 240, 244))
    d.text((60 * S, bar_y + 24 * S), "km/h", font=f(F_MONO, 8 * S), fill=(146, 152, 162))
    # 转速条
    bx, by, bw, bh = 92 * S, bar_y + 12 * S, 132 * S, 8 * S
    segs = 24
    lit = int(segs * min(rpm / 7000.0, 1.0))
    for i in range(segs):
        on = i < lit
        col = (215, 38, 38) if i >= segs * 0.82 else ((232, 234, 238) if on else (38, 40, 46))
        x = bx + i * (bw / segs)
        d.rectangle([x, by, x + bw / segs - 2, by + bh], fill=col)
    d.text((bx, by + 12 * S), "RPM x1000", font=f(F_MONO, 8 * S), fill=(132, 138, 148))
    # 挡位
    gx = 246 * S
    d.rectangle([gx, bar_y + 6 * S, gx + 40 * S, bar_y + 36 * S], outline=(64, 68, 78), width=2)
    d.text((gx + 8 * S, bar_y + 7 * S), str(gear), font=f(F_MONOB, 20 * S), fill=(238, 240, 244))
    d.text((gx + 3 * S, bar_y + 36 * S), "GEAR", font=f(F_MONO, 7 * S), fill=(132, 138, 148))
    # 转向
    ty = bar_y + 6 * S
    if turn == "left":
        d.polygon([(84 * S, ty + 6 * S), (94 * S, ty), (94 * S, ty + 12 * S)], fill=(255, 168, 40))
    if turn == "right":
        d.polygon([(Wp - 84 * S, ty + 6 * S), (Wp - 94 * S, ty), (Wp - 94 * S, ty + 12 * S)], fill=(255, 168, 40))
    # 顶部遮光
    d.rectangle([0, 0, Wp, 4 * S], fill=(7, 8, 11))


def frame(night=False, curve=-0.12, anim=0.0, speed=132, gear=4, rpm=4200, turn=None):
    base = scene(night, curve, anim)
    im2 = base.resize((LW * S, LH * S), Image.NEAREST)
    # 光影叠加（车灯/雨丝/玻璃反光/暗角）
    ov = Image.new("RGBA", im2.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    if night:
        # 车灯光锥
        od.polygon([(LW * 0.5 * S - 10 * S, 126 * S), (LW * 0.5 * S + 10 * S, 126 * S),
                    (LW * 0.5 * S + 78 * S, 52 * S), (LW * 0.5 * S - 78 * S, 52 * S)],
                   fill=(255, 236, 190, 26))
        od.polygon([(LW * 0.5 * S - 5 * S, 126 * S), (LW * 0.5 * S + 5 * S, 126 * S),
                    (LW * 0.5 * S + 40 * S, 64 * S), (LW * 0.5 * S - 40 * S, 64 * S)],
                   fill=(255, 244, 210, 34))
        # 雨丝
        for k in range(46):
            r = random.Random(100 + k)
            x = r.randrange(0, LW * S)
            y = r.randrange(0, 126 * S)
            ln = r.randint(6, 16)
            od.line([(x, y), (x - 3, y + ln)], fill=(150, 170, 200, 70), width=1)
    # 前机盖（第一视角）
    hood = [(0, 126 * S), (LW * S, 126 * S), (LW * S - 22 * S, 108 * S), (22 * S, 108 * S)]
    od.polygon(hood, fill=(14, 15, 20, 255))
    od.line([(22 * S, 108 * S), (LW * S - 22 * S, 108 * S)], fill=(96, 100, 112, 255), width=2)
    # 玻璃反光
    od.line([(30 * S, 8 * S), (110 * S, 100 * S)], fill=(255, 255, 255, 6), width=3 * S)
    od.line([(240 * S, 6 * S), (300 * S, 78 * S)], fill=(255, 255, 255, 5), width=2 * S)
    # 暗角
    for k in range(6):
        a = 16 - k * 2
        od.rectangle([k * 6 * S, k * 4 * S, LW * S - k * 6 * S, LH * S - k * 4 * S],
                     outline=(0, 0, 0, a), width=4 * S)
    im2 = Image.alpha_composite(im2.convert("RGBA"), ov).convert("RGB")
    cluster(im2, speed, gear, rpm, turn, night)
    return im2


def mini_hud(kind):
    Wm, Hm = 300, 84
    im = Image.new("RGB", (Wm * S, Hm * S), (6, 7, 10))
    d = ImageDraw.Draw(im)
    if kind == 0:
        d.rectangle([0, 50 * S, Wm * S, Hm * S], fill=(5, 6, 9))
        d.rectangle([0, 50 * S, Wm * S, 52 * S], fill=(170, 28, 28))
        d.text((8 * S, 52 * S), "132", font=f(F_MONOB, 22 * S), fill=(238, 240, 244))
        d.text((46 * S, 66 * S), "km/h", font=f(F_MONO, 7 * S), fill=(146, 152, 162))
        for i in range(14):
            d.rectangle([66 * S + i * 9 * S, 57 * S, 66 * S + i * 9 * S + 7 * S, 61 * S],
                        fill=(232, 234, 238) if i < 10 else (38, 40, 46))
        d.text((252 * S, 54 * S), "4", font=f(F_MONOB, 18 * S), fill=(238, 240, 244))
        d.text((272 * S, 62 * S), "GEAR", font=f(F_MONO, 6 * S), fill=(146, 152, 162))
    elif kind == 1:
        d.text((10 * S, 8 * S), "132", font=f(F_MONOB, 30 * S), fill=(238, 240, 244))
        d.text((56 * S, 22 * S), "km/h", font=f(F_MONO, 9 * S), fill=(190, 196, 206))
        d.text((240 * S, 10 * S), "4", font=f(F_MONOB, 24 * S), fill=(238, 240, 244))
        d.text((256 * S, 24 * S), "GEAR", font=f(F_MONO, 7 * S), fill=(146, 152, 162))
        d.rectangle([10 * S, 60 * S, 150 * S, 64 * S], fill=(60, 62, 70))
        d.rectangle([10 * S, 60 * S, 104 * S, 64 * S], fill=(232, 234, 238))
        d.text((156 * S, 56 * S), "RPM", font=f(F_MONO, 7 * S), fill=(146, 152, 162))
    else:
        for cx, val in [(58, 132), (214, 4)]:
            d.ellipse([(cx - 26) * S, 8 * S, (cx + 26) * S, 60 * S], outline=(56, 60, 70), width=2)
            d.arc([(cx - 26) * S, 8 * S, (cx + 26) * S, 60 * S], 140, 400, fill=(120, 220, 235), width=3)
            d.text(((cx - 10) * S, 22 * S), str(val), font=f(F_MONOB, 18 * S), fill=(238, 240, 244))
        d.text((40 * S, 64 * S), "km/h", font=f(F_MONO, 7 * S), fill=(146, 152, 162))
        d.text((200 * S, 64 * S), "GEAR", font=f(F_MONO, 7 * S), fill=(146, 152, 162))
    return im


def main():
    f1 = frame(False, -0.12, 0.0, 132, 4, 4200, "left")
    f2 = frame(True, 0.18, 1.8, 168, 5, 6100, "right")
    PW, PH = LW * S, LH * S
    margin, gap = 36, 24
    right_w = 300 * S
    sheet_w = margin * 2 + PW * 2 + gap + 24 + right_w
    right_h = 34 + 3 * (84 * S + 30)
    sheet_h = 104 + PH + 44 + 20
    sheet_h = max(sheet_h, 104 + right_h) + 50
    sheet = Image.new("RGB", (sheet_w, sheet_h), (6, 7, 10))
    d = ImageDraw.Draw(sheet)
    d.text((margin, 20), "A 方案 · 车手第一视角（拟真向）概念图", font=f(F_CNB, 36), fill=(240, 240, 245))
    d.text((margin, 66), "320×172 实机分辨率 2x 预览；底部条=可复用的仪表盘（速度/转速/挡位）；右侧为三种仪表融合方式",
           font=f(F_CN, 19), fill=(150, 156, 166))
    y = 104
    sheet.paste(f1, (margin, y))
    sheet.paste(f2, (margin + PW + gap, y))
    d.rectangle([margin, y, margin + PW, y + PH], outline=(50, 54, 62), width=2)
    d.rectangle([margin + PW + gap, y, margin + PW * 2 + gap, y + PH], outline=(50, 54, 62), width=2)
    d.text((margin, y + PH + 8), "黄昏 · 公路（第一视角 + 仪表条）", font=f(F_CN, 20), fill=(176, 182, 192))
    d.text((margin + PW + gap, y + PH + 8), "夜雨 · 大灯/湿滑反光", font=f(F_CN, 20), fill=(176, 182, 192))

    x2 = margin + PW * 2 + gap * 2
    d.text((x2, y - 4), "仪表盘融合三选", font=f(F_CNB, 22), fill=(226, 84, 84))
    yy = y + 34
    labels = ["① 底部仪表条（游戏内常驻）", "② 悬浮 HUD（视野最大）", "③ 迷你双圆表（复用 VC 风格）"]
    for k in range(3):
        sheet.paste(mini_hud(k), (x2, yy))
        d.rectangle([x2, yy, x2 + right_w, yy + 84 * S], outline=(46, 50, 58), width=1)
        d.text((x2, yy + 84 * S + 4), labels[k], font=f(F_CN, 16), fill=(158, 164, 174))
        yy += 84 * S + 30

    d.text((margin, sheet_h - 32), "「拟真」主要靠透视、路肩、护栏、车头/机盖与光影（黄昏/夜雨），不是靠高多边形；帧率目标 25~30fps。",
           font=f(F_CN, 17), fill=(120, 126, 136))
    out = os.path.join(D, "render_fp_racing.png")
    sheet.save(out)
    print("saved", out, sheet.size)


if __name__ == "__main__":
    main()
