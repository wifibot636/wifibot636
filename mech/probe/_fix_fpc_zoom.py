# -*- coding: utf-8 -*-
"""_fix_fpc_zoom.py - simplify the FPC path (no loops) and correct the verdict."""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(HERE, "make_fpc_zoom_v42.py")
s = io.open(p, encoding="utf-8").read()

start = s.index("# --- FPC path")
end = s.index("ax.set_xlim(")
new = '''# --- FPC path (y = 27.15 section: vertical clearances only) -------------------
# the ribbon is bonded to the panel back (z18.54-18.84), runs +x under the panel,
# makes a gentle 90 deg bend at the panel edge into the connector mouth (r0.8)
xp = [44.6, PANEL_EDGE, 49.15, REL_X0 + 4.4]
zp = [Z_L1, Z_L1, Z_MOUTH, Z_MOUTH]
ax.plot(xp, zp, color="#e69500", lw=3.4, solid_capstyle="round",
        solid_joinstyle="round", zorder=5)
ax.add_patch(Arc((PANEL_EDGE + 0.0, Z_L1 - 0.45), 1.4, 1.4, theta1=90, theta2=0,
                 color="#e69500", lw=3.4, zorder=5))
ax.annotate("", xy=(REL_X0 + 5.6, Z_MOUTH), xytext=(REL_X0 + 4.4, Z_MOUTH),
            arrowprops=dict(arrowstyle="->", lw=1.2, color="#e69500"), zorder=5)

# --- dims / notes ------------------------------------------------------------
def dim_h(x0, x1, y, txt):
    ax.annotate("", xy=(x1, y), xytext=(x0, y),
                arrowprops=dict(arrowstyle="<->", lw=0.7, color="#7a4a00"))
    ax.text((x0 + x1) / 2, y + 0.08, txt, fontsize=6.4, ha="center", color="#7a4a00")

def vgap(x, z0, z1, txt, side=1):
    ax.annotate("", xy=(x, z1), xytext=(x, z0),
                arrowprops=dict(arrowstyle="<->", lw=0.7, color="#1b5e20"))
    ax.text(x + 0.12 * side, (z0 + z1) / 2, txt, fontsize=6.2, color="#1b5e20",
            ha="left" if side > 0 else "right")

dim_h(SLOT_X0, SLOT_X1, 20.90, "槽 1.5")
dim_h(SLOT_X0, CH_X1, 20.62, "净通道 2.0")
dim_h(REL_X0, REL_X1, 21.42, "让位槽 6.5 / z18-21")
vgap(48.20, 18.54, 18.84, "FPC 0.30", -1)
vgap(49.55, 18.0, 18.40, "PCB 间隙 0.44", 1)
vgap(50.30, 18.70, 20.44, "上方净空 1.74", 1)
ax.text(44.9, 19.05, "面板背 18.84 / FPC 贴背面（18.54-18.84）", fontsize=6.2, color="#1b5e20")
ax.text(45.0, 18.20, "21mm 余量在面板背面 x-y 平面内蛇形（不在本剖面），\\n本剖面只校验 z 向间隙：槽高 2.44 足够，无需加深",
        fontsize=6.2, color="#1b5e20")
ax.text(50.1, 20.10, "r0.8 折弯\\n位于槽内", fontsize=6.4, color="#e69500")
ax.text(48.42, 21.30, "皮 1.0 / 加强带 1.5", fontsize=6.0, color="#555555")

'''
s = s[:start] + new + s[end:]
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("rewrote FPC path block")
