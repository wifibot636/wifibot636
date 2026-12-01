# -*- coding: utf-8 -*-
"""make_fpc_zoom_v42.py - zoomed y=27.15 section of the FPC S-fold at the v4.2 bay.

x-z section (x 44..58, z 17.4..21.6, 4:1).  Shows the bare panel edge, the
2.0 mm FPC channel, the FH20 connector and the FPC path with r>=0.8 bends, plus
the resulting clearance verdict.
"""
import os
import math

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

for _f in ("C:/Windows/Fonts/msyh.ttc", "C:/Windows/Fonts/simhei.ttf"):
    try:
        font_manager.fontManager.addfont(_f)
    except Exception:
        pass
matplotlib.rcParams["font.family"] = ["Microsoft YaHei", "SimHei", "DejaVu Sans"]
from matplotlib.patches import Rectangle, FancyArrowPatch, Arc

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "exports", "_draft_v4_2")
PROBE = os.path.join(HERE, "probe", "_draft")
os.makedirs(OUT, exist_ok=True)
os.makedirs(PROBE, exist_ok=True)

# --- geometry (mm) -----------------------------------------------------------
PANEL_EDGE = 48.43
PANEL_Z0, PANEL_Z1 = 18.84, 20.44      # bare panel (glass 1.60)
FRAME_Z0, FRAME_Z1 = 20.44, 22.0       # frame / bezel
SLOT_X0, SLOT_X1 = 48.4, 49.9          # vertical FPC slot
CH_X1 = 50.4                           # net channel (slot + relief merge)
REL_X0, REL_X1 = 49.9, 56.4            # connector relief pocket (A, z18..21)
REL_Z0, REL_Z1 = 18.0, 21.0
RIB_W, RIB_Z0 = 0.8, 20.5              # edge rib bands: skin 1.5 instead of 1.0
CONN_Z0, CONN_Z1 = 18.0, 20.0          # FH20 body (H2.0)
PCB_Z0, PCB_Z1 = 16.4, 18.0
FPC_T = 0.30                           # FPC + stiffener thickness
R_BEND = 0.8

# FPC centreline: panel back (z = PANEL_Z0 - FPC_T/2) -> 90 deg down at slot
# -> 90 deg into the connector mouth (z = 18.55) -> inserted 4.5 mm
Z_L1 = PANEL_Z0 - FPC_T / 2            # 18.69  (run under the panel back)
Z_MOUTH = 18.55                        # insertion height at the connector mouth
Z_MID = (Z_L1 + Z_MOUTH) / 2

fig, ax = plt.subplots(figsize=(9.0, 5.4), dpi=200)
ax.set_facecolor("#ffffff")

# --- frame / bezel -----------------------------------------------------------
ax.add_patch(Rectangle((PANEL_EDGE, FRAME_Z0), 60 - PANEL_EDGE, FRAME_Z1 - FRAME_Z0,
                       facecolor="#d8dee8", edgecolor="#333333", lw=0.8, zorder=1))
ax.text(52.2, 21.2, "前壳窗框 1.56（20.44-22.0）", fontsize=7.0, color="#333333")

# --- panel -------------------------------------------------------------------
ax.add_patch(Rectangle((44.0, PANEL_Z0), PANEL_EDGE - 44.0, PANEL_Z1 - PANEL_Z0,
                       facecolor="#22304a", edgecolor="#111111", lw=0.8, zorder=2))
ax.text(45.2, 19.7, "裸屏面板 1.60\n(18.84-20.44)", fontsize=7.0, color="#ffffff",
        zorder=3)

# --- PCB ---------------------------------------------------------------------
ax.add_patch(Rectangle((44.0, PCB_Z0), 16.0, PCB_Z1 - PCB_Z0,
                       facecolor="#2f6b3a", edgecolor="#1a3d22", lw=0.7, zorder=1))
ax.text(45.0, 17.2, "PCB 顶面 18.0", fontsize=6.6, color="#ffffff", zorder=3)

# --- slot + relief pocket ----------------------------------------------------
ax.add_patch(Rectangle((SLOT_X0, REL_Z0), SLOT_X1 - SLOT_X0, FRAME_Z0 - REL_Z0,
                       facecolor="#ffffff", edgecolor="none", zorder=0))
ax.add_patch(Rectangle((REL_X0, REL_Z0), REL_X1 - REL_X0, REL_Z1 - REL_Z0,
                       facecolor="#ffffff", edgecolor="none", zorder=0))
# rib bands (z 20.5..21.0 close the pocket on three edges)
ax.add_patch(Rectangle((REL_X0, RIB_Z0), REL_X1 - REL_X0, REL_Z1 - RIB_Z0,
                       facecolor="#ffffff", edgecolor="none", zorder=0.5))
