"""render_v3.py - annotated review renders for the V3 (racing) structure.

Three views:
  exports/render_v3_iso.png    isometric assembly (shells + component proxies)
  exports/render_v3_front.png  orthographic front view with dimensions
  exports/render_v3_side.png   orthographic right-side view with the z stack

Pure numpy + matplotlib (painter's algorithm, flat Lambert shading).
"""
import os
import math
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.collections import PolyCollection
import matplotlib.patheffects as pe

# CJK font for the Chinese annotations
for _f in ("C:/Windows/Fonts/msyh.ttc", "C:/Windows/Fonts/simhei.ttf"):
    if os.path.exists(_f):
        font_manager.fontManager.addfont(_f)
        matplotlib.rcParams["font.family"] = font_manager.FontProperties(fname=_f).get_name()
        break
matplotlib.rcParams["axes.unicode_minus"] = False

import meshutil as mu

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "exports")
PROBE = os.path.join(HERE, "probe")

C = dict(
    back="#9fb3c8", front="#c8d6e5", pcb="#2e7d32", screen="#1b263b",
    battery="#e07a5f", speaker="#4a4a4a", wheel="#222222",
    enc_body="#5c5c5c", msw="#b3261e", lever="#ffb703", tact="#3a86ff",
)
LABELS = dict(
    back="后壳 back shell", front="前壳 front shell", pcb="PCB 55x35x1.6",
    screen="屏模块 40x22x2.5", battery="电池 903040", speaker="20mm 喇叭",
    wheel="拨轮 Ø14.5", enc_body="编码器本体", msw0="微动 油门",
    msw1="微动 刹车", lever0="打印长柄", lever1="打印长柄",
    tact0="启动 5.1 轻触", tact1="模式 5.1 轻触",
)
DIM = "#b3261e"
INK = "#222222"


def load_parts():
    parts = {}
    for name, fn in (("back", "case_v3_back_shell.STL"), ("front", "case_v3_front_shell.STL")):
        parts[name] = mu.read_stl(os.path.join(OUT, fn))
    z = np.load(os.path.join(PROBE, "v3_components.npz"))
    for k in z.files:
        parts[k] = z[k]
    return parts


def basis(eye, up_world):
    view = np.array(eye, dtype=np.float64)
    view /= np.linalg.norm(view)
    up_world = np.array(up_world, dtype=np.float64)
    right = np.cross(up_world, view)
    right /= np.linalg.norm(right)
    up = np.cross(view, right)
    return right, up, view


def project(pts, right, up, view):
    p = np.asarray(pts, dtype=np.float64)
    return np.stack([p @ right, p @ up], axis=-1), p @ view


