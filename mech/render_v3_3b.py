"""render_v3_3b.py - review renders for V3.3b (left dial + vertical pedals).

Uses the v3.3b shell STLs (identical geometry to v3.2-A) plus the component
proxies saved by build_v3_3b.py:
    exports/case_v3_3b_back_shell.STL
    exports/case_v3_3b_front_shell.STL
    probe/v3_3b_components.npz
Outputs:
    exports/render_v3_3b_iso.png / render_v3_3b_front.png / render_v3_3b_side.png
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import meshutil as mu
import render_v3 as r3

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "exports")
PROBE = os.path.join(HERE, "probe")

DIAL_CX, DIAL_CY, DIAL_R = 18.25, 8.7, 7.25
BRAKE = (30.0, 9.0)
THROTTLE = (50.0, 9.0)
IGNITION = (36.5, 12.5)
MODE = (41.5, 5.5)
LEVER_Y0, LEVER_Y1 = 9.0, 14.9

for k, c in (("sw_brake", "#c62828"), ("sw_throttle", "#c62828"),
             ("lever_brake", "#ef6c00"), ("lever_throttle", "#ef6c00"),
             ("tact_ignition", "#1565c0"), ("tact_mode", "#1565c0"),
             ("dial", "#2f2f2f"), ("enc_body", "#5c5c5c")):
    r3.C.setdefault(k, c)


def load_parts():
    parts = {}
    for name, fn in (("back", "case_v3_3b_back_shell.STL"),
                     ("front", "case_v3_3b_front_shell.STL")):
        parts[name] = mu.read_stl(os.path.join(OUT, fn))
    z = np.load(os.path.join(PROBE, "v3_3b_components.npz"))
    for k in z.files:
        parts[k] = z[k]
    return parts


def iso(parts):
    labels = [
        ((30.0, 36.0, 22.0), "屏窗 34.5x18.5 R1（屏下压 1.2 边框）", (-30, 24)),
        ((DIAL_CX, DIAL_CY, 22.0),
         "方向盘 SW8 左侧（已避左壁连接器）\n盘 Ø14.5，盘心 (18.25,8.7)，盘顶 z22",
         (-34, -16)),
        ((BRAKE[0], BRAKE[1], 26.0),
         "刹车 SW10 (30,9) 内侧\n本体转 90° 5.8x12.8，长柄朝 +y", (-30, -20)),
        ((THROTTLE[0], THROTTLE[1], 26.0),
         "油门 SW9 (50,9) 最右\n同转 90°，两心距 20.0", (10, -20)),
        ((IGNITION[0], IGNITION[1], 24.0),
         "点火 SW6 (36.5,12.5) H4.5 轻触（帽顶 z22.5）", (-14, 24)),
        ((MODE[0], MODE[1], 23.0), "模式 SW7 (41.5,5.5) H4.5 轻触", (16, 12)),
        ((30.0, 8.0, 18.0), "半开放甲板：PCB 直接当甲板\n四周 1.5mm 凸边，SMT 在背面", (-4, -26)),
        ((30.0, 33.0, 22.0), "2xM2 自攻（顶部）+ 2 卡扣（下部）", (16, 18)),
        ((0.5, 8.5, 18.0), "USB-C 16P 开口 9.0x3.5（左壁）", (-34, -28)),
        ((50.0, 7.0, 5.0), "20mm 喇叭腔 6.6cm3（背面 Ø0.8x12）", (16, -14)),
        ((5.2, 20.0, 0.0), "SWD pogo 后盖窗 5xØ1.8", (-36, 4)),
    ]
    r3.draw(parts, os.path.join(OUT, "render_v3_3b_iso.png"),
            eye=(0.66, -0.52, 0.55), up_world=(0, 0, 1),
            title="car-edc V3.3b 左盘 / 已避左壁连接器 (60x40x22, iso review)",
            labels=labels, xlim=(-46, 104), ylim=(-32, 54))


def front(parts):
    labels = [
        ((DIAL_CX, DIAL_CY, 22.0), "方向盘 SW8 盘心 (18.25,8.7)", (6, -12)),
        ((BRAKE[0], LEVER_Y1, 24.0), "刹车长柄 柄尖 y14.9", (8, 6)),
        ((THROTTLE[0], LEVER_Y1, 24.0), "油门长柄 柄尖 y14.9", (8, 6)),
        ((IGNITION[0], IGNITION[1], 22.5), "点火", (8, 6)),
        ((MODE[0], MODE[1], 22.5), "模式", (-6, -8)),
    ]
    dims = [
        ("h", (0.0, 0.0, 18.3), (60.0, 0.0, 18.3), "60.0", -10.0),
        ("v", (0.0, 0.0, 18.3), (0.0, 40.0, 18.3), "40.0", -8.0),
        ("h", (DIAL_CX - DIAL_R, 0.9, 21.0), (DIAL_CX + DIAL_R, 0.9, 21.0),
         "盘 Ø14.5", -3.0),
        ("h", (BRAKE[0], 0.0, 21.0), (THROTTLE[0], 0.0, 21.0), "中心距 20.0", -14.0),
    ]
    r3.draw(parts, os.path.join(OUT, "render_v3_3b_front.png"),
            eye=(0.0, 0.0, 1.0), up_world=(0.0, 1.0, 0.0),
            title="car-edc V3.3b front view - reference only (NOT 1:1)",
            labels=labels, dims=dims, xlim=(-14, 78), ylim=(-22, 50))


def side(parts):
    """2D y-z section schematic (full control, no 3D projection)."""
    fig, ax = plt.subplots(figsize=(9.5, 7.2), dpi=170)
    fig.patch.set_facecolor("#ffffff")
    ax.set_facecolor("#ffffff")

    def rect(y0, y1, z0, z1, ec, ls="--", lw=0.8, fc="none", alpha=1.0):
        ax.add_patch(plt.Rectangle((y0, z0), y1 - y0, z1 - z0, fill=(fc != "none"),
                                   facecolor=None if fc == "none" else fc,
                                   ec=ec, lw=lw, ls=ls, alpha=alpha))

    BLUE, RED, ORANGE, GREEN, NAVY = "#1565c0", "#b3261e", "#ef6c00", "#2e7d32", "#1b263b"
    # shell silhouettes
    rect(0, 40, 0, 18, "#9fb3c8", "-", 0.9, "#9fb3c8", 0.55)
    rect(0, 40, 18, 22, "#c8d6e5", "-", 0.9, "#c8d6e5", 0.55)
    # devices (dashed)
    rect(2.5, 37.5, 16.4, 18.0, GREEN, "--", 0.8)
    rect(16.25, 38.25, 18.0, 20.5, NAVY, "--", 0.8)
    rect(5.0, 35.0, 6.6, 16.1, "#e07a5f", "--", 0.8)
    rect(3.0, 23.0, 1.5, 5.6, "#4a4a4a", "--", 0.8)
    rect(DIAL_CY - DIAL_R, DIAL_CY + DIAL_R, 20.0, 22.0, "#222222", "-", 1.0, "#222222", 0.75)
    rect(DIAL_CY - 5.0, DIAL_CY + 5.0, 18.0, 20.0, "#5c5c5c", "--", 0.6)
    rect(2.6, 15.4, 18.0, 25.3, RED, "--", 0.8)            # both switch bodies
    rect(LEVER_Y0, LEVER_Y1, 25.3, 31.3, ORANGE, "-", 1.0, ORANGE, 0.8)
    rect(9.95, 15.05, 18.0, 22.5, BLUE, "--", 0.7)         # ignition tact
    rect(2.95, 8.05, 18.0, 22.5, BLUE, "--", 0.7)          # mode tact
    rect(4.75, 8.25, 18.0, 21.5, "#7b1fa2", "-.", 0.8)     # J1 USB-C body x<=8.5
    rect(11.0, 17.0, 18.0, 23.0, "#7b1fa2", "-.", 0.8)     # SW1 power slide x<=10.5

    # leader labels
    def note(xy, txt, xyt, col):
        ax.annotate(txt, xy=xy, xytext=xyt, fontsize=6.4, color=col,
                    arrowprops=dict(arrowstyle="-|>", color=col, lw=0.7))

    note((DIAL_CY, 21.0), "盘 z20-22（盘顶与前面板齐平）", (24.0, 27.0), "#222222")
    note((11.5, 28.3), "长柄 z25.3-31.3\n朝 +y（朝屏幕）", (14.0, 36.0), ORANGE)
    note((6.0, 23.0), "两微动本体（转 90°）\ny2.6-15.4，z18-25.3", (-4.5, 34.0), RED)
    note((20.0, 11.0), "电池 903040 z6.6-16.1", (23.0, 8.0), "#e07a5f")
    note((30.0, 19.0), "屏模块 z18-20.5（虚线）", (28.0, 33.0), NAVY)
    note((5.0, 17.2), "PCB z16.4-18.0", (0.0, 24.0), GREEN)
    note((41.5, 20.0), "轻触 H4.5\n帽顶 z22.5", (40.0, 30.0), BLUE)
    note((7.5, 20.0), "左壁 J1/SW1 本体包络\n(内伸至 x=8.5/10.5)", (14.0, 8.5), "#7b1fa2")

    # total thickness dimension
    ax.annotate("", xy=(-5.0, 22.0), xytext=(-5.0, 0.0),
                arrowprops=dict(arrowstyle="<|-|>", color="#b3261e", lw=0.7,
                                mutation_scale=7))
    ax.text(-5.6, 11.0, "22.0 总厚", color="#b3261e", fontsize=7.0, rotation=90,
            ha="center", va="center")
    for z, txt in ((0.0, "z=0 后外面"), (22.0, "z=22 前面")):
        ax.plot([-1.0, 1.0], [z, z], color="#222222", lw=0.5)
        ax.text(-2.2, z, txt, fontsize=5.4, color="#333333", ha="right", va="center")
    ax.set_aspect("equal")
    ax.set_xlim(-15, 52)
    ax.set_ylim(-5, 38)
    ax.set_title("car-edc V3.3b side section (y-z projection, x not resolved) - reference only, mm",
                 fontsize=8.4,
                 color="#111111")
    ax.axis("off")
    fig.tight_layout(pad=0.3)
    fig.savefig(os.path.join(OUT, "render_v3_3b_side.png"), facecolor="white")
    plt.close(fig)
    print(os.path.join(OUT, "render_v3_3b_side.png"))


def main():
    parts = load_parts()
    iso(parts)
    front(parts)
    side(parts)
    print("renders ->", OUT)


if __name__ == "__main__":
    main()
