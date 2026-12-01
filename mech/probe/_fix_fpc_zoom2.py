# -*- coding: utf-8 -*-
"""_fix_fpc_zoom2.py - replace the arc with a short polyline chamfer, tidy labels."""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(HERE, "make_fpc_zoom_v42.py")
s = io.open(p, encoding="utf-8").read()

start = s.index("# --- FPC path")
end = s.index("ax.set_xlim(")
new = '''# --- FPC path (y = 27.15 section: vertical clearances only) -------------------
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
ax.text(44.20, 18.05, "21mm 余量在面板背面的 x-y 平面内蛇形（不在本剖面）；\\n本剖面只校验 z 向间隙：槽高 2.44 足够，无需加深。",
        fontsize=6.4, color="#1b5e20")
ax.text(49.32, 20.02, "bend r>=0.8\\n(槽内)", fontsize=6.4, color="#e69500", ha="left")
ax.text(48.46, 21.20, "皮 1.0 / 加强带 1.5", fontsize=6.0, color="#555555")

'''
s = s[:start] + new + s[end:]
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("rewrote path")
