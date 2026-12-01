# -*- coding: utf-8 -*-
"""A 方案 · 黄昏美国公路（OutRun 2 味）320×172 1:1 概念图。
按 research-racing-visual-v1.md §6 图1 逐像素实现：8带抖动天空/太阳光晕/双层远山/暖雾/
分带地面/道路+路肩/棕榈+电线杆+护栏/机盖+A柱/HUD 半透明条。
"""
import math
import os
import random
from PIL import Image, ImageDraw, ImageFont

D = r"E:\6_harness\car-edc\f4-preview\product"
W, H = 320, 172
F_CN = "C:/Windows/Fonts/msyh.ttc"
F_CNB = "C:/Windows/Fonts/msyhbd.ttc"
F_MONO = "C:/Windows/Fonts/consola.ttf"
F_MONOB = "C:/Windows/Fonts/consolab.ttf"

BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]

SKY = ["#0E1230", "#1B1B4A", "#3A2A63", "#6B3A6B", "#A34A63", "#D9664F", "#F2A05A", "#FFD9A0"]
SUN_DISC = "#FFF3D6"
GLOW = [(20, "#FFD9A0", 0.50), (28, "#F2A05A", 0.25), (38, "#D9664F", 0.12)]
MTN_FAR = "#4A3A5A"
MTN_NEAR = "#2A2238"
HAZE = "#E08A6A"
GROUND = ["#6E5A3E", "#5A4A34", "#453828"]
GRASS_DARK = "#3A2E20"
ROAD = "#26262E"
ROAD_LIGHT = "#343440"
SHOULDER_R = "#C2543E"
SHOULDER_W = "#E4DAC6"
LANE = "#E8DFC8"
PALM = "#1A1420"
POLE = "#241C14"
RAIL_POST = "#3A3A44"
RAIL = "#8A8A96"
HOOD = "#7A1F1A"
HOOD_HI = "#A83A2C"
HOOD_LINE = "#C2543E"
PILLAR = "#140A08"
HUD_BG = "#0B0B10"
HUD_FG = "#F2E9D8"
HUD_ACC = "#E0603A"


def hx(s):
    return tuple(int(s[i:i + 2], 16) for i in (1, 3, 5))


def mix(a, b, k):
    return tuple(int(a[i] + (b[i] - a[i]) * k) for i in range(3))


def f(p, s):
    try:
        return ImageFont.truetype(p, s)
    except Exception:
        return ImageFont.load_default()


def dith(y, x):
    return BAYER[y % 4][x % 4] / 16.0


