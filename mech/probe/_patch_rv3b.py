"""_patch_rv3b.py - side view cleanup: shells only + dashed component silhouettes."""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(HERE, "render_v3.py")
s = io.open(p, encoding="utf-8").read()

start = s.index("    def side_extra(ax, to_axes):")
end = s.index("if __name__ == \"__main__\":")
new = '''    def side_extra(ax, to_axes):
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
         title="car-edc V3 right-side view 1:1 (mm) - z stack / wheel / ports",
         extra=side_extra, xlim=(-10, 64), ylim=(-6, 38))


'''
s = s[:start] + new + s[end:]
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("patched", p)
