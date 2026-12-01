# -*- coding: utf-8 -*-
p = r"E:\6_harness\car-edc\f4-preview\product\render_racing_dusk_A.py"
s = open(p, encoding="utf-8").read()

# 1) 天空：16 段插值 + 抖动，减弱色带
old = """    # 天空 8 带 + 带内 Bayer 抖动
    for y in range(0, 64):
        band = y // 8
        frac = (y % 8) / 8.0
        c1 = sky[min(band, 7)]
        c2 = sky[min(band + 1, 7)]
        for x in range(W):
            c = c1 if dith(y, x) > frac else c2
            px[x, y] = c
"""
new = """    # 天空：9 个色标插值到 64 行 + 轻微抖动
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
"""
assert old in s
s = s.replace(old, new)

# 2) 棕榈叶片：向下垂的扇形
old = """        for k in range(5):
            ang = -1.9 + k * 0.95
            for r in range(3, 11):
                xx = int(bx + math.cos(ang) * r)
                yy = int(by - hgt + math.sin(ang) * r * 0.55)
                if 0 <= xx < W and 0 <= yy < H:
                    px[xx, yy] = hx(PALM)
                    if 0 <= xx - 1 < W:
                        px[xx - 1, yy] = hx(PALM)
"""
new = """        for k in range(5):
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
"""
assert old in s
s = s.replace(old, new)
open(p, "w", encoding="utf-8").write(s)
print("patched3")
