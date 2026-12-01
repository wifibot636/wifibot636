"""render_v3_2.py - review renders for V3.2-A (dial on the PCB front / deck)."""
import os
import numpy as np
import matplotlib.pyplot as plt

import meshutil as mu
import render_v3 as r3

r3.C.setdefault("dial", "#3a3a3a")
r3.LABELS.setdefault("dial", "拨盘 Ø14.5（甲板面）")

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "exports")
PROBE = os.path.join(HERE, "probe")

DIAL_CX, DIAL_CY = 51.0, 8.7
DIAL_R = 7.25
KEYS = [("油门", 14.0, 7.0, 12.8, 5.8), ("刹车", 34.0, 5.9, 12.8, 5.8)]
TACTS = [("点火", 24.0, 12.5), ("模式", 36.0, 12.5)]
POGO_X, POGO_YS = 5.2, (14.92, 17.46, 20.0, 22.54, 25.08)


def load_parts():
    parts = {}
    for name, fn in (("back", "case_v3_2_back_shell.STL"),
                     ("front", "case_v3_2_front_shell.STL")):
        parts[name] = mu.read_stl(os.path.join(OUT, fn))
    z = np.load(os.path.join(PROBE, "v3_2_components.npz"))
    for k in z.files:
        parts[k] = z[k]
    return parts


