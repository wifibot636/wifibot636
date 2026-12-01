"""render_v3_1.py - review renders for the V3.1 draft (flat dial under the PCB).

Reuses the drawing engine of render_v3.py; only the parts, the labels and the
side-view silhouettes change.
"""
import os
import numpy as np
import matplotlib.pyplot as plt

import meshutil as mu
import render_v3 as r3

r3.C.setdefault("dial", "#222222")
r3.LABELS.setdefault("dial", "拨盘 Ø14.5（平贴）")

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "exports")
PROBE = os.path.join(HERE, "probe")

# dial (flat under the PCB) - same numbers as build_v3_1.py
DIAL_CX, DIAL_CY = 55.75, 10.0
DIAL_Z0, DIAL_Z1 = 12.4, 16.4
SLOT_Y0, SLOT_Y1 = 2.45, 17.55
RGB_X, RGB_YS = 4.0, (19.0, 21.0, 23.0)
POGO_X, POGO_YS = 5.2, (14.92, 17.46, 20.0, 22.54, 25.08)


def load_parts():
    parts = {}
    for name, fn in (("back", "case_v3_1_back_shell.STL"),
                     ("front", "case_v3_1_front_shell.STL")):
        parts[name] = mu.read_stl(os.path.join(OUT, fn))
    z = np.load(os.path.join(PROBE, "v3_1_components.npz"))
    for k in z.files:
        parts[k] = z[k]
    return parts