def draw(parts, out_png, eye, up_world=(0, 0, 1), title="", xlim=None, ylim=None,
         labels=None, dims=None, extra=None, max_pts=None, figsize=(9.5, 7.2), dpi=170):
    right, up, view = basis(eye, up_world)
    light = np.array([0.35, 0.45, 0.82])
    light /= np.linalg.norm(light)

    tris_all, cols_all, names = [], [], []
    for name, tris in parts.items():
        uv, depth = project(tris.reshape(-1, 3), right, up, view)
        uv = uv.reshape(-1, 3, 2)
        d = depth.reshape(-1, 3).mean(axis=1)
        e1 = tris[:, 1] - tris[:, 0]
        e2 = tris[:, 2] - tris[:, 0]
        n = np.cross(e1, e2)
        ln = np.linalg.norm(n, axis=1)
        ln[ln < 1e-12] = 1.0
        n = n / ln[:, None]
        shade = 0.30 + 0.70 * np.abs(np.clip(n @ light, 0.0, 1.0))
        key = name if name in C else name.rstrip("0123456789")
        base = np.array(matplotlib.colors.to_rgb(C[key]))
        cc = np.clip(base[None, :] * shade[:, None], 0.0, 1.0)
        cc = np.concatenate([cc, np.ones((len(cc), 1))], axis=1)
        tris_all.append(uv)
        cols_all.append(cc)
        names.append(name)

    uv = np.concatenate(tris_all)
    cols = np.concatenate(cols_all)
    depth = np.concatenate([project(parts[n].reshape(-1, 3), right, up, view)[1]
                            .reshape(-1, 3).mean(axis=1) for n in parts])
    order = np.argsort(depth)

    fig, ax = plt.subplots(figsize=figsize, dpi=dpi)
    fig.patch.set_facecolor("#ffffff")
    ax.set_facecolor("#ffffff")
    ax.add_collection(PolyCollection(uv[order], facecolors=cols[order],
                                     edgecolors="none", antialiaseds=False))
    ax.autoscale_view()
    ax.set_aspect("equal")
    ax.axis("off")

    def to_axes(pt3):
        p2, _ = project(np.asarray(pt3, dtype=np.float64), right, up, view)
        return p2

    arrow = dict(arrowstyle="-|>", color=INK, lw=0.7, shrinkA=0, shrinkB=2)
    if labels:
        for anchor, text, (dx, dy) in labels:
            p = to_axes(anchor)
            ax.annotate(text, xy=(p[0], p[1]), xytext=(p[0] + dx, p[1] + dy),
                        fontsize=6.4, color=INK, ha="left", va="center",
                        arrowprops=arrow,
                        bbox=dict(boxstyle="round,pad=0.22", fc="white",
                                  ec="0.75", lw=0.4, alpha=0.92))
    if dims:
        for kind, a, b, txt, off in dims:
            pa = to_axes(a)
            pb = to_axes(b)
            if kind == "h":
                y = pa[1] + off
                ax.plot([pa[0], pa[0]], [pa[1], y], color=DIM, lw=0.45)
                ax.plot([pb[0], pb[0]], [pb[1], y], color=DIM, lw=0.45)
                ax.annotate("", xy=(pb[0], y), xytext=(pa[0], y),
                            arrowprops=dict(arrowstyle="<|-|>", color=DIM, lw=0.6,
                                            mutation_scale=6))
                ax.text((pa[0] + pb[0]) / 2, y + 0.8, txt, color=DIM, fontsize=6.2,
                        ha="center", va="bottom")
            else:
                x = pa[0] + off
                ax.plot([pa[0], x], [pa[1], pa[1]], color=DIM, lw=0.45)
                ax.plot([pb[0], x], [pb[1], pb[1]], color=DIM, lw=0.45)
                ax.annotate("", xy=(x, pb[1]), xytext=(x, pa[1]),
                            arrowprops=dict(arrowstyle="<|-|>", color=DIM, lw=0.6,
                                            mutation_scale=6))
                ax.text(x - 0.6, (pa[1] + pb[1]) / 2, txt, color=DIM, fontsize=6.2,
                        ha="right", va="center", rotation=90)
    if extra:
        extra(ax, to_axes)
    if xlim:
        ax.set_xlim(*xlim)
    if ylim:
        ax.set_ylim(*ylim)
    ax.set_title(title, fontsize=8.4, color="#111111")
    fig.tight_layout(pad=0.3)
    fig.savefig(out_png, facecolor="white")
    plt.close(fig)
    print(out_png)


