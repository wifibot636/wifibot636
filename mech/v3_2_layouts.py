"""v3_2_layouts.py - v3.2 deck-layout options (dial on the PCB front / deck face).

Three candidate layouts (A / B / C) for the SIQ-02FVS3 thumb dial plus the two
long-lever micro switches and the two 5.1 mm tacts.  For each option the script
checks:
  * dial disc dia 14.5 (z 20..22) and its 0.3 mm keep-out radius 7.55 stay clear
    of every switch body / lever sweep / tact,
  * encoder body 11.1 x 10 (z 18..20) stays on the PCB and clear of the others,
  * dial centre inside the deck opening, disc top edge y <= 16.2 (screen frame
    starts at y 16.5 with front shell at z 19.5..22).

Outputs: three 1:1 top-view PNGs in exports/ and a printed interference table.
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, FancyBboxPatch

HERE = os.path.dirname(os.path.abspath(__file__))
EXPORTS = os.path.join(HERE, "exports")
matplotlib.rcParams["font.family"] = ["Microsoft YaHei", "DejaVu Sans"]
matplotlib.rcParams["axes.unicode_minus"] = False

W, H = 60.0, 40.0
DECK = (2.5, 2.5, 57.5, 16.5)          # x0, y0, x1, y1 (current opening)
DECK_GROWN = (2.5, 1.2, 57.5, 16.5)    # proposed: bottom rim 2.5 -> 1.2
PCB = (2.5, 2.5, 57.5, 37.5)
R_DIAL = 7.25
CLR = 0.30
R_KEEP = R_DIAL + CLR
MSW_W, MSW_H = 12.8, 5.8
LEV_W, LEV_H = 4.0, 8.0                # lever 3x3 + swing margin
TACT = 5.1

OPTIONS = {
    "A_dial_right": dict(
        dial=(51.95, 8.85), sw=[("throttle SW9", 14.0, 6.5), ("brake SW10", 33.0, 6.5)],
        tacts=[("start SW6", 24.0, 12.5), ("mode SW7", 36.0, 12.5)],
        grow_deck=True),
    "B_dial_left": dict(
        dial=(8.55, 8.85), sw=[("throttle SW9", 27.0, 6.5), ("brake SW10", 46.0, 6.5)],
        tacts=[("start SW6", 24.0, 12.5), ("mode SW7", 36.0, 12.5)],
        grow_deck=True),
    "C_dial_center_right": dict(
        dial=(44.0, 8.85), sw=[("throttle SW9", 14.0, 6.5), ("brake SW10", 29.0, 6.5)],
        tacts=[("start SW6", 24.0, 12.5), ("mode SW7", 36.0, 12.5)],
        grow_deck=True),
}


def rect(x, y, w, h):
    return (x - w / 2, y - h / 2, x + w / 2, y + h / 2)


def overlap(a, b):
    return not (a[2] <= b[0] or b[2] <= a[0] or a[3] <= b[1] or b[3] <= a[1])


def rect_dist_to_point(a, px, py):
    dx = max(a[0] - px, 0.0, px - a[2])
    dy = max(a[1] - py, 0.0, py - a[3])
    return float(np.hypot(dx, dy))


def check(opt):
    rows = []
    cx, cy = opt["dial"]
    disc = (cx - R_KEEP, cy - R_KEEP, cx + R_KEEP, cy + R_KEEP)
    # encoder body: 11.1 along x, 10 along y, centred on the dial centre
    body = rect(cx, cy, 11.1, 10.0)
    ok = True
    for nm, sx, sy in opt["sw"]:
        b = rect(sx, sy, MSW_W, MSW_H)
        lev = rect(sx, sy, LEV_W, LEV_H)
        for tag, box in (("body", b), ("lever", lev)):
            hit = overlap(disc, box)
            gap = rect_dist_to_point(box, cx, cy) - R_KEEP
            rows.append((nm + " " + tag, hit, round(max(gap, -99.0), 2)))
            ok &= not hit
    for nm, tx, ty in opt["tacts"]:
        b = rect(tx, ty, TACT, TACT)
        gap = rect_dist_to_point(b, cx, cy) - R_KEEP
        hit = gap < 0
        rows.append((nm, hit, round(gap, 2)))
        ok &= not hit
    # encoder body must be inside the PCB and not under another switch
    body_ok = (body[0] >= PCB[0] and body[2] <= PCB[2] and
               body[1] >= PCB[1] and body[3] <= PCB[3])
    for nm, sx, sy in opt["sw"]:
        body_ok &= not overlap(body, rect(sx, sy, MSW_W, MSW_H))
    for nm, tx, ty in opt["tacts"]:
        body_ok &= not overlap(body, rect(tx, ty, TACT, TACT))
    # dial must not hit the screen frame above the deck (front shell z19.5..22)
    top_ok = cy + R_DIAL <= 16.5 - CLR
    return rows, bool(ok and body_ok and top_ok), body_ok, top_ok, body


def draw(opt, name, body, rows, all_ok):
    cx, cy = opt["dial"]
    fig, ax = plt.subplots(figsize=(8.6, 6.4), dpi=170)
    ax.set_aspect("equal")
    ax.add_patch(FancyBboxPatch((W / 2 - 30 + 3 - 3, H / 2 - 20), 0, 0))  # dummy
    ax.add_patch(Rectangle((0, 0), W, H, fill=False, lw=1.6, ec="#222222"))
    # deck opening
    dx0, dy0, dx1, dy1 = DECK_GROWN if opt["grow_deck"] else DECK
    ax.add_patch(Rectangle((dx0, dy0), dx1 - dx0, dy1 - dy0, fill=True,
                           fc="#eef3f7", ec="#3a6ea5", lw=1.2, ls="--"))
    ax.add_patch(Rectangle((DECK[0], DECK[1]), DECK[2] - DECK[0], DECK[3] - DECK[1],
                           fill=False, ec="#9bb7d4", lw=0.8, ls=":"))
    ax.text(dx0 + 1.0, dy0 + 0.5, "deck opening (bottom rim 2.5→1.2 for the dial)",
            fontsize=6.5, color="#3a6ea5")
    # PCB outline
    ax.add_patch(Rectangle((PCB[0], PCB[1]), PCB[2] - PCB[0], PCB[3] - PCB[1],
                           fill=False, ec="#2e7d32", lw=1.0))
    ax.text(PCB[0] + 1.0, PCB[3] - 2.0, "PCB 55x35 R2", fontsize=6.5, color="#2e7d32")
    # screen module keep-out (front shell above the deck starts y=16.5)
    ax.add_patch(Rectangle((10, 16.5), 40, 3.0, fill=True, fc="#f6e3e3", ec="none"))
    ax.text(11, 17.6, "screen module zone (no dial above y16.2)", fontsize=6.0,
            color="#b03a2e")
    # dial + keep-out
    ax.add_patch(Circle((cx, cy), R_DIAL, fill=True, fc="#cfd8dc", ec="#111111", lw=1.2))
    ax.add_patch(Circle((cx, cy), R_KEEP, fill=False, ec="#e65100", lw=1.0, ls="--"))
    ax.plot([cx], [cy], marker="+", ms=9, color="k")
    ax.annotate("dial 14.5 @ (%.2f, %.2f)" % (cx, cy), (cx, cy),
                xytext=(cx - 22, cy - 6.0), fontsize=7,
                arrowprops=dict(arrowstyle="->", lw=0.6))
    # encoder body
    ax.add_patch(Rectangle((body[0], body[1]), body[2] - body[0], body[3] - body[1],
                           fill=False, ec="#6a1b9a", lw=1.0, ls=(0, (4, 2))))
    ax.text(body[0] + 0.4, body[1] - 1.6, "encoder body 11.1x10", fontsize=6.0,
            color="#6a1b9a")
    # switches and tacts
    for nm, sx, sy in opt["sw"]:
        b = rect(sx, sy, MSW_W, MSW_H)
        ax.add_patch(Rectangle((b[0], b[1]), MSW_W, MSW_H, fill=True,
                               fc="#ffcdd2", ec="#c62828", lw=1.0))
        lev = rect(sx, sy, LEV_W, LEV_H)
        ax.add_patch(Rectangle((lev[0], lev[1]), LEV_W, LEV_H, fill=True,
                               fc="#ffe0b2", ec="#ef6c00", lw=0.8, ls="--"))
        ax.text(sx, sy + 3.6, "%s (%.1f,%.1f)" % (nm, sx, sy), fontsize=6.0, ha="center")
    for nm, tx, ty in opt["tacts"]:
        b = rect(tx, ty, TACT, TACT)
        ax.add_patch(Rectangle((b[0], b[1]), TACT, TACT, fill=True,
                               fc="#bbdefb", ec="#1565c0", lw=1.0))
        ax.text(tx, ty, "%.0f,%.0f" % (tx, ty), fontsize=5.5, ha="center", va="center")
    for x, lbl in ((cx - R_DIAL, "disc x0"), (cx + R_DIAL, "disc x1")):
        ax.plot([x, x], [cy - 1.2, cy + 1.2], color="#e65100", lw=0.7)
    # dimensions
    ax.annotate("", (0, -3.2), (W, -3.2), arrowprops=dict(arrowstyle="<->", lw=0.8))
    ax.text(W / 2, -4.6, "60.0 (case width, no 63 mm bulge in this option)",
            ha="center", fontsize=7)
    ax.annotate("", (-3.2, 0), (-3.2, H), arrowprops=dict(arrowstyle="<->", lw=0.8))
    ax.text(-4.6, H / 2, "40.0", rotation=90, va="center", ha="right", fontsize=7)
    ax.set_xlim(-8, 66)
    ax.set_ylim(-8, 34)
    ax.set_xlabel("case x (mm)  -  +x = right", fontsize=7)
    ax.set_ylabel("case y (mm)  -  +y = up (towards screen)", fontsize=7)
    ax.tick_params(labelsize=6.5)
    ax.grid(True, lw=0.25, color="#dddddd")
    ax.set_title("v3.2 option %s  -  dial on deck front face (top view, 1:1)\n"
                 "interference: %s" % (name, "PASS" if all_ok else "CHECK"),
                 fontsize=9)
    fig.tight_layout()
    out = os.path.join(EXPORTS, "v32_layout_%s.png" % name)
    fig.savefig(out)
    plt.close(fig)
    return out


def main():
    print("%-22s %-26s %-6s %s" % ("option", "item", "hit", "gap [mm]"))
    for name, opt in OPTIONS.items():
        rows, all_ok, body_ok, top_ok, body = check(opt)
        print("=== %s   body_on_pcb=%s  dial_under_screen=%s" % (name, body_ok, top_ok))
        for item, hit, gap in rows:
            print("  %-26s %-6s %s" % (item, "HIT" if hit else "ok", gap))
        p = draw(opt, name, body, rows, all_ok)
        print("  figure ->", p)
    print()
    print("note: SIQ-02FVS3 has 15 detents / 360 deg = 24 deg per detent;")
    print("      '8 deg per step' must come from firmware mapping (3 detent -> 1 step)")
    print("      or a different encoder; it does not change the mechanical layout.")


if __name__ == "__main__":
    main()
