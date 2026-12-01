# -*- coding: utf-8 -*-
p = r"E:\6_harness\car-edc\f4-preview\product\render_racing_variants.py"
s = open(p, encoding="utf-8").read()

# B：城市剪影改成方块楼群
old = """    for x in range(W):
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
new = """    bx = 0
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
"""
assert old in s
s = s.replace(old, new)

# C：云改成宽扁的平底云
old = """    clouds = [(52, 26, [(0, 0, 26, 9), (-18, 2, 18, 7), (16, 3, 16, 6), (-4, -5, 14, 6)]),
              (152, 18, [(0, 0, 30, 10), (-22, 3, 20, 7), (20, 3, 18, 6), (-2, -6, 16, 6)]),
              (246, 30, [(0, 0, 22, 8), (-15, 3, 16, 6), (14, 3, 14, 5)])]"""
new = """    clouds = [(58, 22, [(0, 0, 44, 6), (-22, 4, 22, 4), (20, 4, 20, 4), (-6, -4, 20, 5)]),
              (168, 16, [(0, 0, 52, 7), (-26, 5, 26, 4), (24, 5, 24, 4), (-4, -5, 22, 5)]),
              (262, 28, [(0, 0, 36, 5), (-18, 3, 18, 4), (16, 3, 16, 4)])]"""
assert old in s
s = s.replace(old, new)
open(p, "w", encoding="utf-8").write(s)
print("patched2")
