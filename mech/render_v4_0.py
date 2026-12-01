"""render_v4_0.py - v4.0 screen-bay review renders (painter's algorithm).

Two reference images (NOT 1:1):
  * render_v4_0_iso.png     - front shell removed: bare FPC panel in the bay,
                              FPC bend path, FPC connector, PCB, battery
  * render_v4_0_explode.png  - exploded z stack of the screen bay
The frozen v3.3e shell STLs are only used as visual context; nothing is rebuilt.
"""
import os
import numpy as np

import render_v3 as r3
import meshutil as mu

HERE = os.path.dirname(os.path.abspath(__file__))
EXPORTS = os.path.join(HERE, "exports")

W, H = 60.0, 40.0
SCR_CX, SCR_CY = 30.0, 27.25
PAN_W, PAN_H, PAN_T = 36.28, 19.39, 1.4
PAN_Z0 = 20.0
WIN_W, WIN_H = 35.6, 18.6
PCB_Z0, PCB_Z1 = 16.4, 18.0
FPC_EXIT = (48.14, 27.25)
CONN = (40.0, 20.0)

# extra colours (r3.C is a dict of name -> colour)
r3.C.setdefault("screen_panel", "#12354f")
r3.C.setdefault("screen_frame", "#d7e0ea")
r3.C.setdefault("fpc", "#ff8f00")
r3.C.setdefault("conn", "#37474f")


