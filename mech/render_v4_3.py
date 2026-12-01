# -*- coding: utf-8 -*-
"""render_v4_3.py - review renders for the v4.3 screen-bay draft (raised panel).

Two PNGs (draft folder):
  draft_render_v4_3_iso.png     - front shell removed, panel + FPC + FH20 + PCB
  draft_render_v4_3_explode.png - z-stack explosion (frame / panel / FPC / PCB)
"""
import os
import numpy as np

import meshutil as mu
import render_v3 as r3
import render_v4_0 as r40

HERE = os.path.dirname(os.path.abspath(__file__))
EXPORTS = os.path.join(HERE, "exports")
OUT = os.path.join(EXPORTS, "_draft_v4_3")
PROBE = os.path.join(HERE, "probe", "_draft")
os.makedirs(OUT, exist_ok=True)
os.makedirs(PROBE, exist_ok=True)

SCR_CX, SCR_CY = 30.0, 27.25
WIN_W, WIN_H = 34.6, 18.6
PAN_W, PAN_H, PAN_T = 36.86, 19.75, 1.60
PAN_Z0, PAN_Z1 = 19.40, 20.96
FRAME_Z0, FRAME_Z1 = 20.96, 22.0
PCB_Z1 = 18.0
CONN_X0, CONN_X1 = 49.9, 56.4
CONN_Y0, CONN_Y1 = 22.4, 31.9
CONN_H = 2.0
RELIEF_Z1 = 21.0
FPC_EXIT_Y = 27.15


def ribbon(points, width, thick):
    out = []
    p = np.asarray(points, dtype=np.float64)
    for i in range(len(p) - 1):
        a, b = p[i], p[i + 1]
        if abs(b[2] - a[2]) > max(abs(b[0] - a[0]), abs(b[1] - a[1])):
            m = (a + b) / 2.0
            out.append(r40.box_tris(m[0] - width / 2, m[1] - thick / 2, min(a[2], b[2]),
                                    m[0] + width / 2, m[1] + thick / 2, max(a[2], b[2])))
        elif abs(b[0] - a[0]) > abs(b[1] - a[1]):
            m = (a + b) / 2.0
            out.append(r40.box_tris(min(a[0], b[0]), m[1] - width / 2, m[2] - thick / 2,
                                    max(a[0], b[0]), m[1] + width / 2, m[2] + thick / 2))
        else:
            m = (a + b) / 2.0
            out.append(r40.box_tris(m[0] - width / 2, min(a[1], b[1]), m[2] - thick / 2,
                                    m[0] + width / 2, max(a[1], b[1]), m[2] + thick / 2))
    return np.vstack(out)


def frame_ring(z0, z1):
    hw, hh = WIN_W / 2, WIN_H / 2
    parts = []
    parts.append(r40.box_tris(SCR_CX - hw, SCR_CY - hh, z0, SCR_CX + hw, SCR_CY - hh + 1.2, z1))
    parts.append(r40.box_tris(SCR_CX - hw, SCR_CY + hh - 1.2, z0, SCR_CX + hw, SCR_CY + hh, z1))
    parts.append(r40.box_tris(SCR_CX - hw, SCR_CY - hh, z0, SCR_CX - hw + 1.2, SCR_CY + hh, z1))
    parts.append(r40.box_tris(SCR_CX + hw - 1.2, SCR_CY - hh, z0, SCR_CX + hw, SCR_CY + hh, z1))
    return np.vstack(parts)


