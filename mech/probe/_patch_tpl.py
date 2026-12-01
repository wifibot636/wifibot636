import io
import sys

p = r"E:\6_harness\car-edc\mech\make_template_v031.py"
s = io.open(p, encoding="utf-8").read()
rep = [
    ('    dimh(P["BAT_X"], P["BAT_X"] + P["BAT_W"], P["BAT_Y"] - 2.0, "40.0")\n', ''),
    ('    pg.txt(FX, FY + H + 13.0, ', '    pg.txt(FX, FY + H + 10.5, '),
    ('    badge(pg, 7, FX + W + 8.5, ', '    badge(pg, 7, FX + W + 13.0, '),
    ('    badge(pg, 8, FX + W + 8.5, ', '    badge(pg, 8, FX + W + 13.0, '),
    ('TX, TY = 150.0, 30.0', 'TX, TY = 190.0, 30.0'),
    ('    ly = 84.0\n', '    ly = 86.0\n'),
    ('    block(20, 150, "', '    block(20, 146, "'),
]
for a, b in rep:
    if a not in s:
        print("MISS:", a[:70])
        continue
    s = s.replace(a, b)
io.open(p, "w", encoding="utf-8").write(s)
print("patched ok")
