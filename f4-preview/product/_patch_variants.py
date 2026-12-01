# -*- coding: utf-8 -*-
p = r"E:\6_harness\car-edc\f4-preview\product\render_racing_variants.py"
s = open(p, encoding="utf-8").read()

# 1) 调色板不要压住说明文字
old = 'sheet.paste(pal_strip(pal["ABC"[i]]), (x, sheet_top + PH + 34))'
new = 'sheet.paste(pal_strip(pal["ABC"[i]]), (x, sheet_top + PH + 38 + 3 * 22 + 6))'
assert old in s
s = s.replace(old, new)

# 2) C：积云改成多层椭圆，山脉加一层
old = """    # 积云
    for (cx, cy, w) in [(50, 20, 52), (150, 12, 64), (245, 24, 46)]:
        for x in range(max(0, cx - w // 2), min(W, cx + w // 2)):
            rel = (x - cx) / (w / 2.0)
            top = cy - int(10 * math.sqrt(max(0.0, 1 - rel * rel))) - 2
            for y in range(top, cy + 5):
                if 0 <= y < H:
                    px[x, y] = hx("#F2F6FA")
            for y in range(cy + 3, cy + 7):
                if 0 <= y < H:
                    px[x, y] = hx("#C8D8E2")
    # 远山 + 中景树林
    for x in range(W):
        fy = 58 - int(10 * (0.5 + 0.5 * math.sin(x * 0.04 + 0.4)))
        for y in range(fy, 60):
            px[x, y] = mix(hx("#A8BFA8"), hx("#DDEFF2"), 0.25)
    for x in range(W):
        if int(x / 7) % 3 == 0:
            ty = 64 - 8 - (x * 7) % 5
            for y in range(ty, 66):
                px[x, y] = hx("#6E8570")
"""
new = """    # 积云：每朵 3~5 个椭圆叠出蓬松感
    clouds = [(52, 26, [(0, 0, 26, 9), (-18, 2, 18, 7), (16, 3, 16, 6), (-4, -5, 14, 6)]),
              (152, 18, [(0, 0, 30, 10), (-22, 3, 20, 7), (20, 3, 18, 6), (-2, -6, 16, 6)]),
              (246, 30, [(0, 0, 22, 8), (-15, 3, 16, 6), (14, 3, 14, 5)])]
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
"""
assert old in s
s = s.replace(old, new)

# 3) B：城市剪影更高、霓虹加光晕、湿反光更强
old = """    for x in range(W):
        h1 = 10 + abs(int(6 * math.sin(x * 0.06))) + rnd.randrange(0, 4)
        for y in range(70 - h1, 70):
            px[x, y] = hx("#0A0E18")
    for x in range(W):
        h2 = 6 + abs(int(4 * math.sin(x * 0.11 + 1))) + rnd.randrange(0, 3)
        for y in range(70 - h2, 70):
            px[x, y] = hx("#05070C")
"""
new = """    for x in range(W):
        h1 = 16 + abs(int(10 * math.sin(x * 0.05))) + rnd.randrange(0, 5)
        for y in range(70 - h1, 70):
            px[x, y] = hx("#0A0E18")
        if h1 > 22 and x % 5 == 0:
            px[x, 70 - h1 + 3] = hx("#FF8A2B")
    for x in range(W):
        h2 = 9 + abs(int(6 * math.sin(x * 0.13 + 1))) + rnd.randrange(0, 3)
        for y in range(70 - h2, 70):
            px[x, y] = hx("#05070C")
"""
assert old in s
s = s.replace(old, new)

old = """    # 霓虹牌
    for (x, y, w, h, c) in [(268, 56, 8, 14, "#FF2E88"), (280, 58, 8, 12, "#29E0E6"), (44, 58, 7, 10, "#8A4DFF")]:
        for xx in range(x, x + w):
            for yy in range(y, y + h):
                if 0 <= xx < W and 0 <= yy < H:
                    px[xx, yy] = hx(c)
"""
new = """    # 霓虹牌 + 光晕
    for (x, y, w, h, c) in [(268, 50, 8, 16, "#FF2E88"), (280, 54, 8, 12, "#29E0E6"), (44, 54, 7, 12, "#8A4DFF")]:
        for xx in range(x, x + w):
            for yy in range(y, y + h):
                if 0 <= xx < W and 0 <= yy < H:
                    px[xx, yy] = hx(c)
        for yy in range(max(0, y - 4), min(H, y + h + 4)):
            for xx in range(max(0, x - 4), min(W, x + w + 4)):
                if not (x <= xx < x + w and y <= yy < y + h) and dith(yy, xx) < 0.18:
                    px[xx, yy] = mix(px[xx, yy], hx(c), 0.55)
"""
assert old in s
s = s.replace(old, new)

old = """        for (fx, c, dens) in [(0.13, "#29E0E6", 0.14), (0.83, "#FF2E88", 0.13), (0.50, "#FF8A2B", 0.08)]:
            bw = max(2, int(10 * (1 - t * 0.6)))
            gx = int(40 + (W - 80) * fx + curve * (t ** 2) * 30)
            for xx in range(gx - bw // 2, gx + bw // 2):
                if int(cx - hw) <= xx <= int(cx + hw) and 0 <= xx < W and dith(y, xx) < dens:
                    px[xx, y] = hx(c)
"""
new = """        for (fx, c, dens) in [(0.13, "#29E0E6", 0.24), (0.83, "#FF2E88", 0.22), (0.50, "#FF8A2B", 0.12)]:
            bw = max(2, int(12 * (1 - t * 0.55)))
            gx = int(40 + (W - 80) * fx + curve * (t ** 2) * 30)
            for xx in range(gx - bw // 2, gx + bw // 2):
                if int(cx - hw) <= xx <= int(cx + hw) and 0 <= xx < W and dith(y, xx) < dens:
                    px[xx, y] = mix(px[xx, y], hx(c), 0.85)
"""
assert old in s
s = s.replace(old, new)
open(p, "w", encoding="utf-8").write(s)
print("patched")
