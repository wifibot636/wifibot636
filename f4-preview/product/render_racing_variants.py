# -*- coding: utf-8 -*-
"""赛车画面三风格对比：A 黄昏 / B 夜雨 / C 白天拉力（320×172，2x 预览）
A 复用 render_racing_dusk_A.py 的绘制；B/C 按 research-racing-visual-v1.md §6 图2/图3 实现。
"""
import math
import os
import random
import sys

from PIL import Image, ImageDraw, ImageFont

D = r"E:\6_harness\car-edc\f4-preview\product"
sys.path.insert(0, D)
import render_racing_dusk_A as A

W, H = 320, 172
F_CN = "C:/Windows/Fonts/msyh.ttc"
F_CNB = "C:/Windows/Fonts/msyhbd.ttc"
F_MONO = "C:/Windows/Fonts/consola.ttf"
F_MONOB = "C:/Windows/Fonts/consolab.ttf"

BAYER = A.BAYER


def f(p, s):
    try:
        return ImageFont.truetype(p, s)
    except Exception:
        return ImageFont.load_default()


def hx(s):
    return A.hx(s)


def mix(a, b, k):
    return A.mix(a, b, k)


def dith(y, x):
    return A.dith(y, x)


# ---------------- B 夜雨 ----------------
def draw_b(curve=0.0, anim=0.0):
    im = Image.new("RGB", (W, H), "#05060E")
    px = im.load()
    sky = [hx(c) for c in ["#05060E", "#0A1024", "#12203A", "#2A3A5A"]]
    for y in range(0, 70):
        pos = y / 70.0 * 3
        i = min(int(pos), 2)
        fr = pos - i
        base = mix(sky[i], sky[i + 1], fr)
        for x in range(W):
            px[x, y] = base
    # 稀疏星
    rnd = random.Random(7)
    for _ in range(18):
        x, y = rnd.randrange(W), rnd.randrange(1, 30)
        px[x, y] = hx("#4A5A7A")
    # 雨云
    for (cx, cy, w) in [(70, 22, 80), (200, 14, 90), (290, 26, 60)]:
        for x in range(max(0, cx - w // 2), min(W, cx + w // 2)):
            for y in range(cy, cy + 5):
                if 0 <= y < H and dith(y, x) < 0.5:
                    px[x, y] = hx("#0E1830")
    # 城市剪影：远/近 + 窗灯
    rnd = random.Random(11)
    bx = 0
    while bx < W:
        bw = rnd.randrange(8, 18)
        h1 = rnd.randrange(12, 30)
        for x in range(bx, min(W, bx + bw)):
            for y in range(70 - h1, 70):
                px[x, y] = hx("#0A0E18")
        for k in range(rnd.randrange(2, 5)):
            wx = bx + rnd.randrange(1, max(2, bw - 2))
            wy = 70 - h1 + rnd.randrange(2, max(3, h1 - 2))
            px[wx, wy] = hx(["#FF8A2B", "#29E0E6", "#FF2E88"][rnd.randrange(3)])
        bx += bw + rnd.randrange(2, 6)
    bx = 0
    while bx < W:
        bw = rnd.randrange(6, 12)
        h2 = rnd.randrange(6, 16)
        for x in range(bx, min(W, bx + bw)):
            for y in range(70 - h2, 70):
                px[x, y] = hx("#05070C")
        bx += bw + rnd.randrange(1, 4)
    cols = ["#FF8A2B", "#29E0E6", "#FF2E88"]
    for _ in range(40):
        x = rnd.randrange(W)
        y = 70 - rnd.randrange(2, 9)
        px[x, y] = hx(cols[rnd.randrange(3)])
    # 霓虹牌 + 光晕
    for (x, y, w, h, c) in [(268, 50, 8, 16, "#FF2E88"), (280, 54, 8, 12, "#29E0E6"), (44, 54, 7, 12, "#8A4DFF")]:
        for xx in range(x, x + w):
            for yy in range(y, y + h):
                if 0 <= xx < W and 0 <= yy < H:
                    px[xx, yy] = hx(c)
        for yy in range(max(0, y - 4), min(H, y + h + 4)):
            for xx in range(max(0, x - 4), min(W, x + w + 4)):
                if not (x <= xx < x + w and y <= yy < y + h) and dith(yy, xx) < 0.18:
                    px[xx, yy] = mix(px[xx, yy], hx(c), 0.55)
    # 雨丝（斜 75°，随 anim 下移循环）
    rnd = random.Random(5)
    for _ in range(46):
        x0 = rnd.randrange(-10, W + 10)
        y0 = (rnd.randrange(H) + int(anim * 34)) % H
        for k in range(6):
            x = x0 - k
            y = y0 + k * 2
            if 0 <= x < W and 0 <= y < H and dith(y, x) < 0.6:
                px[x, y] = hx("#9FB0C0")
    # 道路
    for y in range(70, 150):
        t = (y - 70) / 80.0
        hw = 5 + 120 * (t ** 1.5)
        cx = 160 + curve * (t ** 2) * 42
        base = mix(hx("#101218"), hx("#2A3A5A"), 0.30 * ((1 - t) ** 2))
        for x in range(int(cx - hw - 8), int(cx + hw + 8)):
            if 0 <= x < W:
                px[x, y] = base
        # 车道虚线
        z = 1.0 / (t + 0.05)
        if int(z * 0.9 + anim) % 2 == 0:
            for xx in range(int(cx) - 1, int(cx) + 2):
                if 0 <= xx < W:
                    px[xx, y] = hx("#3A5A7A")
        # 湿反光带
        for (fx, c, dens) in [(0.13, "#29E0E6", 0.24), (0.83, "#FF2E88", 0.22), (0.50, "#FF8A2B", 0.12)]:
            bw = max(2, int(12 * (1 - t * 0.55)))
            gx = int(40 + (W - 80) * fx + curve * (t ** 2) * 30)
            for xx in range(gx - bw // 2, gx + bw // 2):
                if int(cx - hw) <= xx <= int(cx + hw) and 0 <= xx < W and dith(y, xx) < dens:
                    px[xx, y] = mix(px[xx, y], hx(c), 0.85)
    # 车灯锥
    for (x0, x1) in [(120, 150), (200, 178)]:
        for y in range(95, 172):
            t = (y - 95) / 77.0
            xa = int(x1 + (x0 - x1) * t)
            xb = int(x1 + 6 + (x0 + 6 - x1) * t)
            for x in range(xa, xb):
                if 0 <= x < W and dith(y, x) < 0.14:
                    px[x, y] = hx("#FFE7B0")
    # AI 车
    dt = ImageDraw.Draw(im)
    dt.rectangle([150, 88, 176, 104], fill=hx("#20242E"))
    dt.rectangle([154, 84, 172, 88], fill=hx("#2A3040"))
    for xx in (152, 171):
        dt.rectangle([xx, 100, xx + 3, 103], fill=hx("#FF4040"))
    dt.ellipse([150, 104, 176, 108], fill=(8, 8, 12))
    # 护栏
    for y in range(70, 150):
        t = (y - 70) / 80.0
        hw = 5 + 120 * (t ** 1.5)
        cx = 160 + curve * (t ** 2) * 42
        xr = int(cx + hw + 7)
        if 0 <= xr < W:
            px[xr, y] = hx("#2A3040")
    # 驾驶舱
    dt.rectangle([0, 150, W - 1, H - 1], fill=hx("#14161E"))
    dt.rectangle([0, 150, W - 1, 151], fill=hx("#2A3040"))
    dt.arc([10, 150, 130, 230], 200, 320, fill=hx("#3A4450"), width=2)
    dt.arc([180, 150, 310, 230], 220, 340, fill=hx("#3A4450"), width=2)
    dt.rectangle([0, 96, 8, 150], fill=hx("#0A0C12"))
    dt.rectangle([312, 96, W - 1, 150], fill=hx("#0A0C12"))
    return im


# ---------------- C 白天拉力 ----------------
def draw_c(curve=0.0, anim=0.0):
    im = Image.new("RGB", (W, H), "#7FB6D9")
    px = im.load()
    sky = [hx(c) for c in ["#4E86B8", "#7FB6D9", "#B8DCEA", "#DDEFF2"]]
    for y in range(0, 60):
        pos = y / 60.0 * 3
        i = min(int(pos), 2)
        fr = pos - i
        base = mix(sky[i], sky[i + 1], fr)
        for x in range(W):
            if dith(y, x) < 0.35:
                px[x, y] = mix(base, mix(sky[i], sky[i + 1], min(1, fr + 0.2)), 0.5)
            else:
                px[x, y] = base
    # 积云：每朵 3~5 个椭圆叠出蓬松感
    clouds = [(58, 22, [(0, 0, 44, 6), (-22, 4, 22, 4), (20, 4, 20, 4), (-6, -4, 20, 5)]),
              (168, 16, [(0, 0, 52, 7), (-26, 5, 26, 4), (24, 5, 24, 4), (-4, -5, 22, 5)]),
              (262, 28, [(0, 0, 36, 5), (-18, 3, 18, 4), (16, 3, 16, 4)])]
    for (cx, cy, blobs) in clouds:
        for (dx, dy, w, h) in blobs:
            for x in range(max(0, cx + dx - w), min(W, cx + dx + w)):
                for y in range(max(0, cy + dy - h), min(H, cy + dy + h)):
                    if ((x - cx - dx) / w) ** 2 + ((y - cy - dy) / h) ** 2 <= 1.0:
                        px[x, y] = hx("#F2F6FA")
        for x in range(max(0, cx - 30), min(W, cx + 30)):
            for y in range(cy + 6, cy + 10):
                if 0 <= y < H and dith(y, x) < 0.6:
                    px[x, y] = hx("#C8D8E2")
    # 远山两层 + 中景树线
    for x in range(W):
        fy1 = 58 - int(12 * (0.5 + 0.5 * math.sin(x * 0.032 + 0.4)))
        for y in range(fy1, 60):
            px[x, y] = mix(hx("#B6C9B8"), hx("#DDEFF2"), 0.35)
    for x in range(W):
        fy2 = 61 - int(7 * (0.5 + 0.5 * math.sin(x * 0.061 + 2.1)))
        for y in range(fy2, 63):
            px[x, y] = mix(hx("#8FA593"), hx("#DDEFF2"), 0.20)
    for x in range(W):
        if int(x / 5) % 2 == 0:
            th = 3 + (x * 7) % 4
            ty = 63 - th
            for y in range(ty, 64):
                px[x, y] = hx("#6E8570")
            if 0 <= x - 1 < W:
                px[x - 1, ty + 1] = hx("#3E5A34")
    # 地面：干草
    for y in range(60, 148):
        base = mix(hx("#8C7B4E"), hx("#6B5B3A"), max(0.0, min(1.0, (y - 90) / 58.0)))
        for x in range(W):
            c = base
            if dith(y, x) < 0.10:
                c = mix(c, hx("#A89463"), 0.5)
            if y % 16 == 0 and dith(y, x) < 0.25:
                c = mix(c, hx("#3A2E20"), 0.4)
            px[x, y] = c
    # 道路：砂石
    for y in range(64, 150):
        t = (y - 64) / 86.0
        hw = 6 + 119 * (t ** 1.5)
        cx = 160 + curve * (t ** 2) * 42
        for x in range(int(cx - hw - 4), int(cx + hw + 4)):
            if not (0 <= x < W):
                continue
            base = mix(hx("#8A8172"), hx("#DDEFF2"), 0.28 * ((1 - t) ** 2))
            if abs(x - cx) < hw * 0.22 or abs(x - cx - hw * 0.45) < 3 + 5 * t:
                base = mix(base, hx("#5E564A"), 0.55)
            if dith(y, x) < 0.10:
                base = mix(base, hx("#5E564A"), 0.4)
            px[x, y] = base
        # 路桩
        z = 1.0 / (t + 0.05)
        for sgn in (-1, 1):
            xp = int(cx + sgn * (hw + 3))
            if 0 <= xp < W:
                px[xp, y] = hx("#E8E8E8") if int(z * 0.25 + anim) % 2 == 0 else hx("#C8452E")
    # 左侧木护栏
    for y in range(72, 150):
        t = (y - 72) / 78.0
        hw = 6 + 119 * ((64 + 86 * t - 64) / 86.0) ** 1.5
        cx = 160 + curve * ((64 + 86 * t - 64) / 86.0) ** 2 * 42
        xr = int(cx - hw - 9)
        if 0 <= xr < W:
            for xx in range(xr - 1, xr + 2):
                if 0 <= xx < W:
                    px[xx, y] = hx("#7A5A3A")
    # 尘土带
    for y in range(64, 82):
        for x in range(W):
            if dith(y, x) < 0.20:
                px[x, y] = mix(px[x, y], hx("#D8C9A8"), 0.6)
    # 驾驶舱（白车红条）
    dt = ImageDraw.Draw(im)
    dt.rectangle([0, 150, W - 1, H - 1], fill=hx("#DDE4EA"))
    dt.polygon([(0, 150), (W - 1, 150), (W - 1, 154), (0, 154)], fill=hx("#C8D2DC"))
    dt.rectangle([140, 150, 148, 172], fill=hx("#D93A2E"))
    dt.line([(0, 159), (W - 1, 159)], fill=hx("#C8D2DC"), width=1)
    dt.rectangle([0, 96, 8, 150], fill=hx("#C8D2DC"))
    dt.rectangle([312, 96, W - 1, 150], fill=hx("#C8D2DC"))
    return im


# ---------------- HUD ----------------
def with_hud(im, speed, gear, rpm, fg="#F2E9D8", accent="#E0603A", bar="#0B0B10", turn=None):
    im2 = im.resize((W * 2, H * 2), Image.NEAREST)
    ov = Image.new("RGBA", im2.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    for yy in range(138 * 2, H * 2):
        a = int(255 * (0.30 + 0.62 * (yy - 138 * 2) / (H * 2 - 138 * 2)))
        od.rectangle([0, yy, W * 2, yy], fill=hx(bar) + (a,))
    im2 = Image.alpha_composite(im2.convert("RGBA"), ov).convert("RGB")
    d = ImageDraw.Draw(im2)
    d.text((14 * 2, 140 * 2), f"{speed:3d}", font=f(F_MONOB, 46), fill=hx(fg))
    d.text((14 * 2, 162 * 2), "km/h", font=f(F_MONO, 14), fill=mix(hx(fg), (0, 0, 0), 0.45))
    bx, by, bw, bh = 120 * 2, 162 * 2, 140 * 2, 5
    d.rectangle([bx, by, bx + bw, by + bh], fill=(42, 42, 48))
    lit = int(bw * min(rpm / 7000.0, 1.0))
    d.rectangle([bx, by, bx + lit, by + bh], fill=hx(accent))
    d.text((120 * 2, 156 * 2), "RPM x1000", font=f(F_MONO, 11), fill=(150, 150, 158))
    d.text((286 * 2, 140 * 2), str(gear), font=f(F_MONOB, 40), fill=hx(fg))
    d.text((286 * 2, 160 * 2), "GEAR", font=f(F_MONO, 10), fill=(150, 150, 158))
    if turn == "left":
        d.polygon([(104 * 2, 150 * 2), (112 * 2, 144 * 2), (112 * 2, 156 * 2)], fill=hx("#FFAA28"))
    if turn == "right":
        d.polygon([(W * 2 - 104 * 2, 150 * 2), (W * 2 - 112 * 2, 144 * 2), (W * 2 - 112 * 2, 156 * 2)], fill=hx("#FFAA28"))
    return im2


def pal_strip(colors, w=40, h=26, gap=4):
    im = Image.new("RGB", (len(colors) * (w + gap), h), (8, 9, 12))
    d = ImageDraw.Draw(im)
    for i, c in enumerate(colors):
        x = i * (w + gap)
        d.rectangle([x, 0, x + w, h - 1], fill=hx(c), outline=(40, 42, 50))
    return im


def main():
    fa = A.with_hud(A.draw_scene(0.0, 0.0), 132, 4, 4200, "left")
    fb = with_hud(draw_b(0.0, 0.0), 168, 5, 6100, fg="#DCE8F0", accent="#29E0E6", bar="#06070C")
    fc = with_hud(draw_c(0.0, 0.0), 121, 3, 5200, fg="#F4F4F0", accent="#D93A2E", bar="#14161A")

    PW, PH = W * 2, H * 2
    gap = 18
    margin = 34
    sheet_w = margin * 2 + PW * 3 + gap * 2
    sheet_top = 104
    note_h = 190
    sheet_h = sheet_top + PH + 58 + note_h + 96
    sheet = Image.new("RGB", (sheet_w, sheet_h), (6, 7, 10))
    d = ImageDraw.Draw(sheet)
    d.text((margin, 18), "A / B / C 三种画风对比（320×172 实机分辨率，2x 预览）", font=f(F_CNB, 32), fill=(240, 238, 234))
    d.text((margin, 60), "同一套渲染器 + 三套 palette：A 黄昏美国公路（OutRun 2）/ B 夜雨霓虹（NFS Underground）/ C 白天拉力（Sega Rally）",
           font=f(F_CN, 16), fill=(150, 156, 166))

    frames = [(fa, "A · 黄昏美国公路", "#E0603A",
               ["天空 9 色标 + 抖动、太阳连续光晕", "暖雾+大气透视、棕榈剪影", "机盖暗红 + A 柱，HUD 暖白"]),
              (fb, "B · 夜雨霓虹", "#29E0E6",
               ["城市剪影+窗灯+霓虹牌", "湿面纵向色带反光、车灯锥", "雨丝/雨刮、黑位不死黑"]),
              (fc, "C · 白天拉力", "#D93A2E",
               ["积云+远山雾化+中景树", "砂石路/车辙/尘土带/木护栏", "白车机盖红条，日光高对比"])]
    for i, (fr, name, acc, notes) in enumerate(frames):
        x = margin + i * (PW + gap)
        sheet.paste(fr, (x, sheet_top))
        d.rectangle([x, sheet_top, x + PW, sheet_top + PH], outline=(52, 56, 64), width=2)
        d.text((x, sheet_top + PH + 8), name, font=f(F_CNB, 20), fill=hx(acc))
        yy = sheet_top + PH + 38
        for ln in notes:
            d.text((x, yy), "· " + ln, font=f(F_CN, 15), fill=(168, 174, 184))
            yy += 22
        pal = {"A": ["#0E1230", "#3A2A63", "#A34A63", "#D9664F", "#F2A05A", "#FFD9A0", "#E08A6A", "#7A1F1A"],
               "B": ["#05060E", "#12203A", "#2A3A5A", "#FF2E88", "#29E0E6", "#8A4DFF", "#FF8A2B", "#14161E"],
               "C": ["#4E86B8", "#B8DCEA", "#DDEFF2", "#A8BFA8", "#8C7B4E", "#756C5E", "#C8452E", "#D93A2E"]}
        sheet.paste(pal_strip(pal["ABC"[i]]), (x, sheet_top + PH + 38 + 3 * 22 + 6))

    # 底部：贴图层方案
    y0 = sheet_top + PH + 58 + note_h - 40
    d.line([(margin, y0 - 12), (sheet_w - margin, y0 - 12)], fill=(36, 38, 46), width=1)
    d.text((margin, y0), "关于“背景贴图”：可行的最优解是 2.5D 四层", font=f(F_CNB, 24), fill=(232, 96, 96))
    cols = [
        ("① 静态背景层（贴图）", "天空/远山/城市/棕榈预渲染成图存 Flash，场景切换时画一次；RGB565 320×64≈40KB，8bit 索引 20KB，RLE 后约 12~20KB/套。"),
        ("② 动态道路层", "每帧只刷 y≈60~172：分段透视 + 预计算行表；320×112 约 69KB，24Mbit 下约 23fps；改成 8 行带+DMA 可到 30fps。"),
        ("③ 精灵层", "AI 车/路牌/灯锥用预渲染小图 blit，避免逐像素画；每帧 <2KB。"),
    ]
    cw = (sheet_w - margin * 2 - 24) // 3
    for i, (head, body) in enumerate(cols):
        x = margin + i * (cw + 12)
        d.text((x, y0 + 38), head, font=f(F_CNB, 18), fill=(226, 174, 120))
        # 简单换行
        line, yy = "", y0 + 66
        for ch in body:
            if d.textlength(line + ch, font=f(F_CN, 14)) > cw - 8:
                d.text((x, yy), line, font=f(F_CN, 14), fill=(160, 166, 176))
                line, yy = ch, yy + 20
            else:
                line += ch
        if line:
            d.text((x, yy), line, font=f(F_CN, 14), fill=(160, 166, 176))

    out = os.path.join(D, "render_racing_abc.png")
    sheet.save(out)
    print("saved", out, sheet.size)


if __name__ == "__main__":
    main()
