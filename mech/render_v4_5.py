# -*- coding: utf-8 -*-
"""render_v4_5.py - review renders for the v4.5 screen-bay draft (0.9 carrier + compressed foam)."""
import os

import numpy as np

import meshutil as mu
import render_v3 as r3
import render_v4_0 as r40

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "exports", "_draft_v4_5")
PROBE = os.path.join(HERE, "probe", "_draft")
os.makedirs(OUT, exist_ok=True)

CX, CY = 30.0, 27.25
WIN_W, WIN_H = 34.6, 18.6
PAN_W, PAN_H = 36.28, 19.36
PAN_Z0, PAN_Z1 = 19.40, 20.96
FRAME_Z0, FRAME_Z1 = 20.96, 22.0
PCB_Z1 = 18.0
CAR_Z0, CAR_Z1 = 18.20, 19.10
FOAM_Z0, FOAM_Z1 = 19.10, 19.40
CO_W, CO_H = 33.0, 16.0
CONN_X0, CONN_X1 = 49.9, 56.4
CONN_Y0, CONN_Y1 = 22.4, 31.9
CONN_H = 2.0
FPC_Y = 27.15


def frame_ring(z0, z1):
    bars = []
    bars.append(r40.box_tris(CX - WIN_W / 2, CY - WIN_H / 2, z0, CX + WIN_W / 2, CY - WIN_H / 2 + 1.2, z1))
    bars.append(r40.box_tris(CX - WIN_W / 2, CY + WIN_H / 2 - 1.2, z0, CX + WIN_W / 2, CY + WIN_H / 2, z1))
    bars.append(r40.box_tris(CX - WIN_W / 2, CY - WIN_H / 2, z0, CX - WIN_W / 2 + 1.2, CY + WIN_H / 2, z1))
    bars.append(r40.box_tris(CX + WIN_W / 2 - 1.2, CY - WIN_H / 2, z0, CX + WIN_W / 2, CY + WIN_H / 2, z1))
    return np.vstack(bars)


def fpc_strip(dz=0.0):
    t = 0.30
    top = r40.box_tris(45.4, FPC_Y - 4.0, PAN_Z0 - t + dz, 48.30, FPC_Y + 4.0, PAN_Z0 + dz)
    back = r40.box_tris(45.4, FPC_Y - 4.0, PAN_Z0 - 1.10 + dz, 48.60, FPC_Y + 4.0, PAN_Z0 - 0.80 + dz)
    entry = r40.box_tris(48.60, FPC_Y - 4.0, PCB_Z1 + 0.55 + dz, 54.30, FPC_Y + 4.0, PCB_Z1 + 0.85 + dz)
    return np.vstack([top, back, entry])


def build_parts(dz_panel=0.0, dz_carrier=0.0, with_front=False):
    parts = {"back": mu.read_stl(os.path.join(OUT, "draft_case_v4_5_A_back_shell.STL"))}
    if with_front:
        parts["front"] = mu.read_stl(os.path.join(OUT, "draft_case_v4_5_A_front_shell.STL"))
    parts["pcb"] = r40.box_tris(2.5, 2.5, 16.4, 57.5, 37.5, PCB_Z1)
    parts["panel"] = r40.box_tris(CX - PAN_W / 2, CY - PAN_H / 2, PAN_Z0 + dz_panel,
                                  CX + PAN_W / 2, CY + PAN_H / 2, PAN_Z1 + dz_panel)
    carrier = mu.read_stl(os.path.join(OUT, "draft_carrier_v4_5.STL"))
    parts["carrier"] = carrier + np.array([0.0, 0.0, dz_carrier])
    fw = 3.0
    fx0, fx1 = CX - 36.6 / 2, CX + 36.6 / 2
    fy0, fy1 = CY - 19.7 / 2, CY + 19.7 / 2
    foam = [
        r40.box_tris(fx0, fy1 - fw, FOAM_Z0 + dz_carrier, fx1, fy1, FOAM_Z1 + dz_carrier),
        r40.box_tris(fx0, fy0, FOAM_Z0 + dz_carrier, fx1, fy0 + fw, FOAM_Z1 + dz_carrier),
        r40.box_tris(fx0, fy0 + fw, FOAM_Z0 + dz_carrier, fx0 + fw, fy1 - fw, FOAM_Z1 + dz_carrier),
        r40.box_tris(fx1 - fw, fy0 + fw, FOAM_Z0 + dz_carrier, fx1, fy1 - fw, FOAM_Z1 + dz_carrier),
    ]
    parts["foam"] = np.concatenate(foam, axis=0)
    parts["conn"] = r40.box_tris(CONN_X0, CONN_Y0, PCB_Z1, CONN_X1, CONN_Y1, PCB_Z1 + CONN_H)
    parts["fpc"] = fpc_strip(dz_panel)
    return parts


