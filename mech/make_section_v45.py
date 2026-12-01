# -*- coding: utf-8 -*-
"""make_section_v45.py - v4.5 screen-bay z-stack section (4:1) + layer table.

Top panel: y=27.25 section through the right border of the carrier frame:
bezel 20.96-22.0 with 0.2 light-shield relief, panel 19.40-20.96, 0.3 compressed
foam ring 19.10-19.40, carrier 0.9 (18.20-19.10, 0.3 foam recess), FPC layers
inside the carrier opening, PCB 16.4-18, FH20 connector, FPC 180-deg fold and
90-deg insertion.
Bottom panel: layer table.
"""
import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import Rectangle

HERE = os.path.dirname(os.path.abspath(__file__))
EXPORTS = os.path.join(HERE, "exports", "_draft_v4_5")

try:
    font_manager.fontManager.addfont("C:/Windows/Fonts/msyh.ttc")
    matplotlib.rcParams["font.family"] = "Microsoft YaHei"
except Exception:
    pass

CX = 30.0
WIN_X1 = CX + 34.6 / 2            # 47.30
PAN_X0, PAN_X1 = CX - 36.28 / 2, CX + 36.28 / 2
CAR_R_X0, CAR_R_X1 = CX + 33.0 / 2, CX + 36.6 / 2   # 46.5 .. 48.3
PANEL_Z0, PANEL_Z1 = 19.40, 20.96
FOAM_Z0, FOAM_Z1 = 19.10, 19.40
CAR_Z0, CAR_Z1 = 18.20, 19.10
CAR_RECESS_Z0 = 18.80
PCB_Z0, PCB_Z1 = 16.4, 18.0
FRAME_Z0, FRAME_Z1 = 20.96, 22.0
RELIEF_Z1 = FRAME_Z0 + 0.2
CONN_X0 = 49.9
FPC_T = 0.30
L1_Z0, L1_Z1 = 19.10, 19.40
L2_Z0, L2_Z1 = 18.50, 18.80
MOUTH_Z0 = 18.85

fig = plt.figure(figsize=(12.6, 8.4), dpi=170)
fig.patch.set_facecolor("#ffffff")
ax = fig.add_axes([0.065, 0.34, 0.92, 0.58])
ax2 = fig.add_axes([0.02, 0.02, 0.96, 0.28])
ax2.axis("off")

ax.set_title("car-edc v4.5 · y-z 剖面（y=27.25，4:1）：压框 0.9 + 0.3 压缩泡棉", fontsize=9.5)
ax.set_xlabel("x (mm)")
ax.set_ylabel("z (mm)")

# --- carrier frame right border -------------------------------------------
ax.add_patch(Rectangle((CAR_R_X0, CAR_Z0), CAR_R_X1 - CAR_R_X0, CAR_Z1 - CAR_Z0,
                       fc="#e8f2e4", ec="#2e7d32", lw=1.0, zorder=2))
ax.add_patch(Rectangle((CAR_R_X0, CAR_RECESS_Z0), CAR_R_X1 - CAR_R_X0,
                       CAR_Z1 - CAR_RECESS_Z0, fc="#ffffff", ec="#2e7d32", lw=0.8, zorder=3))
ax.text(CAR_R_X0 + 0.12, CAR_Z0 + 0.16, "压框 0.9", fontsize=7.0, color="#1b5e20", zorder=4)

# --- 0.3 compressed foam ring ---------------------------------------------
ax.add_patch(Rectangle((CAR_R_X0, FOAM_Z0), CAR_R_X1 - CAR_R_X0, FOAM_Z1 - FOAM_Z0,
                       fc="#ffe0b2", ec="#e65100", lw=0.8, hatch="xx", zorder=4))
ax.text(CAR_R_X0 + 0.08, FOAM_Z0 + 0.03, "0.3 压缩泡棉", fontsize=6.8, color="#bf360c", zorder=5)

