# -*- coding: utf-8 -*-
"""_fix_fpc_fold_v43.py - tidy the v4.3 fold figure."""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(HERE, "make_fpc_fold_v43.py")
s = io.open(p, encoding="utf-8").read()


def sub(old, new):
    global s
    assert old in s, "NOT FOUND: " + old[:60]
    s = s.replace(old, new, 1)


sub('ax.text(44.6, (PANEL_Z0 + PANEL_Z1) / 2, "面板 1.56\\n(z19.40-20.96)", color="white",\n        fontsize=7.2, va="center")',
    'ax.text(44.6, 20.15, "面板 1.56 z19.40-20.96", color="white", fontsize=7.0, va="center")')
sub('ax.text(44.15, 20.05, "可容层数 = floor((3.0-0.3)/1.9)+1 = 2\\n→ 约 2×2.0 + 2 个半圆 ≈ 6.5-7 mm",\n        fontsize=7.0, color="#b26a00")',
    'ax.text(44.20, 17.62, "可容层数 = floor((3.0-0.3)/1.9)+1 = 2 → 约 2×2.0 + 2 个半圆 ≈ 6.5-7 mm；21mm 需 4 层（z 需 5.7）→ 放不下", fontsize=6.8, color="#b26a00")')
sub('ax.set_ylim(17.7, 21.4)', 'ax.set_ylim(17.35, 21.45)')
sub('path = [(PANEL_EDGE, ys[0] - 0.7)]', 'path = [(PANEL_EDGE, 22.75)]')
sub('path += [(lane[0], ys[0] - 0.7)', 'path += [(lane[0], 22.75)')

io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("patched fold figure")
