"""_patch_tplv3c.py - final layout pass for make_template_v3.py."""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(HERE, "make_template_v3.py")
s = io.open(p, encoding="utf-8").read()


def sub(old, new):
    global s
    assert old in s, old[:80]
    s = s.replace(old, new, 1)


# header lines: keep the 34.5 dim clear of the text block
sub('''    pg.text(20.0, 31.0, "用途：剪下拿在手里比握感、比拇指到拨轮/微动的位置；1:1 校核屏窗与甲板开口", 5.6)''',
    '''    pg.text(20.0, 27.5, "用途：剪下拿在手里比握感、比拇指到拨轮/微动的位置；1:1 校核屏窗与甲板开口", 5.6)''')
sub('''    pg.dim_h(px(P["SCR_CX"] - P["WIN_W"] / 2), px(P["SCR_CX"] + P["WIN_W"] / 2),
             py(H) - 5.0, "34.5 屏窗")''',
    '''    pg.dim_h(px(P["SCR_CX"] - P["WIN_W"] / 2), px(P["SCR_CX"] + P["WIN_W"] / 2),
             py(H) - 2.6, "34.5 屏窗", 5.2)''')

# side view: label the port block below the profile, total thickness on the right
sub('''    pg.text(px(y0) - 1.0, py(z1) - 1.2, "USB-C 9.0x3.5", 4.8, C_GRN,
            "right")''',
    '''    pg.text(px(0.0), py(0.0) + 3.6, "USB-C 9.0x3.5 / 开关 13x6（左壁）", 4.8,
            C_TXT)''')
sub('''    pg.text(px(y1) + 1.2, py(z1) + 0.4, "电源开关 13x6", 4.8, C_DIM)''',
    '''''')
sub('''    pg.dim_v(py(D), py(0), px(H) + 5.0, "22.0")''',
    '''    pg.dim_v(py(D), py(0), px(H) + 4.0, "")
    pg.text(px(H) + 6.0, py(D / 2.0) + 1.0, "22.0", 5.6, C_DIM)''')

io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("patched", p)
