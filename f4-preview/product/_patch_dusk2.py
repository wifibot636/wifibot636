# -*- coding: utf-8 -*-
p = r"E:\6_harness\car-edc\f4-preview\product\render_racing_dusk_A.py"
s = open(p, encoding="utf-8").read()

# 1) 太阳：连续衰减光晕
old = """    # 太阳（圆盘 + 平滑多层光晕）
    sx, sy = 236, 48
    disc = hx(SUN_DISC)
    for yy in range(0, 64):
        for x in range(W):
            d = math.hypot(x - sx, yy - sy)
            if d <= 13:
                px[x, yy] = disc
            elif d <= 21:
                px[x, yy] = mix(px[x, yy], hx("#FFD9A0"), 0.62)
            elif d <= 30:
                px[x, yy] = mix(px[x, yy], hx("#F2A05A"), 0.38)
            elif d <= 42:
                px[x, yy] = mix(px[x, yy], hx("#D9664F"), 0.18)
"""
new = """    # 太阳（圆盘 + 连续衰减光晕）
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
"""
assert old in s
s = s.replace(old, new)

# 2) 棕榈：更粗的树干 + 明显下垂叶片
old = """    # 右侧棕榈 3 棵
    for (bx, by, hgt) in [(292, 64, 40), (306, 76, 30), (316, 84, 22)]:
        for yy in range(by - hgt, by):
            if 0 <= yy < H:
                px[bx, yy] = hx(PALM)
        for k in range(5):
            for xx in range(bx - 8 + k * 3, bx + 1):
                yy = by - hgt + 2 + k
                if 0 <= xx < W and 0 <= yy < H:
                    px[xx, yy] = hx(PALM)
"""
new = """    # 右侧棕榈 3 棵（粗干 + 下垂叶片）
    for (bx, by, hgt) in [(292, 64, 40), (306, 76, 30), (316, 84, 22)]:
        for yy in range(by - hgt, by):
            if 0 <= yy < H:
                for xx in range(bx - 1, bx + 2):
                    if 0 <= xx < W:
                        px[xx, yy] = hx(PALM)
        for k in range(5):
            ang = -1.9 + k * 0.95
            for r in range(3, 11):
                xx = int(bx + math.cos(ang) * r)
                yy = int(by - hgt + math.sin(ang) * r * 0.55)
                if 0 <= xx < W and 0 <= yy < H:
                    px[xx, yy] = hx(PALM)
                    if 0 <= xx - 1 < W:
                        px[xx - 1, yy] = hx(PALM)
"""
assert old in s
s = s.replace(old, new)

# 3) 路面噪声 + 远处 AI 车（插在护栏绘制后）
old = """    # 右侧护栏：沿路缘逐行，立柱每 10 行"""
new = """    # 路面颗粒（抖动）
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

    # 右侧护栏：沿路缘逐行，立柱每 10 行"""
assert old in s
s = s.replace(old, new)
open(p, "w", encoding="utf-8").write(s)
print("patched2")
