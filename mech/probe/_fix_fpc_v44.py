# -*- coding: utf-8 -*-
"""_fix_fpc_v44.py - clean up overlapping labels in the v4.4 FPC fold figure."""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(HERE, "make_fpc_fold_v44.py")
s = io.open(p, encoding="utf-8").read()


def sub(old, new):
    global s
    assert old in s, "NOT FOUND: " + old[:60]
    s = s.replace(old, new, 1)


sub('dim_h(PANEL_X1, CONN_X0, 17.68, "净通道 ≈1.7")',
    'dim_h(PANEL_X1, CONN_X0, 21.30, "净通道 ≈1.7")')
sub('vgap(44.60, PANEL_Z0, LAYER1_Z[0] + 0.0, "胶层 0")',
    'vgap(43.95, LAYER1_Z[1], PANEL_Z1, "面板 1.56", side=-1)')
sub('vgap(44.60, LAYER1_Z[1], PANEL_Z1, "面板厚 1.56", side=-1)', '')
sub('vgap(44.20, LAYER2_Z[0], LAYER1_Z[1] - FPC_T, "两层间隙 0.30")',
    'vgap(47.60, LAYER2_Z[1], LAYER1_Z[0], "层间 0.30", side=1)')
sub('vgap(47.40, PCB_Z1, LAYER2_Z[0], "距 PCB 0.50")',
    'vgap(46.10, PCB_Z1, LAYER2_Z[0], "距 PCB 0.50", side=1)')
sub('vgap(49.20, PCB_Z1, MOUTH_Z[0], "座口距 PCB 0.85")',
    'vgap(50.60, PCB_Z1, MOUTH_Z[0], "座口距 PCB 0.85", side=1)')
sub('vgap(45.30, 18.20, 19.40, "压框厚 1.20", side=-1)',
    'vgap(44.05, CAR_Z0, CAR_Z1, "压框 1.20", side=-1)')
sub('xytext=(43.95, 18.62), fontsize=6.8, color="#8a5a00"',
    'xytext=(43.90, 17.90), fontsize=6.6, color="#8a5a00"')
sub('ax.text(44.05, 20.55, "裸屏面板 36.28×19.36×1.56", fontsize=7.0, color="#ffffff")',
    'ax.text(44.10, 20.20, "裸屏面板 36.28×19.36×1.56", fontsize=6.8, color="#ffffff")')

io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("patched")
