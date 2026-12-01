import io
import os

p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                 "make_template_v3_2.py")
s = io.open(p, encoding="utf-8").read()
rep = [
    ("    doc = fitz.open()\n    page = doc.new_page(width=PAGE_W * MM, height=PAGE_H * MM)\n    pg = Page(page)\n",
     "    doc = fitz.open()\n    pg = Page(doc)\n"),
    ('    pg.badge(1, fx(SCR_CX), fy(SCR_CY + WIN_H / 2) + 6.2, "1")',
     "    pg.badge(1, fx(SCR_CX), fy(SCR_CY + WIN_H / 2) + 6.2)"),
    ('    pg.badge(2, fx(DIAL_CX), fy(DIAL_CY) - 10.8, "2")',
     "    pg.badge(2, fx(DIAL_CX), fy(DIAL_CY) - 10.8)"),
    ('    pg.badge(3, fx(24.0), fy(12.5) - 5.6, "3")',
     "    pg.badge(3, fx(24.0), fy(12.5) - 5.6)"),
    ('    pg.badge(4, fx(36.0), fy(12.5) - 5.6, "4")',
     "    pg.badge(4, fx(36.0), fy(12.5) - 5.6)"),
    ('    pg.badge(5, fx(14.0), fy(7.0) - 5.4, "5")',
     "    pg.badge(5, fx(14.0), fy(7.0) - 5.4)"),
    ('    pg.badge(6, fx(34.0), fy(6.0) - 5.4, "6")',
     "    pg.badge(6, fx(34.0), fy(5.9) - 5.4)"),
    ('    pg.badge(7, fx(0.0) - 3.2, fy(USBC[2]), "7")',
     "    pg.badge(7, fx(0.0) - 3.2, fy(USBC[2]))"),
    ('    pg.badge(8, fx(4.7), fy(36.0) - 5.0, "8")',
     "    pg.badge(8, fx(4.7), fy(36.0) - 5.0)"),
    ("        pg.badge(int(n), lx + 2.2, yy + 0.9, n, r=1.9, size=4.6)",
     "        pg.badge(int(n), lx + 2.2, yy + 0.9, 1.9)"),
]
for a, b in rep:
    n = s.count(a)
    if n != 1:
        print("WARN", n, repr(a[:70]))
    s = s.replace(a, b)
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("patched")
