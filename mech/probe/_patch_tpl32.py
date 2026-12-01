import io
import os

p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                 "make_template_v3_2.py")
s = io.open(p, encoding="utf-8").read()
rep = [
    ("the brake switch moves to (34, 6)",
     "the brake switch moves to (34, 5.9)"),
    (",\n         C_HA if False else C_REF, 0.3)\n", ")\n"),
    ('fy(0) - 2.4, "51.45 盘心")', 'fy(0) - 2.4, "51.0 盘心")'),
    ('fx(W) + 8.0, "8.25")', 'fx(W) + 8.0, "8.7")'),
    ("pg.circle(mx(8.55), my(8.25), DIAL_R * MSC, C_OUT, 0.45)",
     "pg.circle(mx(9.0), my(8.7), DIAL_R * MSC, C_OUT, 0.45)"),
    ("盘心 (8.55, 8.25)；油门 (46,7)、刹车 (26,6)",
     "盘心 (9.0, 8.7)；油门 (46,7)、刹车 (26,5.9)"),
    ("拨轮盘心 (51.45, 8.25)：盘 Ø14.5、厚 2、盘底 z20、盘顶 z22",
     "拨轮盘心 (51.0, 8.7)：盘 Ø14.5、厚 2、盘底 z20、盘顶 z22；盘缘 x43.75-58.25"),
    ("DIAL CENTRE case (51.45, 8.25) - disc D14.5, top z22",
     "DIAL CENTRE case (51.0, 8.7) - disc D14.5 x43.75-58.25, top z22"),
    ("盘缘距屏框 1.0 / 距右壁 1.3",
     "盘缘距屏框 0.55 / 距右壁内面 0.25 / 距底条 0.5(z)"),
]
for a, b in rep:
    n = s.count(a)
    if n != 1:
        print("WARN", n, repr(a[:60]))
    s = s.replace(a, b)
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("patched", p)
