# -*- coding: utf-8 -*-
"""_fix_fpc_v44b.py - simplify the v4.4 FPC section labels."""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(HERE, "make_fpc_fold_v44.py")
s = io.open(p, encoding="utf-8").read()

# remove the crowded dims, keep a text list instead
for frag in [
    'dim_h(SLOT_X0, SLOT_X1, 18.05, "压框槽 1.7（此处通开）")\n',
    'vgap(46.10, PCB_Z1, LAYER2_Z[0], "距 PCB 0.50", side=1)\n',
    'vgap(50.60, PCB_Z1, MOUTH_Z[0], "座口距 PCB 0.85", side=1)\n',
]:
    if frag in s:
        s = s.replace(frag, "")

pairs = [
    ('vgap(43.95, LAYER1_Z[1], PANEL_Z1, "面板 1.56", side=-1)',
     'vgap(44.02, LAYER1_Z[1], PANEL_Z1, "面板 1.56", side=1)'),
    ('vgap(44.05, CAR_Z0, CAR_Z1, "压框 1.20", side=-1)',
     'vgap(44.02, CAR_Z0, CAR_Z1, "压框 1.20", side=1)'),
    ('xytext=(43.90, 17.90), fontsize=6.6, color="#8a5a00"',
     'xytext=(43.75, 16.62), fontsize=6.8, color="#8a5a00"'),
]
for old, new in pairs:
    if old in s:
        s = s.replace(old, new, 1)
    else:
        print("skip:", old[:50])

extra = '''
ax.text(43.75, 16.30,
        "间隙：FPC 层2 底 18.50 → PCB 18.00 = 0.50；FPC → 压框底 18.20 = 0.30；"
        "层间 0.30；座口 18.85–19.15 → PCB = 0.85；",
        fontsize=6.2, color="#1b5e20")
ax.text(43.75, 16.06,
        "压框 FPC 通过槽 1.7×10（x46.5–48.2 / y22.4–32.4，通到外缘）；fold r0.5 → 2t+2r = 1.10 < 面板底 19.40 − PCB 18.00 = 1.40。",
        fontsize=6.2, color="#1b5e20")
ax.set_ylim(15.85, 22.35)
'''
s = s.replace('ax.set_xlim(43.6, 57.0)\nax.set_ylim(16.2, 22.35)',
              'ax.set_xlim(43.6, 57.0)' + extra)
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("patched")
