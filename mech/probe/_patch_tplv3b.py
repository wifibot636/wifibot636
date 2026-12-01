"""_patch_tplv3b.py - second layout pass for make_template_v3.py."""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(HERE, "make_template_v3.py")
s = io.open(p, encoding="utf-8").read()


def sub(old, new):
    global s
    assert old in s, old[:80]
    s = s.replace(old, new, 1)


# 1) clip the PCB reference to the deck aperture (less noise under the bezel)
sub('''    # PCB outline (the deck itself, 55 x 35)
    pg.rect(px(W / 2 - P["PCB_W"] / 2), py(H / 2 + P["PCB_H"] / 2),
            px(W / 2 + P["PCB_W"] / 2), py(H / 2 - P["PCB_H"] / 2),
            C_PCB, 0.3, dash="[3 1.5] 0")''',
    '''    # PCB outline, shown only where it forms the deck (the rest sits under the bezel)
    pg.rect(px(W / 2 - P["PCB_W"] / 2), py(P["DECK_Y1"]),
            px(W / 2 + P["PCB_W"] / 2), py(P["DECK_Y0"]),
            C_PCB, 0.3, dash="[3 1.5] 0")''')

# 2) skip labels of very thin stack rows (0.3 mm gap row was overlapping)
sub('''        pg.text(tx + tw + 4.0, (y0 + y1) / 2.0 + 0.9,
                "%s  %.1f–%.1f" % (name, z0, z1), 5.0, C_TXT)''',
    '''        if (z1 - z0) >= 1.0:
            pg.text(tx + tw + 4.0, (y0 + y1) / 2.0 + 0.9,
                    "%s  %.1f–%.1f" % (name, z0, z1), 5.0, C_TXT)''')

# 3) give the third header line a bit more room
sub('''    pg.text(20.0, 29.0, "用途：剪下拿在手里比握感、比拇指到拨轮/微动的位置；1:1 校核屏窗与甲板开口", 5.6)''',
    '''    pg.text(20.0, 31.0, "用途：剪下拿在手里比握感、比拇指到拨轮/微动的位置；1:1 校核屏窗与甲板开口", 5.6)''')

io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("patched", p)
