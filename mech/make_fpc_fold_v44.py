# -*- coding: utf-8 -*-
"""make_fpc_fold_v44.py - v4.4 FPC 20.09mm 180-degree fold + 90-degree entry, 4:1 section."""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Arc, Polygon
from matplotlib import font_manager

EXPORTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "exports", "_draft_v4_4")

for cand in ("C:/Windows/Fonts/msyh.ttc", "C:/Windows/Fonts/msyhbd.ttc"):
    if os.path.exists(cand):
        font_manager.fontManager.addfont(cand)
        plt.rcParams["font.family"] = "Microsoft YaHei"
        break

# ---- geometry (mm, x-z section at y = 27.25) -------------------------------
PANEL_Z0, PANEL_Z1 = 19.40, 20.96
BEZEL_Z0, BEZEL_Z1 = 20.96, 22.00
CAR_Z0, CAR_Z1 = 18.20, 19.40
PCB_Z0, PCB_Z1 = 16.40, 18.00
PANEL_X1 = 48.14
BEZEL_X1 = 48.20
SLOT_X0, SLOT_X1 = 46.50, 48.20
CONN_X0 = 49.90
FPC_T = 0.30
LAYER1_Z = (19.10, 19.40)
LAYER2_Z = (18.50, 18.80)
MOUTH_Z = (18.85, 19.15)

fig, ax = plt.subplots(figsize=(9.6, 7.4), dpi=170)


def rect(x0, x1, z0, z1, fc, ec="#333333", lw=0.6, alpha=1.0, hatch=None):
    ax.add_patch(Rectangle((x0, z0), x1 - x0, z1 - z0, facecolor=fc,
                           edgecolor=ec, lw=lw, alpha=alpha, hatch=hatch, zorder=2))


rect(43.8, PANEL_X1, PANEL_Z0, PANEL_Z1, "#1c2a44")      # panel glass
rect(43.8, BEZEL_X1, BEZEL_Z0, BEZEL_Z1, "#d9dee6")      # bezel (window frame)
rect(43.8, PANEL_X1, PANEL_Z0, PANEL_Z1, "none")         # outline
rect(SLOT_X0, SLOT_X1, CAR_Z0, CAR_Z1, "#dfe8df", hatch="//")  # carrier slot (open)
rect(49.9, 54.4, PCB_Z0, 20.00, "#c9d4e2", alpha=0.85)   # FH20 connector body
ax.plot([49.9, 54.4], [MOUTH_Z[0], MOUTH_Z[0]], color="#333", lw=0.7)
ax.plot([49.9, 54.4], [MOUTH_Z[1], MOUTH_Z[1]], color="#333", lw=0.7)
rect(43.8, 56.5, PCB_Z0, PCB_Z1, "#3b6b3b")              # PCB
# carrier borders (left of slot)
rect(43.8, SLOT_X0, CAR_Z0, CAR_Z1, "#b9d8b9")
# carrier foam groove hint
rect(43.8, SLOT_X0, 18.90, CAR_Z1, "#e5f0e5", ec="none")

# ---- FPC path --------------------------------------------------------------
FOLD_X = 45.30
R = 0.50
fpc_top = Polygon([(44.2, LAYER1_Z[0]), (FOLD_X, LAYER1_Z[0]),
                   (FOLD_X, LAYER1_Z[1]), (44.2, LAYER1_Z[1])],
                  closed=True, facecolor="#e69500", edgecolor="#8a5a00", lw=0.6, zorder=6)
ax.add_patch(fpc_top)
arc = Arc((FOLD_X, (LAYER1_Z[0] + LAYER2_Z[1]) / 2), 2 * R, 2 * R, theta1=270, theta2=90,
          color="#e69500", lw=FPC_T * 10 * 2, zorder=5)
