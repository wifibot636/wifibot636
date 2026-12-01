# -*- coding: utf-8 -*-
p = r"E:\6_harness\car-edc\f4-preview\product\render_racing_dusk_A.py"
s = open(p, encoding="utf-8").read()

# 1) 太阳光晕：改成平滑混色
old_sun = """    # 太阳（圆盘 + 三层光晕）
    sx, sy = 236, 48
    disc = hx(SUN_DISC)
    for yy in range(0, 64):
        for x in range(W):
            d = math.hypot(x - sx, yy - sy)
            if d <= 14:
                px[x, yy] = disc
            elif d <= 38:
                for r, col, dens in GLOW:
                    if d <= r and dith(yy, x) < dens:
                        px[x, yy] = hx(col)
                        break
"""
new_sun = """    # 太阳（圆盘 + 平滑多层光晕）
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
assert old_sun in s
s = s.replace(old_sun, new_sun)

# 2) 地面：平滑分段 + 远处向雾色过渡
old_gnd = """    gcol = [hx(c) for c in GROUND]
    for y in range(64, 150):
        if y < 96:
            base = gcol[0] if y < 92 else mix(gcol[0], gcol[1], (y - 92) / 4.0)
            base = mix(gcol[0], gcol[1], max(0.0, min(1.0, (y - 92) / 4.0)))
        elif y < 124:
            base = mix(gcol[1], gcol[2], max(0.0, min(1.0, (y - 120) / 4.0)))
        else:
            base = gcol[2]
        for x in range(W):
            c = base
            if dith(y, x) < 0.10:
                c = mix(c, hx(GRASS_DARK), 0.35)
            px[x, y] = c
"""
new_gnd = """    gcol = [hx(c) for c in GROUND]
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
"""
assert old_gnd in s
s = s.replace(old_gnd, new_gnd)

# 3) 路肩条纹：solid 且更长；护栏沿路缘
old_shoulder = """        z = 1.0 / (t + 0.05)
        seg = int(z * 0.55 + anim)
        for x in range(int(cx - hw - 7), int(cx + hw + 7)):
            if 0 <= x < W:
                if cx - hw <= x <= cx + hw:
                    px[x, y] = light if (x - cx) > hw * 0.15 else road
                else:
                    c = hx(SHOULDER_R) if seg % 2 == 0 else hx(SHOULDER_W)
                    px[x, y] = mix(c, hx(HAZE), fog * 0.8)
"""
new_shoulder = """        z = 1.0 / (t + 0.05)
        seg = int(z * 0.20 + anim)
        for x in range(int(cx - hw - 7), int(cx + hw + 7)):
            if 0 <= x < W:
                if cx - hw <= x <= cx + hw:
                    px[x, y] = light if (x - cx) > hw * 0.15 else road
                else:
                    c = hx(SHOULDER_R) if seg % 2 == 0 else hx(SHOULDER_W)
                    px[x, y] = mix(c, hx(HAZE), fog * 0.8)
"""
assert old_shoulder in s
s = s.replace(old_shoulder, new_shoulder)

old_rail = """    # 右侧护栏（立柱 + 横梁）
    for k in range(8):
        y = 70 + k * 9
        x = 286 + int(2 * k)
        h = 5 + k * 2
        for yy in range(y - h, y):
            if 0 <= yy < H:
                px[x, yy] = hx(RAIL_POST)
        for xx in range(282 + int(2 * k), 296):
            if 0 <= xx < W:
                px[xx, y] = hx(RAIL)
"""
new_rail = """    # 右侧护栏：沿路缘逐行，立柱每 10 行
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
"""
assert old_rail in s
s = s.replace(old_rail, new_rail)

# 4) 调色板标签：宽一点、字体小一点
s = s.replace('def palette_strip(colors, w=58, h=38, gap=6):', 'def palette_strip(colors, w=62, h=34, gap=10):')
s = s.replace('d.text((x + 2, h + 2), name, font=f(F_MONO, 10), fill=(150, 156, 166))',
              'd.text((x + 2, h + 3), name, font=f(F_MONO, 9), fill=(150, 156, 166))')
open(p, "w", encoding="utf-8").write(s)
print("patched")
