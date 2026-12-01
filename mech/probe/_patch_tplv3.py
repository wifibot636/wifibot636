"""_patch_tplv3.py - layout fixes for make_template_v3.py."""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(HERE, "make_template_v3.py")
s = io.open(p, encoding="utf-8").read()


def sub(old, new):
    global s
    assert old in s, old[:70]
    s = s.replace(old, new, 1)


# 1) drop the back-shell battery/speaker hidden outlines (front template noise)
sub('''    # speaker + battery hidden outlines (back shell)
    pg.circle(px(P["SPK_CX"]), py(P["SPK_CY"]), P["SPK_D"] / 2.0, C_REF, 0.3,
              dash="[2 1] 0")
    pg.rect(px(P["BAT_CX"] - P["BAT_W"] / 2), py(P["BAT_CY"] + P["BAT_H"] / 2),
            px(P["BAT_CX"] + P["BAT_W"] / 2), py(P["BAT_CY"] - P["BAT_H"] / 2),
            C_REF, 0.3, dash="[4 1.5] 0")''',
    '''    # back-shell screw posts (hidden)
    for (sx, sy) in P["POST_XY"]:
        pg.circle(px(sx), py(sy), 3.0, C_REF, 0.25, dash="[2 1.5] 0")''')

# 2) move the microswitch pitch dim up, badge 6 into the deck
sub('''    pg.dim_h(px(P["MSW_XY"][0][0]), px(P["MSW_XY"][1][0]),
             py(P["DECK_Y0"]) + 3.6, "32.0 微动中心距", 5.4)''',
    '''    pg.dim_h(px(P["MSW_XY"][0][0]), px(P["MSW_XY"][1][0]),
             py(11.3), "32.0 微动中心距", 5.4)''')
sub('    pg.badge(6, px(W / 2), py(P["DECK_Y0"]) + 1.0, 1.8)',
    '    pg.badge(6, px(W / 2), py(9.6), 1.8)')

# 3) stack table at 2x vertical scale so the labels fit
sub('''    tx, tw = 168.0, 8.0
    pg.text(tx + tw / 2.0, sy - 6.0, "z 层叠（后→前）", 6.0, C_TXT, "center")
    for name, z0, z1 in STACK:
        y0 = py(z1)
        y1 = py(z0)
        pg.rect(tx, y0, tx + tw, y1, C_OUT, 0.3)
        pg.line(tx + tw + 0.8, (y0 + y1) / 2.0, tx + tw + 3.0, (y0 + y1) / 2.0,
                C_REF, 0.3)
        pg.text(tx + tw + 4.0, (y0 + y1) / 2.0 + 0.9,
                "%s  %.1f–%.1f" % (name, z0, z1), 5.0, C_TXT)''',
    '''    tx, tw, sc = 168.0, 8.0, 2.2
    top = sy - 2.0
    pg.text(tx + tw / 2.0, sy - 7.0, "z 层叠 2.2:1（后→前，mm）", 5.8, C_TXT,
            "center")
    for name, z0, z1 in STACK:
        y0 = top + (D - z1) * sc
        y1 = top + (D - z0) * sc
        pg.rect(tx, y0, tx + tw, y1, C_OUT, 0.3)
        pg.line(tx + tw + 0.8, (y0 + y1) / 2.0, tx + tw + 3.0, (y0 + y1) / 2.0,
                C_REF, 0.3)
        pg.text(tx + tw + 4.0, (y0 + y1) / 2.0 + 0.9,
                "%s  %.1f–%.1f" % (name, z0, z1), 5.0, C_TXT)''')

# 4) side-view port labels: move out of the rectangles
sub('''    pg.text(px(y0), py(z0) + 2.0, "USB-C", 4.8, C_GRN)''',
    '''    pg.text(px(y0) - 1.0, py(z1) - 1.2, "USB-C 9.0x3.5", 4.8, C_GRN,
            "right")''')
sub('''    pg.text(px(y1) + 1.0, py(z1) + 1.0, "电源开关", 4.8, C_DIM)''',
    '''    pg.text(px(y1) + 1.2, py(z1) + 0.4, "电源开关 13x6", 4.8, C_DIM)''')

io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("patched", p)