ax.add_patch(arc)
fpc_back = Polygon([(FOLD_X, LAYER2_Z[0]), (48.30, LAYER2_Z[0]),
                    (48.30, LAYER2_Z[1]), (FOLD_X, LAYER2_Z[1])],
                   closed=True, facecolor="#e69500", edgecolor="#8a5a00", lw=0.6, zorder=6)
ax.add_patch(fpc_back)
# S-bend up into the connector mouth
ax.plot([48.30, 48.70, 49.20, 49.90, 54.40],
        [(LAYER2_Z[0] + LAYER2_Z[1]) / 2] * 2 + [(MOUTH_Z[0] + MOUTH_Z[1]) / 2] * 3,
        color="#e69500", lw=FPC_T * 10 * 2, solid_capstyle="round", zorder=6)

# ---- dims ------------------------------------------------------------------
def dim_h(x0, x1, z, txt, col="#7a4a00"):
    ax.annotate("", xy=(x1, z), xytext=(x0, z),
                arrowprops=dict(arrowstyle="<->", lw=0.7, color=col))
    ax.text((x0 + x1) / 2, z + 0.10, txt, fontsize=7.4, ha="center", color=col)


def vgap(x, z0, z1, txt, col="#1b5e20", side=1):
    ax.annotate("", xy=(x, z1), xytext=(x, z0),
                arrowprops=dict(arrowstyle="<->", lw=0.7, color=col))
    ax.text(x + 0.12 * side, (z0 + z1) / 2, txt, fontsize=6.8, color=col,
            ha="left" if side > 0 else "right", va="center")


dim_h(PANEL_X1, CONN_X0, 21.30, "净通道 ≈1.7")


ax.annotate("180° 回折 r0.5\n2t+2r = 1.1 < 1.4 净空", xy=(FOLD_X + 0.3, 18.95),
            xytext=(45.90, 20.35), fontsize=6.6, color="#8a5a00",
            arrowprops=dict(arrowstyle="->", lw=0.6, color="#8a5a00"))
ax.annotate("90° 折入 FH20\n口朝 −x，插入 4.5", xy=(49.9, 19.0),
            xytext=(50.2, 20.55), fontsize=6.8, color="#1f3d7a",
            arrowprops=dict(arrowstyle="->", lw=0.6, color="#1f3d7a"))
ax.text(44.10, 20.20, "裸屏面板 36.28×19.36×1.56", fontsize=6.8, color="#ffffff")
ax.text(49.95, 18.30, "FH20 座 9.15×6.14×H2.0", fontsize=6.6, color="#1f3d7a")
ax.text(43.95, 16.62, "PCB 1.6（z16.4-18.0）", fontsize=6.6, color="#e8f0e8")

ax.set_xlim(43.6, 57.0)
ax.text(43.75, 16.30,
        "面板 1.56（19.40–20.96）；压框 1.20（18.20–19.40）；FPC 层1 19.10–19.40 / 层2 18.50–18.80；",
        fontsize=6.2, color="#1b5e20")
ax.text(43.75, 16.06,
        "间隙：层2 底→PCB 0.50；层1 顶→压框底 0.30；层间 0.30；座口 18.85–19.15→PCB 0.85；槽 1.7×10（x46.5–48.2 / y22.4–32.4）；r0.5 折叠高 1.10 < 净空 1.40。",
        fontsize=6.2, color="#1b5e20")
ax.set_ylim(15.85, 22.35)

ax.set_xlabel("x (mm)", fontsize=8)
ax.set_ylabel("z (mm)", fontsize=8)
ax.set_title("car-edc v4.4 · FPC 20.09 S 折放大剖面（y=27.25，4:1，NOT 1:1）", fontsize=10)
ax.set_aspect("equal")
ax.grid(True, ls=":", lw=0.4, alpha=0.55)
fig.tight_layout()
out = os.path.join(EXPORTS, "draft_v4_4_fpc_fold_zoom.png")
fig.savefig(out, facecolor="white")
plt.close(fig)
print("saved", out)
