"""_patch_rv3.py - one-shot label/leader placement tweaks for render_v3.py."""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(HERE, "render_v3.py")
s = io.open(p, encoding="utf-8").read()


def sub(old, new):
    global s
    assert old in s, old[:70]
    s = s.replace(old, new, 1)


sub('((30, 20.5, 20.5), "屏模块 40x22x2.5", (-30, -8)),',
    '((30, 20.5, 20.5), "屏模块 40x22x2.5", (-34, -2)),')
sub('((20, 8.0, 18.0), "半开放甲板：PCB 直接当甲板\\n四周 1.5mm 凸边，SMT 在背面", (-16, -16)),',
    '((20, 8.0, 18.0), "半开放甲板：PCB 直接当甲板\\n四周 1.5mm 凸边，SMT 在背面", (2, -18)),')
sub('((0.0, 8.5, 18.0), "USB-C 16P 开口 9.0x3.5\\n（左侧壁，插头让位）", (-16, -24)),',
    '((0.0, 8.5, 18.0), "USB-C 16P 开口 9.0x3.5\\n（左侧壁，插头让位）", (-26, -26)),')
sub('((0.0, 14.0, 17.5), "电源开关 13x6", (-22, -30)),',
    '((0.0, 14.0, 17.5), "电源开关 13x6", (-30, -14)),')
sub('((0.5, 6.5, 17.7), "USB-C 9.0x3.5", (8, -7)),',
    '((0.5, 6.5, 17.7), "USB-C 9.0x3.5", (20, -13)),')
sub('((0.5, 14.0, 17.5), "电源开关 13x6", (8, 5)),',
    '((0.5, 14.0, 17.5), "电源开关 13x6", (8, 6)),')
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("patched", p)
