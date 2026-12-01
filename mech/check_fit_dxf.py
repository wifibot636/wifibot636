"""check_fit_dxf.py - quick visual check of exports/v3_board_fit_for_eda.dxf."""
import io
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(HERE, "exports", "v3_board_fit_for_eda.dxf")

COL = {"CASE_OUTLINE": "#000000", "BOARD_A": "#e60000", "BOARD_B": "#ff9900",
       "OPENINGS": "#00a000", "DEVICES": "#0066ff", "KEEPOUT": "#9933cc",
       "NOTES": "#666666"}

raw = io.open(PATH, encoding="ascii").read().splitlines()
ents, cur = [], {}
i = 0
while i + 1 < len(raw):
    code, val = raw[i].strip(), raw[i + 1]
    if code == "0":
        if cur:
            ents.append(cur)
        cur = {"type": val.strip()}
    else:
        cur[code] = val.strip()
    i += 2
if cur:
    ents.append(cur)

fig, ax = plt.subplots(figsize=(11, 8.2), dpi=150)
for e in ents:
    lay = e.get("8", "")
    c = COL.get(lay, "#888888")
    if e["type"] == "LINE":
        ax.plot([float(e["10"]), float(e["11"])], [float(e["20"]), float(e["21"])],
                color=c, lw=0.9)
    elif e["type"] == "CIRCLE":
        ax.add_patch(Circle((float(e["10"]), float(e["20"])), float(e["40"]),
                            fill=False, color=c, lw=0.9))
    elif e["type"] == "TEXT":
        ax.text(float(e["10"]), float(e["20"]), e.get("1", ""), color=c,
                fontsize=7, family="DejaVu Sans")

ax.set_aspect("equal")
ax.set_xlim(-3, 63)
ax.set_ylim(-10, 43)
ax.grid(True, lw=0.3, alpha=0.4)
ax.set_title("v3_board_fit_for_eda.dxf (case frame, mm) - layers: "
             "case black / BOARD_A red / board B orange / openings green / "
             "devices blue / keepout purple")
fig.tight_layout()
out = os.path.join(HERE, "probe", "fit_dxf_check.png")
fig.savefig(out)
print(out)