def main():
    r3.C.setdefault("panel", "#152238")
    r3.C.setdefault("conn", "#cfd6e2")
    r3.C.setdefault("fpc", "#e69500")
    r3.C.setdefault("frame", "#d8dee8")
    r3.C.setdefault("carrier", "#b9d8b9")
    r3.C.setdefault("foam", "#f0a04b")

    iso = build_parts()
    labels = [
        ((CX, CY + 3.0, PAN_Z1 + 0.3), "裸屏面板 36.28x19.36x1.56（z19.40-20.96）", (-34, 30)),
        ((CX, CY - 6.0, CAR_Z1), "0.9 压框 36.6x19.7（z18.2-19.1）+ 0.3 压缩泡棉", (-30, -26)),
        ((CONN_X0 + 3.0, CONN_Y0 + 4.0, PCB_Z1 + CONN_H), "FH20 座 9.15x6.14 H2.0（口朝 -x，插入 4.5）", (12, -22)),
        ((49.2, FPC_Y, 18.8), "FPC 20.09：压框内 180° 回折 → 90° → 插入", (8, 26)),
        ((10.2, 35.5, 20.2), "M2x4 自攻拧入 Ø4.6 吊柱（前壳）", (-26, 22)),
    ]
    r3.draw(iso, os.path.join(OUT, "draft_render_v4_5_iso.png"),
            eye=(0.66, -0.52, 0.55), up_world=(0, 0, 1),
            title="car-edc V4.5 屏仓草案（0.9 压框 + 0.3 压缩泡棉）· 前壳移开 · NOT 1:1",
            xlim=(-40, 104), ylim=(-30, 54), labels=labels, figsize=(9.6, 7.2))

    expl = build_parts(dz_panel=6.0, dz_carrier=1.8)
    expl["frame"] = frame_ring(FRAME_Z0 + 11.0, FRAME_Z1 + 11.0)
    labels2 = [
        ((CX, CY, PAN_Z1 + 6.0), "裸屏面板 1.56（前表面贴窗框背 20.96）", (-30, 24)),
        ((CX, CY, FRAME_Z0 + 12.0), "前壳窗框 1.04（窗口 34.6x18.6 R1 + 0.2 遮光让位）", (-8, 34)),
        ((CX, CY, CAR_Z1 - 1.8), "0.9 压框 36.6x19.7（开口 33x16 / 0.3 泡棉槽 + 0.3 压缩泡棉）", (-30, -26)),
        ((CONN_X0 + 3.2, CONN_Y0 + 4.0, PCB_Z1 + CONN_H), "FH20 座（板顶 z18-20）", (16, -20)),
        ((CX, 12.0, PCB_Z1), "PCB 1.6 z16.4-18.0", (-12, -28)),
    ]
    r3.draw(expl, os.path.join(OUT, "draft_render_v4_5_explode.png"),
            eye=(0.66, -0.52, 0.55), up_world=(0, 0, 1),
            title="car-edc V4.5 屏仓 z 层叠（爆炸示意，z 放大）· NOT 1:1",
            xlim=(-40, 104), ylim=(-30, 66), labels=labels2, figsize=(9.6, 7.2))

    print("saved", OUT)


if __name__ == "__main__":
    main()