def main():
    parts = load_parts()

    # ---------------------------------------------------------------- iso view
    labels_iso = [
        ((30, 27.25, 22.0), "屏窗 34.5x18.5 R1（屏下压 1.2 边框）", (-6, 21)),
        ((30, 20.5, 20.5), "屏模块 40x22x2.5", (-34, -2)),
        ((20, 8.0, 18.0), "半开放甲板：PCB 直接当甲板\n四周 1.5mm 凸边，SMT 在背面", (2, -18)),
        ((14, 7.0, 35.0), "长柄微动 x2（油门左 / 刹车右）\n本体 12.8x5.8x7.3 + 打印长柄 ~10", (-20, 10)),
        ((60, 10.0, 14.0), "SIQ-02FVS3-360 拨轮 Ø14.5\n轴沿 X，轮缘露出 3mm，侧壁开槽", (16, -6)),
        ((0.0, 8.5, 18.0), "USB-C 16P 开口 9.0x3.5\n（左侧壁，插头让位）", (-26, -26)),
        ((0.0, 14.0, 17.5), "电源开关 13x6", (-30, -14)),
        ((30, 32.0, 22.0), "2xM2 自攻（顶部）+ 2 卡扣（下部）", (12, 14)),
        ((50, 7.0, 5.0), "20mm 喇叭腔 6.6cm3\n（背面 Ø0.8 孔阵 x12）", (16, -10)),
        ((24, 12.5, 23.6), "启动/模式 2x5.1 轻触（露头无帽）", (-24, 18)),
    ]
    draw(parts, os.path.join(OUT, "render_v3_iso.png"),
         eye=(0.62, -0.55, 0.56), up_world=(0, 0, 1),
         title="car-edc V3 racing structure v3.0  (60x40x22 mm, isometric review)",
         labels=labels_iso, xlim=(-34, 96), ylim=(-24, 44))

    # -------------------------------------------------------------- front view
    def front_extra(ax, to_axes):
        for x, yy in ((14.0, 7.0), (46.0, 7.0)):
            ax.plot([x], [yy], marker="o", ms=2.0, color="#b3261e")
        for x, yy in ((24.0, 12.5), (36.0, 12.5)):
            ax.plot([x], [yy], marker="s", ms=2.0, color="#3a86ff")
        ax.plot([60.0], [10.0], marker="o", ms=2.4, color="#222222")
        ax.text(30.0, 4.2, "DECK: PCB 甲板（半开放）", fontsize=6.0, color="#444444",
                ha="center")

    draw(parts, os.path.join(OUT, "render_v3_front.png"),
         eye=(0, 0, 1), up_world=(0, 1, 0),
         title="car-edc V3 front view - reference only (NOT 1:1) - window / deck / wheel slot / ports",
         dims=[
             ("h", (0, 0, 22.0), (60, 0, 22.0), "60.0", -4.5),
             ("v", (0, 0, 22.0), (0, 40, 22.0), "40.0", -3.0),
             ("h", (12.75, 36.5, 22.0), (47.25, 36.5, 22.0), "34.5 屏窗", 2.2),
             ("v", (30, 18.0, 22.0), (30, 36.5, 22.0), "18.5", 24.0),
         ],
         extra=front_extra, xlim=(-10, 70), ylim=(-9, 46))

    # --------------------------------------------------------------- side view
    def side_extra(ax, to_axes):
        stack = [(0.0, 1.5, "后板 1.5"), (1.5, 5.6, "喇叭腔 4.1"),
                 (5.6, 6.6, "腔盖 1.0"), (6.6, 16.1, "电池 9.5"),
                 (16.1, 16.4, "间隙 0.3"), (16.4, 18.0, "PCB 1.6"),
                 (18.0, 20.5, "屏 2.5"), (20.5, 22.0, "前板 1.5")]
        x0, x1 = 42.5, 45.0
        for z0, z1, txt in stack:
            ax.add_patch(plt.Rectangle((x0, z0), x1 - x0, z1 - z0,
                                       facecolor="#e8edf3", edgecolor="#555555",
                                       lw=0.4))
            ax.plot([x1, x1 + 1.2], [(z0 + z1) / 2, (z0 + z1) / 2],
                    color="#999999", lw=0.35)
            ax.text(x1 + 1.8, (z0 + z1) / 2, txt + "  z %.1f-%.1f" % (z0, z1),
                    fontsize=4.9, color="#333333", ha="left", va="center")
        ax.text(x0 + 1.2, 22.8, "z 层叠", fontsize=5.0, color="#333333", ha="center")

        # component silhouettes (dashed) - side view is a y-z section
        ax.add_patch(plt.Circle((10.0, 14.0), 7.25, fill=False, ls="--",
                                ec="#b3261e", lw=0.7))
        ax.plot([10.0], [14.0], marker="+", ms=4.0, color="#b3261e")
        ax.plot([3.0, 3.0], [10.0, 20.0], ls="--", color="#b3261e", lw=0.5)
        # microswitch + printed lever (protrudes above the deck)
        ax.add_patch(plt.Rectangle((4.1, 22.0), 5.8, 7.3, fill=False, ls=":",
                                   ec="#8d1d1d", lw=0.6))
        ax.add_patch(plt.Rectangle((5.5, 29.3), 3.0, 10.0, fill=False, ls=":",
                                   ec="#997a00", lw=0.6))
        ax.text(9.2, 33.5, "微动+长柄（凸出甲板 15.3）", fontsize=4.7,
                color="#555555", ha="left", va="center")
        # side-wall openings
        ax.add_patch(plt.Rectangle((2.0, 16.0), 9.0, 3.5, fill=False,
                                   ec="#0b6e4f", lw=0.8))
        ax.text(11.6, 17.8, "USB-C 9.0x3.5", fontsize=4.7, color="#0b6e4f",
                ha="left", va="center")
        ax.add_patch(plt.Rectangle((12.0, 5.0), 4.0, 14.5, fill=False,
                                   ec="#7d4f00", lw=0.8))
        ax.text(12.6, 3.6, "电源开关 13x6", fontsize=4.7, color="#7d4f00",
                ha="left", va="center")
        ax.text(6.0, -2.4, "y=0（机身下缘）", fontsize=4.7, color="#777777",
                ha="center")
        ax.text(20.0, 24.8, "拨轮 Ø14.5（轮缘露出 3mm）", fontsize=4.9,
                color="#b3261e", ha="center", va="bottom")

    side_parts = {k: parts[k] for k in ("back", "front") if k in parts}
    draw(side_parts, os.path.join(OUT, "render_v3_side.png"),
         eye=(1, 0, 0), up_world=(0, 0, 1),
         title="car-edc V3 right-side view - reference only (NOT 1:1) - z stack / wheel / ports",
         extra=side_extra, xlim=(-10, 64), ylim=(-6, 38))


if __name__ == "__main__":
    main()
