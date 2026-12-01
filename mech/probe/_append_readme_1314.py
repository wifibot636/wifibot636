# -*- coding: utf-8 -*-
"""_append_readme_1314.py - section 13.14: v3.3f J1 support pad."""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(HERE, "README-V3-结构说明.md")
s = io.open(p, encoding="utf-8").read()

block = u"""

## §13.14 v3.3f：J1 支撑垫台（USB-C 插拔翘曲风险缓解，2026-11-30）

Lead m02907 决定：在 v3.3e 基础上**只加缺口上沿一块支撑垫台**，其余几何一点不动。

### 13.14.1 改动（唯一）
- 后壳 `back_region` 在 **z15.50–16.40** 并入矩形 **x1.50–7.40 / y11.20–12.90**（高 0.9 mm，贴左壁内面，位于 J1 板缺口上沿之外）。
- 顶面与 PCB 底面 z16.40 **齐平**，为缺口边提供局部 z 向托持；不在缺口内（假设缺口 y1.9–11.1），不与连接器下沉体干涉。
- 前壳、板位、开口、滑块帽、模板均**未改动**（模板坐标零变化，故不重出）。

### 13.14.2 自检（v3.3f，全绿）
- 后壳：`tris=9054`，`60.000×40.000×18.000`，`11.58 cm³`，**watertight（open 0 / non-manifold 0）**（比 v3.3e +28 tris）。
- 前壳：`tris=2050`，`60.000×40.000×4.000`，`2.653 cm³`，watertight（与 v3.3e 相同）。
- 装配 **60.000×40.000×22.000**；点检查 **40 项 0 失败**（含 5 项垫台专项）；包络碰撞 **0 违规 / 0 低于 0.5**。
- 垫台实测：`pad_to_J1_envelope 0.55`、`pad_to_battery 0.60`、`pad_to_pwr_opening 1.40`、`pad_to_assumed_notch_y 0.10`。

### 13.14.3 风险表（新增行）
| 风险 | 触发条件 | 影响 | 缓解 | 状态 |
|---|---|---|---|---|
| **J1 沉板缺口导致 PCB 左下角悬臂，USB-C 插拔力（5–20 N）引起局部翘曲/焊盘受力** | hw 在左边缘开 9.2×4.9 缺口；PCB 仅上边 2×M2 固定 | 长期插拔后缺口边缘微裂/焊点疲劳 | ① **结构：缺口上沿 0.9 mm 支撑垫台（本版已加）** ② hw：缺口内角 R≥0.5、用带壳脚/机械焊盘的 16P 沉板座、缺口边到首排焊盘 ≥1.0 mm | v3.3f 已缓解；待实物/量产验证 |

### 13.14.4 对 hw 的两条硬约束（请同步到布线）
1. **PCB B 面禁布区**：`x1.50–7.40 / y11.20–12.90`（对应垫台正上方）不得放置背面元件/焊盘 —— 垫台顶面与板底齐平，B 面有件会直接干涉。
2. 缺口内角 ≥R0.5；缺口边缘到 J1 机械/壳脚焊盘 ≥1.0 mm（结构侧垫台已按 y11.2 起，离缺口上沿 0.1、离 J1 包络 0.55，不冲突）。

### 13.14.5 门控（待 hw 最终缺口坐标）
- 当前垫台 y11.20–12.90 基于**假设缺口 y1.9–11.1**；hw 最终缺口若 y 向变化 **>0.5 mm**，垫台 y 需跟着平移并重出后壳 STL（流程：改 `build_v3_3f.py` 的 `PAD_Y0/PAD_Y1` → 重跑 → 复核水密/点检查/碰撞）。
- 交付文件：`exports/case_v3_3f_back_shell.STL`（452,784B）、`exports/case_v3_3f_front_shell.STL`（102,584B）、`probe/build_v3_3f_report.json`；滑块帽沿用 `case_v3_3e_slider_cap.STL`。
- 版本链：v3.3e（开口已切）→ **v3.3f（+J1 垫台）**；仍只评审，不打印不下单。
"""
if "## §13.14" in s:
    print("already present")
else:
    s = s + block
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended chars", len(s))