def build_parts(dz_panel=0.0, dz_fpc=0.0, fronts=False):
    parts = {}
    back = mu.read_stl(os.path.join(OUT, "draft_case_v4_3_A_back_shell.STL"))
    parts["back"] = back
    if fronts:
        parts["front"] = mu.read_stl(os.path.join(OUT, "draft_case_v4_3_A_front_shell.STL"))
    parts["pcb"] = r40.box_tris(2.5, 2.5, 16.4, 57.5, 37.5, PCB_Z1)
    parts["panel"] = r40.box_tris(SCR_CX - PAN_W / 2, SCR_CY - PAN_H / 2,
                                  PAN_Z0 + dz_panel, SCR_CX + PAN_W / 2,
                                  SCR_CY + PAN_H / 2, PAN_Z1 + dz_panel)
    parts["conn"] = r40.box_tris(CONN_X0, CONN_Y0, PCB_Z1,
                                 CONN_X1, CONN_Y1, PCB_Z1 + CONN_H)
    ez = PAN_Z0 + dz_panel + 0.15
    parts["fpc"] = ribbon([(48.43, FPC_EXIT_Y, ez),
                           (49.2, FPC_EXIT_Y, ez),
                           (49.9, FPC_EXIT_Y, PCB_Z1 + 0.55 + dz_fpc),
                           (54.3, FPC_EXIT_Y, PCB_Z1 + 0.55 + dz_fpc)],
                          8.0, 0.30)
    return parts


def main():
    r3.C.setdefault("panel", "#152238")
    r3.C.setdefault("conn", "#cfd6e2")
    r3.C.setdefault("fpc", "#e69500")
    r3.C.setdefault("frame", "#d8dee8")

    parts = build_parts()
    labels = [
        ((SCR_CX, SCR_CY + 3.0, PAN_Z1 + 0.3), "裸屏面板 36.86x19.75x1.56（z19.40-20.96）", (-34, 30)),
        ((SCR_CX, SCR_CY, PAN_Z0), "面板背面贴前壳窗框 20.96（0.5 泡棉槽）", (-8, -26)),
        ((CONN_X0 + 3.0, CONN_Y0 + 4.0, PCB_Z1 + CONN_H),
         "FH20 座 9.15x6.14 H2.0（口朝 -x，插入深度 4.5）", (14, -18)),
        ((48.6, CONN_Y0 + 4.0, 18.6), "FPC 21mm：面板右短边出 → 净通道 2.0 → 座", (10, 26)),
        ((52.0, 20.0, PCB_Z1 + 0.1), "连接器让位槽 z18-21（槽顶皮 1.0 / 加强带 1.5）", (-10, -30)),
    ]
    r3.draw(parts, os.path.join(OUT, "draft_render_v4_3_iso.png"),
            eye=(0.66, -0.52, 0.55), up_world=(0, 0, 1),
            title="car-edc V4.3 屏仓草案（裸 FPC 屏 / 面板抬高 19.40-20.96）· 前壳移开 · NOT 1:1",
            xlim=(-40, 104), ylim=(-30, 52), labels=labels, figsize=(9.6, 7.2))

    parts2 = build_parts(dz_panel=6.0, dz_fpc=2.2)
    parts2["frame"] = frame_ring(FRAME_Z0 + 8.0, FRAME_Z1 + 8.0)
    labels2 = [
        ((SCR_CX, SCR_CY, PAN_Z1 + 6.0), "裸屏面板 1.56（前面贴窗框背 20.96）", (-30, 22)),
        ((SCR_CX, SCR_CY, FRAME_Z0 + 9.0), "前壳窗框 1.04（窗口 34.6x18.6 R1 + 泡棉槽 0.5）", (-10, 34)),
        ((CONN_X0 + 3.2, CONN_Y0 + 4.0, PCB_Z1 + CONN_H),
         "FH20 座（板顶 z18-20，口朝 -x）", (16, -20)),
        ((50.5, CONN_Y0 + 5.0, 20.0), "FPC 21mm / 8P-0.5，弯折 r>=0.8", (12, 30)),
        ((SCR_CX, 12.0, PCB_Z1), "PCB 1.6 z16.4-18.0", (-12, -26)),
    ]
    r3.draw(parts2, os.path.join(OUT, "draft_render_v4_3_explode.png"),
            eye=(0.66, -0.52, 0.55), up_world=(0, 0, 1),
            title="car-edc V4.3 屏仓 z 层叠（爆炸示意，z 放大）· NOT 1:1",
            xlim=(-40, 104), ylim=(-26, 62), labels=labels2, figsize=(9.6, 7.2))
    print("renders ->", OUT)


if __name__ == "__main__":
    main()
