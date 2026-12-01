import io
import os

p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                 "make_template_v3_2.py")
s = io.open(p, encoding="utf-8").read()
rep = [
    ('    pg.text(px(20.5), py(18.0) + 4.6, "z18（PCB 面）", size=4.2, col=C_DIM)\n', ''),
    ('    pg.text(px(20.5), py(22.0) - 1.2, "z22（前面板）", size=4.2, col=C_DIM)\n', ''),
    ('    pg.text(px(2.9), py(18.4), "底条 1.5 厚", size=4.2, col=C_HOLE)\n', ''),
    ('    pg.text(px(5.2), py(21.0) + 1.2, "拨盘 Ø14.5（z20–22）", size=4.2, col=C_TXT)\n', ''),
    ('    pg.text(px(16.6), py(21.4), "屏框 y16.5（间隙 0.55）", size=4.0, col=C_DIM)\n', ''),
]
for a, b in rep:
    n = s.count(a)
    if n != 1:
        print("WARN", n, repr(a[:60]))
    s = s.replace(a, b)
# conclusion text gains the full caption (z labels etc.)
s = s.replace(
    '"左：底条 z18–19.5（前壳凸边）；上：拨盘 z20–22。盘底与底条顶间隙 0.5mm；"',
    '"左：底条 z18–19.5（前壳凸边）；上：拨盘 Ø14.5 z20–22（盘底 z20）。盘底与底条顶间隙 0.5mm；"')
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("ok")
