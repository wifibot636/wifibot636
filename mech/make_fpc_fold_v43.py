# -*- coding: utf-8 -*-
"""make_fpc_fold_v43.py - v4.3 FPC 21mm fold study (S/accordion in the right-side slot).

Left : x-z style budget through the slot (two fold styles, layer pitch math).
Right: x-y plan view of the in-plane serpentine option.
Review sketch only, NOT 1:1.
"""
import os
import math
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import Rectangle, Arc, FancyArrowPatch

for fp in ("C:/Windows/Fonts/msyh.ttc", "C:/Windows/Fonts/msyhbd.ttc"):
    if os.path.exists(fp):
        font_manager.fontManager.addfont(fp)
matplotlib.rcParams["font.family"] = ["Microsoft YaHei", "DejaVu Sans"]
matplotlib.rcParams["axes.unicode_minus"] = False

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "exports", "_draft_v4_3")

# --- slot / part constants (v4.3) ------------------------------------------
SLOT_X0, SLOT_X1 = 48.4, 50.4
SLOT_Y0, SLOT_Y1 = 22.4, 32.0
SLOT_Z0, SLOT_Z1 = 18.0, 21.0
PANEL_EDGE = 48.43
PANEL_Z0, PANEL_Z1 = 19.40, 20.96
CONN_Y0, CONN_Y1 = 22.4, 31.9
T_FPC = 0.30
R = 0.80
PITCH = 2 * R + T_FPC
TAIL = 21.0

fig = plt.figure(figsize=(11.2, 5.6), dpi=170)
gs = fig.add_gridspec(1, 2, width_ratios=[1.05, 1.0], wspace=0.20)

# ---------------------------------------------------------------- left: z
ax = fig.add_subplot(gs[0, 0])
ax.set_title("A) y-z 剖面：手风琴折（沿 y 折线，叠层沿 z）", fontsize=9)
xs = [SLOT_X0, SLOT_X1]
ax.add_patch(Rectangle((SLOT_X0, SLOT_Z0), SLOT_X1 - SLOT_X0, SLOT_Z1 - SLOT_Z0,
                       fc="#e8eef8", ec="#1f4e79", lw=1.0))
ax.add_patch(Rectangle((44.0, PANEL_Z0), PANEL_EDGE - 44.0, PANEL_Z1 - PANEL_Z0,
                       fc="#23324a", ec="#0d1b2a", lw=0.8))
ax.text(44.6, 20.15, "面板 1.56 z19.40-20.96", color="white", fontsize=7.0, va="center")
ax.add_patch(Rectangle((SLOT_X0, 18.0), 0.0, 0.0, alpha=0))  # keep legend tidy
ax.add_patch(Rectangle((SLOT_X0 - 0.02, 18.0), SLOT_X1 - SLOT_X0 + 0.04, 0.25,
                       fc="#3a3a3a", ec="none"))  # PCB top skin
ax.text(SLOT_X1 + 0.1, 18.12, "PCB 18.0", fontsize=7.0, color="#3a3a3a", va="center")

# folded ribbon layers in z (pitch 1.9)
z_lev = [19.05, 19.05 + PITCH]
for i, zc in enumerate(z_lev):
    ax.plot([SLOT_X0 + 0.15, SLOT_X1 - 0.15], [zc, zc], color="#e69500", lw=3.2,
            solid_capstyle="round")
for zc in z_lev[:-1]:
    ax.add_patch(Arc((SLOT_X1 - 0.30, zc + PITCH / 2), 2 * R, 2 * R,
                     theta1=-90, theta2=90, color="#e69500", lw=2.6))
ax.plot([SLOT_X1 - 0.30, SLOT_X1 - 0.30], [z_lev[-1], CONN_Y0 / CONN_Y0 * 19.55],
        color="#e69500", lw=3.2)
ax.annotate("插入口 z19.4", xy=(SLOT_X1 - 0.3, 19.45), xytext=(49.0, 18.36),
            fontsize=6.8, color="#c0392b",
            arrowprops=dict(arrowstyle="->", lw=0.7, color="#c0392b"))
ax.annotate("", xy=(SLOT_X1 - 0.05, SLOT_Z1), xytext=(SLOT_X1 - 0.05, SLOT_Z0),
            arrowprops=dict(arrowstyle="<->", lw=0.8, color="#1f4e79"))
ax.text(SLOT_X1 - 0.02, (SLOT_Z0 + SLOT_Z1) / 2, " z 3.0", rotation=90,
        fontsize=7.0, color="#1f4e79", va="center", ha="left")