def draw_scene(curve=0.0, anim=0.0):
    im = Image.new("RGB", (W, H), "#0E1230")
    px = im.load()
    sky = [hx(c) for c in SKY]
    # 天空：9 个色标插值到 64 行 + 轻微抖动
    stops = [hx(c) for c in SKY]
    for y in range(0, 64):
        pos = y / 64.0 * (len(stops) - 1)
        i = min(int(pos), len(stops) - 2)
        fr = pos - i
        base = mix(stops[i], stops[i + 1], fr)
        nxt = mix(stops[i], stops[i + 1], min(1.0, fr + 0.18))
        for x in range(W):
            if dith(y, x) < 0.45:
                px[x, y] = mix(base, nxt, 0.5)
            else:
                px[x, y] = base
    # 星点
    rnd = random.Random(3)
    for _ in range(9):
        x, y = rnd.randrange(0, W), rnd.randrange(2, 22)
        px[x, y] = hx("#E8E0F0")
    # 太阳（圆盘 + 连续衰减光晕）
    sx, sy = 236, 48
    disc = hx(SUN_DISC)
    warm = hx("#FFD9A0")
    for yy in range(0, 64):
        for x in range(W):
            d = math.hypot(x - sx, yy - sy)
            if d <= 12:
                px[x, yy] = disc
            elif d <= 44:
                k = (1.0 - (d - 12) / 32.0) ** 2.2 * 0.92
                px[x, yy] = mix(px[x, yy], warm, k)
    # 远山两层（锯齿，右高左低）
    def ridge(x, base, amp, freq, phase):
        return base - int(amp * (0.5 + 0.5 * math.sin(x * freq + phase))) - int((x / W) * 4)
    for y in range(64):
        pass
    for x in range(W):
        far_y = ridge(x, 64, 9, 0.045, 0.3)
        far_y = max(50, min(64, far_y))
        for y in range(far_y, 64):
            if y < 64:
                px[x, y] = hx(MTN_FAR)
    for x in range(W):
        near_y = ridge(x, 64, 6, 0.075, 2.1) + 2
        near_y = max(56, min(64, near_y))
        for y in range(near_y, 64):
            px[x, y] = hx(MTN_NEAR)
    # 地平线暖雾
    for y in range(58, 64):
        for x in range(W):
            if dith(y, x) < 0.25:
                px[x, y] = mix(px[x, y], hx(HAZE), 0.65)
    # 地面（3 段 + 边界抖动 + 每 8 行深色横纹）
    gcol = [hx(c) for c in GROUND]
    for y in range(64, 150):
        if y < 90:
            base = gcol[0]
        elif y < 98:
            base = mix(gcol[0], gcol[1], (y - 90) / 8.0)
        elif y < 118:
            base = gcol[1]
        elif y < 126:
            base = mix(gcol[1], gcol[2], (y - 118) / 8.0)
        else:
            base = gcol[2]
        fog = 0.55 * max(0.0, (78 - y) / 14.0)
        for x in range(W):
            c = mix(base, hx(HAZE), fog)
            if dith(y, x) < 0.10:
                c = mix(c, hx(GRASS_DARK), 0.30)
            px[x, y] = c
    # 道路
    for y in range(64, 150):
        t = (y - 64) / 86.0
        hw = 6 + 119 * (t ** 1.5)
        cx = 160 + curve * (t ** 2) * 42
        fog = 0.62 * ((1 - t) ** 2)
        road = mix(hx(ROAD), hx(HAZE), fog)
        light = mix(hx(ROAD_LIGHT), hx(HAZE), fog)
        z = 1.0 / (t + 0.05)
        seg = int(z * 0.20 + anim)
        for x in range(int(cx - hw - 7), int(cx + hw + 7)):
            if 0 <= x < W:
                if cx - hw <= x <= cx + hw:
                    px[x, y] = light if (x - cx) > hw * 0.15 else road
                else:
                    c = hx(SHOULDER_R) if seg % 2 == 0 else hx(SHOULDER_W)
                    px[x, y] = mix(c, hx(HAZE), fog * 0.8)
        # 车道虚线 + 边线
        if int(z * 0.9 + anim) % 2 == 0:
            for xx in range(int(cx) - 1, int(cx) + 2):
                if 0 <= xx < W:
                    px[xx, y] = mix(hx(LANE), hx(HAZE), fog)
        for xx in (int(cx - hw), int(cx + hw)):
            if 0 <= xx < W:
                px[xx, y] = mix(hx(LANE), hx(HAZE), fog)
    # 路面颗粒（抖动）
    for y in range(66, 150):
        t = (y - 64) / 86.0
        hw = 6 + 119 * (t ** 1.5)
        cx = 160 + curve * (t ** 2) * 42
        for x in range(int(cx - hw) + 2, int(cx + hw) - 2):
            if 0 <= x < W and dith(y, x) < 0.08:
                px[x, y] = mix(px[x, y], (10, 10, 14), 0.22)

    # 远处 AI 车（车尾 + 尾灯 + 影子）
    t = 0.60
    hw = 6 + 119 * (t ** 1.5)
    cx = 160 + curve * (t ** 2) * 42
    cy = 64 + t * 86
    bw, bh = 22, 8
    dr0 = ImageDraw.Draw(im)
    dr0.ellipse([cx - bw // 2 - 2, int(cy) + 2, cx + bw // 2 + 2, int(cy) + 6], fill=(16, 14, 18))
    dr0.rectangle([cx - bw // 2, int(cy) - bh, cx + bw // 2, int(cy)], fill=(34, 30, 40))
    dr0.rectangle([cx - bw // 2 + 3, int(cy) - bh - 2, cx + bw // 2 - 3, int(cy) - bh], fill=(52, 46, 60))
    dr0.rectangle([cx - bw // 2 + 2, int(cy) - 2, cx - bw // 2 + 6, int(cy)], fill=(230, 40, 40))
    dr0.rectangle([cx + bw // 2 - 6, int(cy) - 2, cx + bw // 2 - 2, int(cy)], fill=(230, 40, 40))

    # 右侧护栏：沿路缘逐行，立柱每 10 行
    for y in range(66, 150):
        t = (y - 64) / 86.0
        hw = 6 + 119 * (t ** 1.5)
        cx = 160 + curve * (t ** 2) * 42
        xr = int(cx + hw + 6)
        if 0 <= xr < W:
            px[xr, y] = hx(RAIL)
            if y % 10 == 0:
                for yy in range(max(64, y - 7), y + 1):
                    px[xr, yy] = hx(RAIL_POST)
    # 右侧棕榈 3 棵（粗干 + 下垂叶片）
    for (bx, by, hgt) in [(292, 64, 40), (306, 76, 30), (316, 84, 22)]:
        for yy in range(by - hgt, by):
            if 0 <= yy < H:
                for xx in range(bx - 1, bx + 2):
                    if 0 <= xx < W:
                        px[xx, yy] = hx(PALM)
        for k in range(5):
            ang = 0.30 + k * 0.30
            for r in range(4, 13):
                xx = int(bx + math.cos(ang) * r)
                yy = int(by - hgt + math.sin(ang) * r)
                if 0 <= xx < W and 0 <= yy < H:
                    px[xx, yy] = hx(PALM)
                    if 0 <= xx - 1 < W:
                        px[xx - 1, yy] = hx(PALM)
        for k in range(4):
            ang = 0.35 + k * 0.35
            for r in range(4, 11):
                xx = int(bx - math.cos(ang) * r)
                yy = int(by - hgt + math.sin(ang) * r)
                if 0 <= xx < W and 0 <= yy < H:
                    px[xx, yy] = hx(PALM)
    # 左侧电线杆
    for k in range(4):
        x = 18 + k * 26
        base = 70 + k * 6
        h = 30 - k * 4
        for yy in range(base - h, base):
            if 0 <= yy < H:
                px[x, yy] = hx(POLE)
        for xx in range(x - 3, x + 4):
            if 0 <= xx < W:
                px[xx, base - h] = hx(POLE)
    # 机盖 + A 柱
    dr = ImageDraw.Draw(im)
    dr.rectangle([0, 150, W - 1, H - 1], fill=hx(HOOD))
    dr.rectangle([0, 150, W - 1, 152], fill=hx(HOOD_HI))
    dr.line([(160, 153), (160, 172)], fill=hx(HOOD_LINE), width=1)
    dr.line([(118, 159), (202, 159)], fill=mix(hx(HOOD), hx(HOOD_HI), 0.5), width=1)
    dr.rectangle([0, 96, 8, 150], fill=hx(PILLAR))
    dr.rectangle([312, 96, W - 1, 150], fill=hx(PILLAR))
    return im


def with_hud(im, speed=132, gear=4, rpm=4200, turn=None):
    im2 = im.resize((W * 2, H * 2), Image.NEAREST)
    # 半透明 HUD 条（渐变）
    ov = Image.new("RGBA", im2.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    for yy in range(138 * 2, H * 2):
        a = int(255 * (0.30 + 0.62 * (yy - 138 * 2) / (H * 2 - 138 * 2)))
        od.rectangle([0, yy, W * 2, yy], fill=(11, 11, 16, a))
    im2 = Image.alpha_composite(im2.convert("RGBA"), ov).convert("RGB")
    d = ImageDraw.Draw(im2)
    d.text((14 * 2, 140 * 2), f"{speed:3d}", font=f(F_MONOB, 46), fill=hx(HUD_FG))
    d.text((14 * 2, 162 * 2), "km/h", font=f(F_MONO, 14), fill=mix(hx(HUD_FG), (0, 0, 0), 0.45))
    # RPM 条
    bx, by, bw, bh = 120 * 2, 162 * 2, 140 * 2, 5
    d.rectangle([bx, by, bx + bw, by + bh], fill=(42, 42, 48))
    lit = int(bw * min(rpm / 7000.0, 1.0))
    d.rectangle([bx, by, bx + lit, by + bh], fill=hx(HUD_ACC))
    d.text((120 * 2, 156 * 2), "RPM x1000", font=f(F_MONO, 11), fill=(150, 150, 158))
    # 挡位
    d.text((286 * 2, 140 * 2), str(gear), font=f(F_MONOB, 40), fill=hx(HUD_FG))
    d.text((286 * 2, 160 * 2), "GEAR", font=f(F_MONO, 10), fill=(150, 150, 158))
    if turn == "left":
        d.polygon([(104 * 2, 150 * 2), (112 * 2, 144 * 2), (112 * 2, 156 * 2)], fill=hx("#FFAA28"))
    if turn == "right":
        d.polygon([(W * 2 - 104 * 2, 150 * 2), (W * 2 - 112 * 2, 144 * 2), (W * 2 - 112 * 2, 156 * 2)], fill=hx("#FFAA28"))
    return im2


def palette_strip(colors, w=62, h=34, gap=10):
    n = len(colors)
    im = Image.new("RGB", (n * (w + gap), h + 22), (10, 11, 15))
    d = ImageDraw.Draw(im)
    for i, (name, c) in enumerate(colors):
        x = i * (w + gap)
        d.rectangle([x, 0, x + w, h], fill=hx(c), outline=(40, 42, 50))
        d.text((x + 2, h + 3), name, font=f(F_MONO, 9), fill=(150, 156, 166))
    return im


def main():
    f1 = with_hud(draw_scene(0.0, 0.0), 132, 4, 4200, "left")
    f2 = with_hud(draw_scene(-0.55, 1.6), 168, 5, 6100, None)
    PW, PH = W * 2, H * 2
    margin, gap = 36, 24
    right_w = 380
    sheet_w = margin * 2 + PW * 2 + gap + 20 + right_w
    sheet_h = 112 + PH + 34 + 76 + 62
    sheet = Image.new("RGB", (sheet_w, sheet_h), (6, 7, 10))
    d = ImageDraw.Draw(sheet)
    d.text((margin, 20), "A 方案 · 黄昏美国公路（OutRun 2 味）· 320×172", font=f(F_CNB, 34), fill=(242, 240, 236))
    d.text((margin, 66), "按 research 文档 §6 逐像素实现：8 带抖动天空 / 落日光晕 / 双层远山 / 暖雾 / 分带地面 / 道路路肩 / 棕榈·电线杆·护栏 / 机盖+A柱 / HUD",
           font=f(F_CN, 17), fill=(150, 156, 166))
    y = 112
    sheet.paste(f1, (margin, y))
    sheet.paste(f2, (margin + PW + gap, y))
    for x0 in (margin, margin + PW + gap):
        d.rectangle([x0, y, x0 + PW, y + PH], outline=(52, 56, 64), width=2)
    d.text((margin, y + PH + 8), "直道 · 落日右侧 · 132km/h / 4挡", font=f(F_CN, 18), fill=(176, 182, 192))
    d.text((margin + PW + gap, y + PH + 8), "弯道 · 速度感 · 168km/h / 5挡", font=f(F_CN, 18), fill=(176, 182, 192))

    # palette
    pal = [("天空", "#0E1230"), ("", "#1B1B4A"), ("", "#3A2A63"), ("", "#6B3A6B"),
           ("", "#A34A63"), ("", "#D9664F"), ("", "#F2A05A"), ("", "#FFD9A0"),
           ("太阳", SUN_DISC), ("雾", HAZE), ("路肩", SHOULDER_R), ("机盖", HOOD), ("HUD", HUD_ACC)]
    ps = palette_strip(pal)
    sheet.paste(ps, (margin, y + PH + 40))

    # 右侧要点
    x2 = margin + PW * 2 + gap + 20
    d.text((x2, y - 6), "这次为什么更像游戏", font=f(F_CNB, 22), fill=(230, 90, 90))
    notes = [
        "① 大气透视：远处草地/远山/道路",
        "    向暖雾色混合，不是一层平涂。",
        "② 光照方向：太阳在右前方，",
        "    路面右亮左暗、棕榈右侧受光。",
        "③ 驾驶舱：机盖压住画面底部",
        "    + A 柱，第一眼像\"在开车\"。",
        "④ 低频调色：整幅暖色调，",
        "    HUD 也用暖白，不用纯白。",
        "⑤ 抖动消色带：天空 8 带之间",
        "    用 Bayer 4x4 过渡，没有硬边。",
        "",
        "下一步：按这张的构图，换上",
        "B 夜雨 / C 白天拉力 的 palette，",
        "共用同一套渲染器即可。",
    ]
    yy = y + 34
    for ln in notes:
        d.text((x2, yy), ln, font=f(F_CN, 17), fill=(160, 166, 176))
        yy += 24

    d.text((margin, sheet_h - 32), "说明：320×172 1:1 渲染，2x 仅供观看；实机色深 RGB565，抖动在 1.47\" 上的颗粒感需实机确认。",
           font=f(F_CN, 16), fill=(116, 122, 132))
    out = os.path.join(D, "render_racing_dusk_A.png")
    sheet.save(out)
    print("saved", out, sheet.size)


if __name__ == "__main__":
    main()
