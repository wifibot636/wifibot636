"""_patch_rv31.py - add white label backgrounds in the V3.1 side view."""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(HERE, "render_v3_1.py")
s = io.open(p, encoding="utf-8").read()
BB = ' bbox=dict(facecolor="white", alpha=0.82, edgecolor="none", pad=0.8)'
pairs = [
    ('        ax.text(20.0, 10.4, "拨盘 Ø14.5 平贴（板下 4mm，缘露 3mm）",\n'
     '                fontsize=4.9, color="#b3261e", ha="center", va="bottom")',
     '        ax.text(20.0, 10.4, "拨盘 Ø14.5 平贴（板下 4mm，缘露 3mm）",\n'
     '                fontsize=4.9, color="#b3261e", ha="center", va="bottom",'
     + BB + ')'),
    ('        ax.text(11.6, 17.8, "USB-C 9.0x3.5", fontsize=4.7, color="#0b6e4f",\n'
     '                ha="left", va="center")',
     '        ax.text(11.6, 17.8, "USB-C 9.0x3.5", fontsize=4.7, color="#0b6e4f",\n'
     '                ha="left", va="center",' + BB + ')'),
    ('        ax.text(12.6, 3.6, "电源开关 13x6", fontsize=4.7, color="#7d4f00",\n'
     '                ha="left", va="center")',
     '        ax.text(12.6, 3.6, "电源开关 13x6", fontsize=4.7, color="#7d4f00",\n'
     '                ha="left", va="center",' + BB + ')'),
    ('        ax.text(max(RGB_YS) + 1.4, 21.7, "RGB 3xØ1.8 @y19/21/23", fontsize=4.5,\n'
     '                color="#7b2cbf", ha="left", va="center")',
     '        ax.text(max(RGB_YS) + 1.4, 21.7, "RGB 3xØ1.8 @y19/21/23", fontsize=4.5,\n'
     '                color="#7b2cbf", ha="left", va="center",' + BB + ')'),
]
for old, new in pairs:
    assert old in s, old[:60]
    s = s.replace(old, new)
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("patched", p)