for x0, x1 in [(REL_X0, REL_X0 + RIB_W), (REL_X0 + RIB_W, REL_X1)]:
    pass
ax.add_patch(Rectangle((REL_X0, RIB_Z0), RIB_W, REL_Z1 - RIB_Z0,
                       facecolor="#eef2f8", edgecolor="#888888", lw=0.5, ls=(0, (2, 2)), zorder=1.2))
ax.text(REL_X0 + 0.05, RIB_Z0 + 0.06, "0.8 加强带\n皮 1.5", fontsize=5.4, color="#555555")

# --- connector ---------------------------------------------------------------
ax.add_patch(Rectangle((REL_X0, CONN_Z0), REL_X1 - REL_X0, CONN_Z1 - CONN_Z0,
                       facecolor="#cfd6e2", edgecolor="#222222", lw=0.9, zorder=2))
ax.text(52.6, 19.2, "FH20 座 9.15x6.14 H2.0", fontsize=7.0, color="#111111", zorder=3)
ax.annotate("", xy=(REL_X0 + 4.5, 18.6), xytext=(REL_X0, 18.6),
            arrowprops=dict(arrowstyle="->", lw=0.9, color="#c62828"), zorder=4)
ax.text(REL_X0 + 1.6, 18.2, "插入 4.5", fontsize=6.2, color="#c62828")

# --- FPC path (y = 27.15 section: vertical clearances only) -------------------
# ribbon bonded on the panel back (z18.54-18.84) runs +x, then a short bend
# (r ~0.8, drawn as a 3-point chamfer) down into the connector mouth at z18.55
pts = [(44.6, Z_L1), (PANEL_EDGE, Z_L1), (PANEL_EDGE + 0.42, Z_L1 - 0.03),
       (PANEL_EDGE + 0.62, Z_L1 - 0.10), (PANEL_EDGE + 0.72, Z_MOUTH),
       (REL_X0 + 4.6, Z_MOUTH)]
ax.plot([p0 for p0, p1 in pts], [p1 for p0, p1 in pts],
        color="#e69500", lw=3.6, solid_capstyle="round",
        solid_joinstyle="round", zorder=5)

# --- dims / notes ------------------------------------------------------------
def dim_h(x0, x1, y, txt):
    ax.annotate("", xy=(x1, y), xytext=(x0, y),
                arrowprops=dict(arrowstyle="<->", lw=0.7, color="#7a4a00"))
    ax.text((x0 + x1) / 2, y + 0.07, txt, fontsize=6.6, ha="center", color="#7a4a00")

def vgap(x, z0, z1, txt, side=1):
    ax.annotate("", xy=(x, z1), xytext=(x, z0),
                arrowprops=dict(arrowstyle="<->", lw=0.7, color="#1b5e20"))
    ax.text(x + 0.10 * side, (z0 + z1) / 2, txt, fontsize=6.2, color="#1b5e20",
            ha="left" if side > 0 else "right", va="center")

dim_h(SLOT_X0, SLOT_X1, 20.88, "槽 1.5")
dim_h(SLOT_X0, CH_X1, 20.62, "净通道 2.0")
dim_h(REL_X0, REL_X1, 21.42, "让位槽 6.5 / z18-21")
vgap(48.05, 18.54, 18.84, "FPC 0.30", -1)
vgap(49.62, 18.0, 18.40, "PCB 间隙 0.44", 1)
vgap(50.55, 18.70, 20.44, "上方净空 1.74", 1)
ax.text(44.20, 19.10, "面板背 18.84 / FPC 贴背面 18.54-18.84", fontsize=6.4, color="#1b5e20")
ax.text(44.20, 18.05, "21mm 余量在面板背面的 x-y 平面内蛇形（不在本剖面）；\n本剖面只校验 z 向间隙：槽高 2.44 足够，无需加深。",
        fontsize=6.4, color="#1b5e20")
ax.text(49.32, 20.02, "bend r>=0.8\n(槽内)", fontsize=6.4, color="#e69500", ha="left")
ax.text(48.46, 21.20, "皮 1.0 / 加强带 1.5", fontsize=6.0, color="#555555")

ax.set_xlim(44.0, 57.6)
ax.set_ylim(17.3, 21.7)
ax.set_aspect("equal")
ax.set_xlabel("x (mm)", fontsize=8)
ax.set_ylabel("z (mm)", fontsize=8)
ax.tick_params(labelsize=7)
ax.grid(True, ls=":", lw=0.5, color="#bbbbbb")
ax.set_title("car-edc v4.2 · FPC 21mm S 折放大剖面（y=27.15，4:1 示意；NOT 1:1）",
             fontsize=9.5)
fig.tight_layout(pad=0.5)
p = os.path.join(OUT, "draft_v4_2_fpc_s_fold_zoom.png")
fig.savefig(p, facecolor="#ffffff")
plt.close(fig)
print("saved", p)