def main():
    parts = load_parts()
    for k in parts:
        if k.startswith("sw_"):
            r3.C.setdefault(k, "#c62828")
        elif k.startswith("lever_"):
            r3.C.setdefault(k, "#ef6c00")
        elif k.startswith("tact_"):
            r3.C.setdefault(k, "#1565c0")

    labels_iso = [
        ((30, 27.25, 22.0), "屏窗 34.5x18.5 R1（屏下压 1.2 边框）", (-14, 22)),
        ((30, 21.0, 20.5), "屏模块 40x22x2.5", (-40, -2)),
        ((22, 8.0, 18.0), "半开放甲板：PCB 直接当甲板\n四周 1.5mm 凸边，SMT 在背面",
         (0, -20)),
        ((14, 7.0, 32.0), "油门 SW9 (14,7) 长柄微动\n本体 12.8x5.8x7.3 + 柄 ~10", (-30, 12)),
        ((34, 5.9, 32.0), "刹车 SW10 (34,5.9) 长柄微动\n（因拨轮占位从 46,7 左移）", (6, 16)),
        ((24, 12.5, 24.0), "点火 SW6 (24,12.5) H4.5 轻触（帽顶 z22.5）", (-26, 26)),
        ((36, 12.5, 24.0), "模式 SW7 (36,12.5) H4.5 轻触（帽顶 z22.5）", (10, 26)),
        ((DIAL_CX, DIAL_CY, 22.0), "转向拨轮 SW8 Ø14.5，甲板面平贴\n盘顶 z22，轴垂直板面", (18, -6)),
        ((0.5, 8.5, 18.0), "USB-C 16P 开口 9.0x3.5（左壁）", (-30, -26)),
        ((30, 33.0, 22.0), "2xM2 自攻（顶部）+ 2 卡扣（下部）", (14, 14)),
        ((50, 7.0, 5.0), "20mm 喇叭腔 6.6cm3（背面 Ø0.8x12）", (16, -12)),
        ((POGO_X, 20.0, 0.0), "SWD pogo 后盖窗 5xØ1.8", (-34, 4)),
    ]
    r3.draw(parts, os.path.join(OUT, "render_v3_2_iso.png"),
            eye=(0.66, -0.52, 0.55), up_world=(0, 0, 1),
            title="car-edc V3.2-A racing structure (60x40x22 mm, isometric review) "
                  "- steering dial on the deck face",
            labels=labels_iso, xlim=(-44, 100), ylim=(-30, 48))

    def front_extra(ax, to_axes):
        # dial disc + centre
        ax.add_patch(plt.Circle((DIAL_CX, DIAL_CY), DIAL_R, fill=False,
                                ec="#111111", lw=1.0))
        ax.add_patch(plt.Circle((DIAL_CX, DIAL_CY), DIAL_R + 0.3, fill=False,
                                ec="#e65100", lw=0.6, ls="--"))
        ax.plot([DIAL_CX], [DIAL_CY], marker="+", ms=5.0, color="#111111")
        ax.text(DIAL_CX, DIAL_CY + DIAL_R + 1.7,
                "SW8 转向 Ø14.5 @(51.0,8.7)",
                fontsize=5.6, ha="center", va="bottom", color="#111111",
                bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="0.8", lw=0.3))
        for nm, x, y, w, h in KEYS:
            ax.add_patch(plt.Rectangle((x - w / 2, y - h / 2), w, h, fill=False,
                                       ec="#c62828", lw=0.8, ls="--"))
            ax.plot([x], [y], marker="o", ms=2.2, color="#c62828")
            ax.text(x, y + h / 2 + 1.4, nm, fontsize=7.0, ha="center",
                    va="bottom", color="#b71c1c", weight="bold",
                    bbox=dict(boxstyle="round,pad=0.18", fc="white", ec="none",
                              alpha=0.85))
        for nm, x, y in TACTS:
            ax.add_patch(plt.Rectangle((x - 2.55, y - 2.55), 5.1, 5.1, fill=False,
                                       ec="#1565c0", lw=0.8))
            ax.text(x, y, nm, fontsize=5.6, ha="center", va="center",
                    color="white", weight="bold")
        ax.text(30.0, 3.0, "DECK（半开放甲板，PCB 面）", fontsize=5.6,
                color="#444444", ha="center")

    r3.draw(parts, os.path.join(OUT, "render_v3_2_front.png"),
            eye=(0, 0, 1), up_world=(0, 1, 0),
            title="car-edc V3.2-A front view - reference only (NOT 1:1) - "
                  "dial / throttle / brake / ignition / mode",
            dims=[
                ("h", (0, 0, 22.0), (60, 0, 22.0), "60.0", -4.5),
                ("v", (0, 0, 22.0), (0, 40, 22.0), "40.0", -3.0),
                ("h", (12.75, 36.5, 22.0), (47.25, 36.5, 22.0), "34.5 屏窗", 2.2),
                ("v", (30, 18.0, 22.0), (30, 36.5, 22.0), "18.5", 24.0),
                ("h", (DIAL_CX - DIAL_R, 0.0, 22.0), (DIAL_CX + DIAL_R, 0.0, 22.0),
                 "14.5 拨盘", -1.6),
            ],
            extra=front_extra, xlim=(-10, 74), ylim=(-10, 48))

    # ---------------------------------------------------------------- side
    side_parts = {k: parts[k] for k in ("back", "front")}

    def side_extra(ax, to_axes):
        # NOTE: this view looks along +x, so screen x = case y, screen y = case z.
        # front-shell bottom rim (y 0..2.5) exists only z 18..19.5
        ax.add_patch(plt.Rectangle((0.0, 18.0), 2.5, 1.5, fill=False, ls=":",
                                   ec="#0b6e4f", lw=0.7))
        ax.text(0.0, 17.2, "底条 z18–19.5", fontsize=4.8, color="#0b6e4f")
        # dial disc seen edge-on: y 1.45..15.95, z 20..22
        ax.add_patch(plt.Rectangle((DIAL_CY - DIAL_R, 20.0), 2 * DIAL_R, 2.0,
                                   fill=False, ls="--", ec="#111111", lw=0.9))
        ax.plot([DIAL_CY - DIAL_R, DIAL_CY + DIAL_R], [21.0, 21.0],
                color="#111111", lw=0.5)
        ax.text(DIAL_CY + DIAL_R + 1.0, 21.0,
                "SW8 拨盘 Ø14.5（盘 z20–22，本体 z18–20）", fontsize=5.2,
                va="center")
        ax.annotate("", (0.0, 19.5), (0.0, 20.0), arrowprops=dict(
            arrowstyle="<->", lw=0.6, color="#0b6e4f"))
        ax.text(-0.6, 19.75, "盘底与底条顶间隙 0.5（无让位槽）", fontsize=4.6,
                rotation=90, va="center", ha="center", color="#0b6e4f")
        for nm, x, y, w, h in KEYS:
            ax.add_patch(plt.Rectangle((y - w / 2, 18.0), w, 7.3, fill=False,
                                       ls="--", ec="#c62828", lw=0.7))
            ax.plot([y, y], [25.3, 35.3], color="#ef6c00", lw=0.7, ls=":")
            ax.text(y - w / 2, 36.0, nm + " 柄", fontsize=5.2, color="#c62828")
        for nm, x, y in TACTS:
            ax.add_patch(plt.Rectangle((y - 2.55, 18.0), 5.1, 4.5, fill=False,
                                       ls="--", ec="#1565c0", lw=0.6))
            ax.text(y - 2.55, 23.1, nm + " H4.5", fontsize=4.8, color="#1565c0")
        ax.annotate("", (0.0, 6.6), (0.0, 16.1), arrowprops=dict(
            arrowstyle="<->", lw=0.6, color="#0b6e4f"))
        ax.text(-1.2, 11.3, "battery 903040 z6.6–16.1", fontsize=4.8,
                rotation=90, va="center", ha="center", color="#0b6e4f")

    r3.draw(side_parts, os.path.join(OUT, "render_v3_2_side.png"),
            eye=(1, 0, 0), up_world=(0, 0, 1),
            title="car-edc V3.2-A right-side view - reference only (NOT 1:1) - "
                  "z stack / dial on deck / ports",
            dims=[("v", (0, 0, 0), (0, 0, 22.0), "22.0", -3.2)],
            extra=side_extra, xlim=(-6, 46), ylim=(-4, 42))
    print("renders ->", OUT)


if __name__ == "__main__":
    main()
