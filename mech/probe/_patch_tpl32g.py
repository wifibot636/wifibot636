import io
import os

p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                 "make_template_v3_2.py")
s = io.open(p, encoding="utf-8").read()
rep = [
    ('pg.dim_h(fx(0), fx(DIAL_CX), fy(0) - 3.4, "51.0 盘心")',
     'pg.dim_h(fx(0), fx(DIAL_CX), FY - 7.5, "51.0 盘心")'),
    ("MX, MY, MSC = 22.0, 132.0, 0.5", "MX, MY, MSC = 22.0, 164.0, 0.5"),
    ('prg := ', 'prg := '),
    ('("7", "左壁：USB-C 9.0x3.5（z16-19.5）+ 电源开关 13x6（z15.5-19.5）"),',
     '("7", "左壁：USB-C 9.0x3.5 + 电源开关 13x6（z 见侧视）"),'),
    ("        yy = ly + 5.4 + i * 4.9", "        yy = ly + 5.6 + i * 5.0"),
    ("pg.text(kx, ky + 5.4 + i * 4.9, sline, size=4.6, col=C_TXT)",
     "pg.text(kx, ky + 5.4 + i * 5.6, sline, size=4.4, col=C_TXT)"),
    ("pg.text(nx, ny + 5.4 + i * 4.9, sline, size=4.4, col=C_TXT)",
     "pg.text(nx, ny + 5.6 + i * 5.2, sline, size=4.4, col=C_TXT)"),
]
for a, b in rep:
    if a == b:
        continue
    n = s.count(a)
    if n != 1:
        print("WARN", n, repr(a[:60]))
    s = s.replace(a, b)
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("ok")
