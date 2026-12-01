"""render_v4_1.py - v4.1 screen-bay review renders (draft only).

Reuses the box/ribbon helpers from render_v4_0 and the painter's-algorithm
renderer in render_v3.  Outputs go to exports/_draft_v4_1/.
"""
import os

import numpy as np

import render_v3 as r3
import meshutil as mu
import render_v4_0 as r40

HERE = os.path.dirname(os.path.abspath(__file__))
EXPORTS = os.path.join(HERE, "exports")
OUT = os.path.join(EXPORTS, "_draft_v4_1")
os.makedirs(OUT, exist_ok=True)

W, H = 60.0, 40.0
SCR_CX, SCR_CY = 30.0, 27.25
PAN_W, PAN_H, PAN_T = 36.86, 19.75, 1.56
PAN_Z0, PAN_Z1 = 18.84, 20.40
AA_W, AA_H = 32.83, 17.65
WIN_W, WIN_H = 34.6, 18.6
PCB_Z0, PCB_Z1 = 16.4, 18.0
FPC_EXIT = (48.43, 27.25)
CONN_X0, CONN_X1 = 50.0, 56.0
CONN_Y0, CONN_Y1 = 24.0, 32.0
RELIEF = (49.6, 23.4, 56.2, 32.6)

r3.C.setdefault("screen_panel", "#12354f")
r3.C.setdefault("screen_frame", "#d7e0ea")
r3.C.setdefault("fpc", "#ff8f00")
r3.C.setdefault("conn", "#37474f")


def build_parts(dz_panel=0.0, dz_fpc=0.0, explode=False):
    parts = {"back": mu.read_stl(os.path.join(EXPORTS, "case_v3_3e_back_shell.STL"))}
    parts["pcb"] = r40.box_tris(2.5, 2.5, PCB_Z0, 57.5, 37.5, PCB_Z1)
    parts["battery"] = r40.box_tris(8.0, 5.0, 6.6, 48.0, 35.0, 16.1)
    parts["conn"] = r40.box_tris(CONN_X0, 24.0, PCB_Z1, CONN_X1, 32.0, PCB_Z1 + 1.4)
    parts["screen_panel"] = r40.box_tris(SCR_CX - PAN_W / 2, SCR_CY - PAN_H / 2,
                                         PAN_Z0 + dz_panel,
                                         SCR_CX + PAN_W / 2, SCR_CY + PAN_H / 2,
                                         PAN_Z1 + dz_panel)
    ex, ey = FPC_EXIT
    zc = PCB_Z1 + 0.7
    path = [(ex, ey, PAN_Z0 + dz_panel + 0.2),
            (ex + 0.6, ey, zc + 0.7 + dz_fpc),
            (CONN_X0 + 0.4, ey, zc + dz_fpc)]
    parts["fpc"] = r40.ribbon(path, 0.4, 6.0)
    if explode:
        f0 = 22.0 + 8.0
        parts["screen_frame"] = np.concatenate([
            r40.box_tris(SCR_CX - WIN_W / 2 - 1.2, SCR_CY - WIN_H / 2 - 1.2, f0,
                         SCR_CX + WIN_W / 2 + 1.2, SCR_CY - WIN_H / 2, f0 + 1.6),
            r40.box_tris(SCR_CX - WIN_W / 2 - 1.2, SCR_CY + WIN_H / 2, f0,
                         SCR_CX + WIN_W / 2 + 1.2, SCR_CY + WIN_H / 2 + 1.2, f0 + 1.6),
            r40.box_tris(SCR_CX - WIN_W / 2 - 1.2, SCR_CY - WIN_H / 2, f0,
                         SCR_CX - WIN_W / 2, SCR_CY + WIN_H / 2, f0 + 1.6),
            r40.box_tris(SCR_CX + WIN_W / 2, SCR_CY - WIN_H / 2, f0,
                         SCR_CX + WIN_W / 2 + 1.2, SCR_CY + WIN_H / 2, f0 + 1.6)])
    return parts


def main():
    parts = build_parts()
    labels = [
        ((SCR_CX, SCR_CY, PAN_Z1), "裸屏面板 36.86x19.75x1.56（z18.84-20.40）", (-14, 26)),
        ((SCR_CX, SCR_CY + WIN_H / 2, 21.2), "窗口 34.6x18.6 R1（遮光边 0.89/0.48）", (14, 20)),
        ((FPC_EXIT[0] + 0.6, FPC_EXIT[1], 19.6), "FPC 21.0 出右短边 → 座", (10, 12)),
        ((CONN_X0 + 3.0, CONN_Y0 + 4.0, PCB_Z1 + 1.4), "FPC 座 case x50-56 / y24-32（口朝 -x）", (-4, -22)),
        ((30.0, 6.0, PCB_Z1), "PCB 55x35 z16.4-18.0", (-6, -28)),
        ((28.0, 20.0, 11.0), "电池 903040 z6.6-16.1（不动）", (24, -12)),
        ((30.0, 37.0, 17.6), "后壳 1.5 / 喇叭腔 6.6cm³ / SWD 窗（不动）", (2, 28)),
        ((53.0, 28.0, 20.6), "前壳新增：连接器让位槽 x49.6-56.2 / y23.4-32.6 / z18-20.2", (-30, 30)),
    ]
    r3.draw(parts, os.path.join(OUT, "draft_render_v4_1_iso.png"),
            eye=(0.62, -0.50, 0.60), up_world=(0, 0, 1),
            title="car-edc V4.1 屏仓草案（裸 FPC 屏）· 前壳移开示意 · NOT 1:1",
            xlim=(-42, 106), ylim=(-42, 50), labels=labels,
            figsize=(10.6, 7.8), dpi=170)

    parts2 = build_parts(dz_panel=6.0, dz_fpc=2.0, explode=True)
    labels2 = [
        ((SCR_CX, SCR_CY, 22.0 + 8.0 + 1.6), "前壳窗框 1.6（开窗 34.6x18.6 R1）", (10, 26)),
        ((SCR_CX, SCR_CY, PAN_Z1 + 6.0), "裸屏面板 1.56（前面贴窗框背）", (-16, 24)),
        ((FPC_EXIT[0] + 0.6, FPC_EXIT[1], 19.6 + 2.0), "FPC 21.0（8P-0.5）弯折 r0.8", (10, 12)),
        ((CONN_X0 + 3.0, 28.0, PCB_Z1 + 1.4), "FPC 座（板顶，口朝 -x）", (-12, -24)),
        ((30.0, 4.0, PCB_Z1), "PCB 1.6 z16.4-18.0", (-14, -26)),
        ((28.0, 36.0, 11.0), "电池 903040 z6.6-16.1", (20, 12)),
        ((30.0, 20.0, 1.0), "后壳 z0-18（喇叭腔 6.6cm³ 不动）", (-8, -26)),
    ]
    r3.draw(parts2, os.path.join(OUT, "draft_render_v4_1_explode.png"),
            eye=(0.60, -0.55, 0.55), up_world=(0, 0, 1),
            title="car-edc V4.1 屏仓 z 层叠（爆炸示意，z 向放大）· NOT 1:1",
            xlim=(-42, 106), ylim=(-34, 74), labels=labels2,
            figsize=(10.6, 7.8), dpi=170)


if __name__ == "__main__":
    main()