def box_tris(x0, y0, z0, x1, y1, z1):
    """Axis aligned box -> 12 triangles."""
    v = np.array([[x0, y0, z0], [x1, y0, z0], [x1, y1, z0], [x0, y1, z0],
                  [x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1]])
    quads = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4),
             (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    tris = []
    for a, b, c, d in quads:
        tris.append([v[a], v[b], v[c]])
        tris.append([v[a], v[c], v[d]])
    return np.array(tris, dtype=np.float64)


def ribbon(points, width, thick):
    """Polyline -> a thin ribbon approximated by boxes per segment."""
    out = []
    p = np.asarray(points, dtype=np.float64)
    for i in range(len(p) - 1):
        a, b = p[i], p[i + 1]
        mid = (a + b) / 2.0
        dx, dy, dz = np.abs(b - a)
        if dz > max(dx, dy):
            out.append(box_tris(mid[0] - width / 2, mid[1] - thick / 2, min(a[2], b[2]),
                                mid[0] + width / 2, mid[1] + thick / 2, max(a[2], b[2])))
        elif dx > dy:
            out.append(box_tris(min(a[0], b[0]), mid[1] - width / 2, mid[2] - thick / 2,
                                max(a[0], b[0]), mid[1] + width / 2, mid[2] + thick / 2))
        else:
            out.append(box_tris(mid[0] - width / 2, min(a[1], b[1]), mid[2] - thick / 2,
                                mid[0] + width / 2, max(a[1], b[1]), mid[2] + thick / 2))
    return np.concatenate(out)


def build_parts(dz_panel=0.0, dz_frame=0.0, dz_fpc=0.0, explode=False, with_front=False):
    back = mu.read_stl(os.path.join(EXPORTS, "case_v3_3e_back_shell.STL"))
    parts = {"back": back}
    if with_front:
        front = mu.read_stl(os.path.join(EXPORTS, "case_v3_3e_front_shell.STL"))
        parts["front"] = front

    # PCB + battery + FPC connector
    parts["pcb"] = box_tris(2.5, 2.5, PCB_Z0, 57.5, 37.5, PCB_Z1)
    parts["battery"] = box_tris(8.0, 5.0, 6.6, 48.0, 35.0, 16.1)
    parts["conn"] = box_tris(CONN[0] - 4.0, CONN[1] - 2.5, PCB_Z1,
                             CONN[0] + 4.0, CONN[1] + 2.5, PCB_Z1 + 1.0)

    # bare panel + window frame (frame only in the exploded view)
    parts["screen_panel"] = box_tris(SCR_CX - PAN_W / 2, SCR_CY - PAN_H / 2,
                                     PAN_Z0 + dz_panel,
                                     SCR_CX + PAN_W / 2, SCR_CY + PAN_H / 2,
                                     PAN_Z0 + PAN_T + dz_panel)
    if explode:
        f0 = 22.0 + dz_frame
        parts["screen_frame"] = np.concatenate([
            box_tris(SCR_CX - WIN_W / 2 - 1.2, SCR_CY - WIN_H / 2 - 1.2, f0,
                     SCR_CX + WIN_W / 2 + 1.2, SCR_CY - WIN_H / 2, f0 + 0.6),
            box_tris(SCR_CX - WIN_W / 2 - 1.2, SCR_CY + WIN_H / 2, f0,
                     SCR_CX + WIN_W / 2 + 1.2, SCR_CY + WIN_H / 2 + 1.2, f0 + 0.6),
            box_tris(SCR_CX - WIN_W / 2 - 1.2, SCR_CY - WIN_H / 2, f0,
                     SCR_CX - WIN_W / 2, SCR_CY + WIN_H / 2, f0 + 0.6),
            box_tris(SCR_CX + WIN_W / 2, SCR_CY - WIN_H / 2, f0,
                     SCR_CX + WIN_W / 2 + 1.2, SCR_CY + WIN_H / 2, f0 + 0.6)])

    # FPC: panel short edge -> down -> connector
    ex, ey = FPC_EXIT
    path = [(ex, ey, PAN_Z0 + dz_panel + 0.2),
            (ex, ey, 18.9 + dz_fpc),
            (ex - 1.6, ey, 18.05 + dz_fpc),
            (CONN[0] + 3.2, CONN[1], PCM := 18.05 + dz_fpc)]
    parts["fpc"] = ribbon(path, 0.35, 6.0)
    return parts


def labels_iso(dz_panel=0.0):
    ex, ey = FPC_EXIT
    return [
        ((SCR_CX, SCR_CY, PAN_Z0 + dz_panel + PAN_T), "裸屏面板 36.28x19.39x1.4（z20.0-21.4，前面 21.4）", (-10, 26)),
        ((SCR_CX, SCR_CY + 9.7, 21.4), "窗口 35.6x18.6 R1（面板上留 0.66 遮光边）", (18, 20)),
        ((ex, ey, 19.6), "FPC 20.09 从短边出 → 下折 r0.8 → 板顶座", (16, 12)),
        ((CONN[0], CONN[1], PCB_Z1 + 1.0), "FPC 座候选 A (40,20)；居中 (30,20) 需 25.4>20.09 不可行", (-6, -24)),
        ((30.0, 6.0, PCB_Z1), "PCB 55x35（甲板）z16.4-18.0", (-4, -30)),
        ((28.0, 20.0, 11.0), "电池 903040 z6.6-16.1（不动）", (26, -14)),
        ((30.0, 37.5, 17.5), "后壳：喇叭腔 6.6cm³ / SWD 窗 / 2×M2 不变", (2, 30)),
    ]


def main():
    parts = build_parts()
    r3.draw(parts, os.path.join(EXPORTS, "render_v4_0_iso.png"),
            eye=(0.62, -0.50, 0.60), up_world=(0, 0, 1),
            title="car-edc V4.0 屏仓草案（FPC 裸屏）· 前壳移开示意 · NOT 1:1",
            xlim=(-40, 104), ylim=(-40, 46),
            labels=labels_iso(),
            max_pts=None, figsize=(10.4, 7.6), dpi=170)

    parts2 = build_parts(dz_panel=6.0, dz_frame=13.0, dz_fpc=2.0, explode=True)
    ex, ey = FPC_EXIT
    labels2 = [
        ((SCR_CX, SCR_CY, 22.0 + 13.0 + 0.6), "前壳窗框 0.6（开窗 35.6x18.6 R1）", (10, 24)),
        ((SCR_CX, SCR_CY, PAN_Z0 + 6.0 + PAN_T), "裸屏面板 1.4（面板前面贴窗框背）", (-14, 22)),
        ((ex, ey, 19.6 + 2.0), "FPC 20.09（8P 0.5）弯折 r0.8", (12, 10)),
        ((CONN[0], CONN[1], PCB_Z1 + 1.0), "FPC 座（板顶，候选 A (40,20)）", (-10, -22)),
        ((30.0, 4.0, PCB_Z1), "PCB 1.6  z16.4-18.0", (-12, -26)),
        ((28.0, 36.0, 11.0), "电池 903040  z6.6-16.1", (22, 10)),
        ((30.0, 20.0, 1.0), "后壳 z0-18（喇叭腔 6.6cm³ 不变）", (-6, -26)),
    ]
    r3.draw(parts2, os.path.join(EXPORTS, "render_v4_0_explode.png"),
            eye=(0.60, -0.55, 0.55), up_world=(0, 0, 1),
            title="car-edc V4.0 屏仓 z 层叠（爆炸示意，z 向放大）· NOT 1:1",
            xlim=(-40, 104), ylim=(-30, 70),
            labels=labels2, figsize=(10.4, 7.6), dpi=170)


if __name__ == "__main__":
    main()