# --- panel ----------------------------------------------------------------
ax.add_patch(Rectangle((PAN_X0, PANEL_Z0), PAN_X1 - PAN_X0, PANEL_Z1 - PANEL_Z0,
                       fc="#1f2a44", ec="#0f172a", lw=1.0, zorder=5))
ax.text(PAN_X0 + 0.30, (PANEL_Z0 + PANEL_Z1) / 2 - 0.12, "裸屏面板 36.28×19.36×1.56",
        fontsize=7.2, color="#ffffff", va="center", zorder=6)

# --- bezel (above the window edge) with 0.2 light-shield relief -----------
ax.add_patch(Rectangle((WIN_X1, FRAME_Z0), CAR_R_X1 - WIN_X1,
                       FRAME_Z1 - FRAME_Z0, fc="#dfe6ee", ec="#6b7787", lw=0.9, zorder=3))
ax.add_patch(Rectangle((WIN_X1, FRAME_Z0), CAR_R_X1 - WIN_X1, RELIEF_Z1 - FRAME_Z0,
                       fc="#c9d3df", ec="#6b7787", lw=0.6, hatch="///", zorder=4))
ax.text(WIN_X1 + 0.06, FRAME_Z0 + 0.055, "0.2 让位", fontsize=6.2, va="center", color="#334155", zorder=5)

# --- PCB ------------------------------------------------------------------
ax.add_patch(Rectangle((44.0, PCB_Z0), 60.0 - 44.0, PCB_Z1 - PCB_Z0,
                       fc="#2e7d32", ec="#1b5e20", lw=0.8, zorder=1))
ax.text(44.30, PCB_Z0 + 0.28, "PCB 1.6（z16.4–18.0）", fontsize=7.0, color="#ffffff", zorder=2)

# --- FH20 connector -------------------------------------------------------
ax.add_patch(Rectangle((CONN_X0, PCB_Z1), 54.40 - CONN_X0, 2.0,
                       fc="#c5cae9", ec="#283593", lw=0.9, zorder=2))
ax.text(CONN_X0 + 0.12, PCB_Z1 + 1.15, "FH20 9.15×6.14×H2.0", fontsize=6.8, color="#1a237e", zorder=3)

# --- FPC ------------------------------------------------------------------
ax.add_patch(Rectangle((44.35, L1_Z0), (PAN_X1 - 0.55) - 44.35, L1_Z1 - L1_Z0,
                       fc="#f59f00", ec="none", zorder=7))
ax.add_patch(Rectangle((CAR_R_X0, L2_Z0), (PAN_X1 - 0.75) - CAR_R_X0, L2_Z1 - L2_Z0,
                       fc="#f59f00", ec="none", zorder=7))
R = 0.5
th = [i * math.pi / 18 for i in range(19)]
ax.plot([PAN_X1 - 0.55 + R * math.sin(t) for t in th],
        [L1_Z0 - R + R * math.cos(t) for t in th],
        color="#e69500", lw=0.9, zorder=8)
ax.plot([PAN_X1 - 0.75, CAR_R_X1 + 0.45, 49.30, 49.52, CONN_X0],
        [L2_Z0 + FPC_T / 2, L2_Z0 + FPC_T / 2, MOUTH_Z0 + FPC_T / 2,
         MOUTH_Z0 + FPC_T / 2, MOUTH_Z0 + FPC_T / 2],
        color="#e69500", lw=4.2, solid_capstyle="round", zorder=8)
ax.text(45.60, 19.72, "180° 回折 r0.5（示意）", fontsize=6.8, color="#8a5a00", zorder=9)
ax.text(49.40, 19.42, "90° 折入 FH20 口（口朝 -x，插入 4.5）", fontsize=6.6, color="#283593", zorder=9)


