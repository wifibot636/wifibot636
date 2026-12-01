import io
import os

p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                 "make_template_v3_2.py")
s = io.open(p, encoding="utf-8").read()
rep = [
    ('pg.dim_h(fx(0), fx(W), fy(0) - 7.0, "60.0")',
     'pg.dim_h(fx(0), fx(W), fy(0) - 7.0, "60.0", size=4.8)'),
    ('pg.dim_v(fy(0), fy(H), fx(0) - 9.0, "40.0")',
     'pg.dim_v(fy(0), fy(H), fx(0) - 9.0, "40.0", size=4.8)'),
    ('pg.dim_h(fx(12.75), fx(47.25), FY - 4.0, "34.5 屏窗")',
     'pg.dim_h(fx(12.75), fx(47.25), FY - 4.0, "34.5 屏窗", size=4.6)'),
    ('pg.dim_v(fy(18.0), fy(36.5), fx(W) + 6.0, "18.5")',
     'pg.dim_v(fy(18.0), fy(36.5), fx(W) + 6.0, "18.5", size=4.6)'),
    ('pg.dim_h(fx(0), fx(DIAL_CX), FY - 7.5, "51.0 盘心")',
     'pg.dim_h(fx(0), fx(DIAL_CX), FY - 8.6, "51.0 盘心", size=4.6)'),
    ('pg.dim_v(fy(0), fy(DIAL_CY), fx(W) + 11.0, "8.7")',
     'pg.dim_v(fy(0), fy(DIAL_CY), fx(W) + 11.0, "8.7", size=4.6)'),
    ('pg.text(px(20.5), py(18.0) - 1.0, "z18（PCB 面）", size=4.2, col=C_DIM)',
     'pg.text(px(20.5), py(18.0) + 4.6, "z18（PCB 面）", size=4.2, col=C_DIM)'),
    ('pg.text(px(20.5), py(22.0) - 1.0, "z22（前面板）", size=4.2, col=C_DIM)',
     'pg.text(px(20.5), py(22.0) - 1.2, "z22（前面板）", size=4.2, col=C_DIM)'),
    ('    nx, ny = 148.0, 136.0', '    nx, ny = 148.0, 142.0'),
]
for a, b in rep:
    n = s.count(a)
    if n != 1:
        print("WARN", n, repr(a[:60]))
    s = s.replace(a, b)
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("ok")