def main():
    parts = load_parts()

    # ------------------------------------------------------------------ iso
    labels_iso = [
        ((30, 27.25, 22.0), "屏窗 34.5x18.5 R1（屏下压 1.2 边框）", (-8, 20)),
        ((30, 20.5, 20.5), "屏模块 40x22x2.5", (-36, -3)),
        ((20, 8.0, 18.0), "半开放甲板：PCB 直接当甲板\n四周 1.5mm 凸边，SMT 在背面",
         (2, -18)),
        ((14, 7.0, 35.0), "长柄微动 x2（油门左 / 刹车右）\n本体 12.8x5.8x7.3 + 打印长柄 ~10",
         (-22, 11)),
        ((DIAL_CX, DIAL_CY, 14.4), "SIQ-02FVS3-360 拨盘 Ø14.5 平贴\n轴垂直板面，盘下 4mm，"
         "轮缘露出 3mm", (14, -8)),
        ((0.0, 8.5, 18.0), "USB-C 16P 开口 9.0x3.5\n（左侧壁，插头让位）", (-26, -24)),
        ((0.0, 14.0, 17.5), "电源开关 13x6", (-30, -13)),
        ((30, 32.0, 22.0), "2xM2 自攻（顶部）+ 2 卡扣（下部）", (12, 14)),
        ((50, 7.0, 5.0), "20mm 喇叭腔 6.6cm3\n（背面 Ø0.8 孔阵 x12）", (16, -10)),
        ((24, 12.5, 23.6), "启动/模式 2x5.1 轻触（露头无帽）", (-24, 18)),
        ((RGB_X, 21.0, 22.0), "RGB 导光窗 3xØ1.8", (-30, 6)),
        ((POGO_X, 20.0, 0.0), "SWD pogo 后盖窗 5xØ1.8", (-34, 2)),
    ]
    r3.draw(parts, os.path.join(OUT, "render_v3_1_iso.png"),
            eye=(0.62, -0.55, 0.56), up_world=(0, 0, 1),
            title="car-edc V3.1 racing structure (60x40x22 mm, isometric review) "
                  "- dial flat under PCB",
            labels=labels_iso, xlim=(-40, 98), ylim=(-26, 46))

    # ---------------------------------------------------------------- front
    def front_extra(ax, to_axes):
        for x, yy in ((14.0, 7.0), (46.0, 7.0)):
            ax.plot([x], [yy], marker="o", ms=2.0, color="#b3261e")
        for x, yy in ((24.0, 12.5), (36.0, 12.5)):
            ax.plot([x], [yy], marker="s", ms=2.0, color="#3a86ff")
        # dial rim seen edge-on behind the right-wall slot
        ax.add_patch(plt.Rectangle((57.5, SLOT_Y0), 2.5, SLOT_Y1 - SLOT_Y0,
                                   fill=False, ls="--", ec="#222222", lw=0.7))
        ax.plot([RGB_X] * len(RGB_YS), list(RGB_YS), marker="o", ms=1.6,
                ls="none", color="#7b2cbf")
        ax.plot([POGO_X] * len(POGO_YS), list(POGO_YS), marker="o", ms=1.4,
                ls="none", color="#0b6e4f")
        ax.text(30.0, 4.2, "DECK: PCB 甲板（半开放）", fontsize=6.0,
                color="#444444", ha="center")

    r3.draw(parts, os.path.join(OUT, "render_v3_1_front.png"),
            eye=(0, 0, 1), up_world=(0, 1, 0),
            title="car-edc V3.1 front view - reference only (NOT 1:1) - window / "
                  "deck / dial slot / RGB / pogo",
            dims=[
                ("h", (0, 0, 22.0), (60, 0, 22.0), "60.0", -4.5),
                ("v", (0, 0, 22.0), (0, 40, 22.0), "40.0", -3.0),
                ("h", (12.75, 36.5, 22.0), (47.25, 36.5, 22.0), "34.5 屏窗", 2.2),
                ("v", (30, 18.0, 22.0), (30, 36.5, 22.0), "18.5", 24.0),
                ("v", (58.5, SLOT_Y0, 22.0), (58.5, SLOT_Y1, 22.0),
                 "15.1 拨盘槽", 6.0),
            ],
            extra=front_extra, xlim=(-10, 72), ylim=(-9, 46))

    # ----------------------------------------------------------------- side
    def side_extra(ax, to_axes):
        stack = [(0.0, 1.5, "后板 1.5"), (1.5, 5.6, "喇叭腔 4.1"),
                 (5.6, 6.6, "腔盖 1.0"), (6.6, 16.1, "电池 9.5"),
                 (16.1, 16.4, "间隙"), (16.4, 18.0, "PCB 1.6"),
                 (18.0, 20.5, "屏 2.5"), (20.5, 22.0, "前板 1.5")]
        x0, x1 = 42.5, 45.0
        for z0, z1, txt in stack:
            ax.add_patch(plt.Rectangle((x0, z0), x1 - x0, z1 - z0,
                                       facecolor="#e8edf3", edgecolor="#555555",
                                       lw=0.4))
            ax.plot([x1, x1 + 1.2], [(z0 + z1) / 2, (z0 + z1) / 2],
                    color="#999999", lw=0.35)
            if z1 - z0 >= 1.0:
                ax.text(x1 + 1.8, (z0 + z1) / 2, txt + "  z %.1f-%.1f" % (z0, z1),
                        fontsize=4.9, color="#333333", ha="left", va="center")
        ax.text(x0 + 1.2, 22.8, "z 层叠", fontsize=5.0, color="#333333",
                ha="center")
        # FLAT dial under the PCB: a 4 mm high, 15.1 mm wide slab
        ax.add_patch(plt.Rectangle((SLOT_Y0, DIAL_Z0), SLOT_Y1 - SLOT_Y0,
                                   DIAL_Z1 - DIAL_Z0, fill=False, ls="--",
                                   ec="#b3261e", lw=0.8))
        ax.plot([DIAL_CY], [(DIAL_Z0 + DIAL_Z1) / 2], marker="+", ms=5.0,
                color="#b3261e")
        ax.text(20.0, 10.4, "拨盘 Ø14.5 平贴（板下 4mm，缘露 3mm）",
                fontsize=4.9, color="#b3261e", ha="center", va="bottom", bbox=dict(facecolor="white", alpha=0.82, edgecolor="none", pad=0.8))
        # microswitch + printed lever (protrudes off the deck front)
        ax.add_patch(plt.Rectangle((4.1, 22.0), 5.8, 7.3, fill=False, ls=":",
                                   ec="#8d1d1d", lw=0.6))
        ax.add_patch(plt.Rectangle((5.5, 29.3), 3.0, 10.0, fill=False, ls=":",
                                   ec="#997a00", lw=0.6))
        ax.text(9.2, 33.5, "微动+长柄（凸出甲板 15.3）", fontsize=4.7,
                color="#555555", ha="left", va="center")
        # side-wall openings (on the far wall here)
        ax.add_patch(plt.Rectangle((2.0, 16.0), 9.0, 3.5, fill=False,
                                   ec="#0b6e4f", lw=0.8))
        ax.text(11.6, 17.8, "USB-C 9.0x3.5", fontsize=4.7, color="#0b6e4f",
                ha="left", va="center", bbox=dict(facecolor="white", alpha=0.82, edgecolor="none", pad=0.8))
        ax.add_patch(plt.Rectangle((12.0, 5.0), 4.0, 14.5, fill=False,
                                   ec="#7d4f00", lw=0.8))
        ax.text(12.6, 3.6, "电源开关 13x6", fontsize=4.7, color="#7d4f00",
                ha="left", va="center", bbox=dict(facecolor="white", alpha=0.82, edgecolor="none", pad=0.8))
        # RGB + pogo windows (bezel / back plate) as hidden marks
        ax.plot(list(RGB_YS), [21.7] * len(RGB_YS), marker="o", ms=2.0,
                ls="none", color="#7b2cbf")
        ax.text(max(RGB_YS) + 1.4, 21.7, "RGB 3xØ1.8 @y19/21/23", fontsize=4.5,
                color="#7b2cbf", ha="left", va="center", bbox=dict(facecolor="white", alpha=0.82, edgecolor="none", pad=0.8))
        ax.text(6.0, -2.4, "y=0（机身下缘）", fontsize=4.7, color="#777777",
                ha="center")

    side_parts = {k: parts[k] for k in ("back", "front") if k in parts}
    r3.draw(side_parts, os.path.join(OUT, "render_v3_1_side.png"),
            eye=(1, 0, 0), up_world=(0, 0, 1),
            title="car-edc V3.1 right-side view - reference only (NOT 1:1) - "
                  "z stack / flat dial / ports",
            extra=side_extra, xlim=(-10, 64), ylim=(-6, 38))


if __name__ == "__main__":
    main()