def vgap(x, z0, z1, txt, side=1):
    ax.annotate("", xy=(x, z1), xytext=(x, z0),
                arrowprops=dict(arrowstyle="<->", lw=0.8, color="#1b5e20"))
    ax.text(x + 0.14 * side, (z0 + z1) / 2, txt, fontsize=6.6, color="#1b5e20",
            ha="left" if side > 0 else "right", va="center")


vgap(44.75, PCB_Z1, L2_Z0, "0.50", 1)
vgap(44.75, L2_Z1, L1_Z0, "0.30", 1)
vgap(44.75, L1_Z1, PANEL_Z0, "0", 1)
vgap(49.25, PANEL_Z1, FRAME_Z1, "1.04", 1)
vgap(50.20, PCB_Z1, MOUTH_Z0, "0.85", 1)

ax.set_xlim(43.9, 60.0)
ax.set_ylim(15.9, 22.35)
ax.set_aspect("equal")
ax.grid(True, color="#e2e6ec", lw=0.4)
ax.tick_params(labelsize=7.2)

# ---------------------------------------------------------------- table ----
rows = [
    ("窗框（前壳）", "20.96 – 22.00", "1.04", "背面 0.2 遮光让位（不参与压缩）"),
    ("裸屏面板", "19.40 – 20.96", "1.56", "前表面贴窗框背 20.96；AA 32.35×17.39"),
    ("压缩泡棉", "19.10 – 19.40", "0.30", "压框正面，压屏背四周（压缩态）"),
    ("屏压框", "18.20 – 19.10", "0.90", "0.3 泡棉槽；开口 33×16；2×M2×4 自攻"),
    ("FPC 层1", "19.10 – 19.40", "0.30", "贴屏背，穿过压框开口"),
    ("FPC 层2", "18.50 – 18.80", "0.30", "180° 回折后，距 PCB 0.50"),
    ("FH20 座", "18.00 – 20.00", "2.00", "口朝 -x，插入 4.5；翻盖净空 3.0"),
    ("PCB", "16.40 – 18.00", "1.60", "屏投影区正面元件 ≤1.3（hw2 约束）"),
    ("整机", "0 – 22.00", "22.00", "21mm 不做"),
]
ax2.set_title("car-edc v4.5 · z 层叠（后 → 前，mm）", fontsize=9.0, loc="left")
cols = [0.010, 0.235, 0.335, 0.395]
heads = ["件", "z 范围 (mm)", "厚度", "说明"]
for cx, h in zip(cols, heads):
    ax2.text(cx, 0.90, h, fontsize=7.6, fontweight="bold", transform=ax2.transAxes)
yy = 0.82
for i, (name, zr, th, note) in enumerate(rows):
    bg = "#f6f8fb" if i % 2 == 0 else "#ffffff"
    ax2.add_patch(Rectangle((0.005, yy - 0.036), 0.99, 0.078, transform=ax2.transAxes,
                            fc=bg, ec="none"))
    ax2.text(cols[0], yy, name, fontsize=7.2, transform=ax2.transAxes, va="center")
    ax2.text(cols[1], yy, zr, fontsize=7.0, transform=ax2.transAxes, va="center")
    ax2.text(cols[2], yy, th, fontsize=7.0, transform=ax2.transAxes, va="center")
    ax2.text(cols[3], yy, note, fontsize=6.8, transform=ax2.transAxes, va="center", color="#334155")
    yy -= 0.088

ax2.text(0.010, -0.02,
         "结论：压框 0.9 + 柱 1.56 = 2.46 → M2×4 余 1.5 进导孔；FPC 180° 回折 r0.5 折叠高 1.10 < 净空 1.40；"
         "层2 底 ↔ PCB 0.50；压框 ↔ FPC 0。",
         fontsize=6.8, transform=ax2.transAxes, color="#1b5e20")

out = os.path.join(EXPORTS, "draft_v4_5_section_foam.png")
fig.savefig(out, facecolor="#ffffff")
print("saved", out)
