"""render_case.py - quick shaded PNG renders of the exported STLs (no CAD needed).

Painter's-algorithm software renderer: every triangle is projected on an
orthographic camera, sorted by depth and drawn with Lambertian shading.  Two
views are produced: the front shell seen from the front/top/right and the back
shell seen from the back/top/left.
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection

import meshutil as mu

HERE = os.path.dirname(os.path.abspath(__file__))
EXPORTS = os.path.join(HERE, "exports")


def camera(eye_dir, up_world=(0.0, 1.0, 0.0)):
    """Orthographic camera looking along -eye_dir (device mm coordinates)."""
    view = np.asarray(eye_dir, dtype=np.float64)
    view = view / np.linalg.norm(view)
    up_world = np.asarray(up_world, dtype=np.float64)
    right = np.cross(up_world, view)
    right /= np.linalg.norm(right)
    up = np.cross(view, right)
    up /= np.linalg.norm(up)
    return right, up, view


def render(tris, out_png, eye_dir, up_world=(0.0, 1.0, 0.0), title="",
           bg="#f6f7f9"):
    right, up, view = camera(eye_dir, up_world)
    light = np.array([0.30, 0.55, 0.78])
    light /= np.linalg.norm(light)

    v = tris.reshape(-1, 3)
    p2 = np.stack([v @ right, v @ up], axis=1).reshape(-1, 3, 2)
    depth = (v @ view).reshape(-1, 3).mean(axis=1)

    e1 = tris[:, 1] - tris[:, 0]
    e2 = tris[:, 2] - tris[:, 0]
    n = np.cross(e1, e2)
    ln = np.linalg.norm(n, axis=1)
    ln[ln < 1e-12] = 1.0
    n = n / ln[:, None]
    shade = 0.28 + 0.72 * np.abs(np.clip(n @ light, -1.0, 1.0))
    base = np.array([0.62, 0.72, 0.85])
    cols = np.clip(base[None, :] * shade[:, None], 0.0, 1.0)
    cols = np.concatenate([cols, np.ones((len(cols), 1))], axis=1)

    order = np.argsort(depth)
    fig, ax = plt.subplots(figsize=(7.4, 6.0), dpi=170)
    fig.patch.set_facecolor(bg)
    ax.set_facecolor(bg)
    ax.add_collection(PolyCollection(p2[order], facecolors=cols[order],
                                     edgecolors="none", antialiaseds=False))
    ax.autoscale_view()
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(title, fontsize=9.5, color="#333333")
    fig.tight_layout(pad=0.4)
    fig.savefig(out_png, facecolor=bg)
    plt.close(fig)
    return out_png


def main():
    back = mu.read_stl(os.path.join(EXPORTS, "case_pocket_v031_back_shell.STL"))
    front = mu.read_stl(os.path.join(EXPORTS, "case_pocket_v031_front_shell.STL"))
    p1 = render(front, os.path.join(EXPORTS, "render_v031_front_shell.png"),
                (0.42, -0.34, 0.84),
                title="car-edc v0.3.1 front shell 60x40x18 (outer face, mm)")
    p2 = render(back, os.path.join(EXPORTS, "render_v031_back_shell.png"),
                (0.42, -0.34, 0.84),
                title="car-edc v0.3.1 back shell 60x40x18 (inner face, mm)")
    print(p1)
    print(p2)


if __name__ == "__main__":
    main()