ax.annotate("层距 2r+t=1.9", xy=(48.75, z_lev[0] + PITCH / 2), xytext=(46.9, 20.55),
            fontsize=7.0, color="#b26a00",
            arrowprops=dict(arrowstyle="<->", lw=0.7, color="#b26a00"))
ax.text(44.20, 17.62, "可容层数 = floor((3.0-0.3)/1.9)+1 = 2 → 约 2×2.0 + 2 个半圆 ≈ 6.5-7 mm；21mm 需 4 层（z 需 5.7）→ 放不下", fontsize=6.8, color="#b26a00")
ax.set_xlim(43.8, 51.2)
ax.set_ylim(17.35, 21.45)
ax.set_aspect("equal")
ax.set_xlabel("x (mm)")
ax.set_ylabel("z (mm)")
ax.grid(True, ls=":", lw=0.4, color="#cccccc")

# ---------------------------------------------------------------- right: plan
ax2 = fig.add_subplot(gs[0, 1])
ax2.set_title("B) x-y 俯视：平面蛇形折（沿 z 折线）—— 宽度方向弯曲，不推荐", fontsize=9)
ax2.add_patch(Rectangle((SLOT_X0, SLOT_Y0), SLOT_X1 - SLOT_X0, SLOT_Y1 - SLOT_Y0,
                        fc="#e8eef8", ec="#1f4e79", lw=1.0))
ax2.add_patch(Rectangle((CONN_X := 49.9, CONN_Y0), 56.4 - CONN_X, CONN_Y1 - CONN_Y0,
                        fc="#d7dde3", ec="#555555", lw=0.8, alpha=0.85))
ax2.text(52.6, 27.1, "FH20 座\n49.9-56.4 x\n22.4-31.9 y", fontsize=6.6, ha="center",
         va="center")
ax2.add_patch(Rectangle((44.0, 22.0), PANEL_EDGE - 44.0, 15.0, fc="#23324a", ec="none",
                        alpha=0.25))
ax2.text(44.4, 29.0, "面板背\nx<=48.43", fontsize=6.6, color="#23324a")

lane = [49.10, 49.10 + 2 * R + T_FPC]
ys = [23.2, 30.6]
path = [(PANEL_EDGE, 22.75)]
path += [(lane[0], 22.75), (lane[0], ys[1]), (lane[1], ys[1]), (lane[1], ys[0]),
         (49.9, ys[0])]
xs_p = [p[0] for p in path]
ys_p = [p[1] for p in path]
ax2.plot(xs_p, ys_p, color="#e69500", lw=3.4, solid_capstyle="round",
         solid_joinstyle="round")
ax2.annotate("21mm 需 ~4 段纵向 + 3 个 U 弯\n≈ 4×7.4 + 3×1.26 ≈ 33mm 才够；\n本槽 9.6 长仅够 2 段（≈19-20mm）\n且 8mm 宽带做 0.8 半径宽度向弯折\n易起皱/断线 → 不建议",
             xy=(49.3, 26.0), xytext=(50.55, 23.2), fontsize=6.6, color="#b26a00",
             arrowprops=dict(arrowstyle="->", lw=0.7, color="#b26a00"),
             bbox=dict(fc="#fff8e6", ec="#e6c07a", lw=0.5))
ax2.set_xlim(43.8, 57.0)
ax2.set_ylim(21.6, 32.8)
ax2.set_aspect("equal")
ax2.set_xlabel("x (mm)")
ax2.set_ylabel("y (mm)")
ax2.grid(True, ls=":", lw=0.4, color="#cccccc")

fig.suptitle("car-edc v4.3 · FPC 21mm 在手风琴/S 折槽内的容量核算（示意，NOT 1:1）",
             fontsize=11)
fig.text(0.02, 0.015,
         "结论：槽 2.0(x) x 9.6(y) x 3.0(z) 在 r>=0.8 下最多消化约 6.5-7mm（z 向叠层）或 19-20mm（平面蛇形但需宽度向弯折，不推荐）。"
         "21mm 需：① 尾长缩到 <=8mm（最省事）② 供应商预折 Z 折（永久折叠）③ 槽扩到 x48.4-51.4（3.0 宽）也仅 ~12mm。",
         fontsize=7.2, color="#333333")
fig.subplots_adjust(left=0.055, right=0.985, top=0.88, bottom=0.14)

os.makedirs(OUT, exist_ok=True)
out_png = os.path.join(OUT, "draft_v4_3_fpc_fold_zoom.png")
fig.savefig(out_png, facecolor="white")
print("saved", out_png)
