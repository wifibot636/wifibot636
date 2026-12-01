import io
import os

p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                 "make_template_v3_2.py")
s = io.open(p, encoding="utf-8").read()

# ---- replace the dimension/badge tail of draw_top ----
i0 = s.index("    # dimensions\n")
i1 = s.index("def draw_mirror(")
new_tail = '''    # ---- dimensions (kept outside / clear of the parts) ----
    pg.dim_h(fx(0), fx(W), fy(0) - 7.0, "60.0")
    pg.dim_v(fy(0), fy(H), fx(0) - 9.0, "40.0")
    pg.dim_h(fx(12.75), fx(47.25), FY - 4.0, "34.5 屏窗")
    pg.dim_v(fy(18.0), fy(36.5), fx(W) + 6.0, "18.5")
    pg.dim_h(fx(0), fx(DIAL_CX), fy(0) - 3.4, "51.0 盘心")
    pg.dim_v(fy(0), fy(DIAL_CY), fx(W) + 11.0, "8.7")
    # dial diameter: leader from the disc edge to the left
    pg.line(fx(DIAL_CX - DIAL_R), fy(DIAL_CY), fx(DIAL_CX - DIAL_R) - 6.0,
            fy(DIAL_CY) + 1.6, C_DIM, 0.3)
    pg.text(fx(DIAL_CX - DIAL_R) - 10.0, fy(DIAL_CY) + 2.2, "Ø14.5", size=5.0,
            col=C_DIM)
    pg.text(fx(30.0), fy(3.6), "甲板开口 55x14", size=4.8, col=C_TXT)
    pg.text(fx(24.0), fy(10.6), "开关间距 20.0", size=4.8, col=C_TXT)
    for nm, px, py, _k in KEYS:
        pg.text(fx(px), fy(py) + (3.9 if py > 6.0 else -4.2), nm.split()[0],
                size=5.0, col=C_HOLE)
    for nm, px, py in TACTS:
        pg.text(fx(px), fy(py) - 3.9, nm.split()[0], size=5.0, col=C_HOLE)

    # badges
    pg.badge(1, fx(SCR_CX), fy(SCR_CY) + WIN_H / 2 + 6.0)
    pg.badge(2, fx(DIAL_CX), fy(DIAL_CY) + DIAL_R + 5.4)
    pg.badge(3, fx(24.0), fy(12.5) + 4.0)
    pg.badge(4, fx(36.0), fy(12.5) + 4.0)
    pg.badge(5, fx(14.0), fy(7.0) + 6.0)
    pg.badge(6, fx(34.0), fy(5.9) - 6.0)
    pg.badge(7, fx(0.0) - 3.4, fy(USBC[2] + 9.0))
    pg.badge(8, fx(4.7), fy(36.0) + 5.2)


'''
s = s[:i0] + new_tail + s[i1:]

# ---- fix text block line spacing (chinese glyph cell ~ size) ----
s = s.replace("yy = ly + 4.6 + i * 3.6", "yy = ly + 5.4 + i * 5.0")
s = s.replace("pg.text(kx, ky + 4.8 + i * 3.5, sline, size=4.8, col=C_TXT)",
              "pg.text(kx, ky + 5.4 + i * 5.0, sline, size=4.6, col=C_TXT)")
s = s.replace("pg.text(nx, ny + 4.8 + i * 3.3, sline, size=4.8, col=C_TXT)",
              "pg.text(nx, ny + 5.4 + i * 5.0, sline, size=4.6, col=C_TXT)")
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("patched dims + line spacing")
