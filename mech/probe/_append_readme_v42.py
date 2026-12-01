# -*- coding: utf-8 -*-
"""_append_readme_v42.py - append the v4.2 section to the V4 screen-bay README."""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(HERE, "README-V4-屏仓-v4.1草案.md")
old = io.open(p, encoding="utf-8").read()

SEC = """

---

# 附：v4.2 屏仓草案（FPC 裸屏 · FH20 深槽 A · 仅评审）

版本标识：`v4.2-fpc-screen-bay-draft`（脚本 `build_v4_2.py`，报告
`probe/_draft/draft_build_v4_2_report.json`）。v3.3e 仍是**唯一冻结的正式交付**，
本目录 `_draft_v4_2` 全部为评审草案，不打印、不下单。

## 1. 相对 v4.1 的改动（前壳，其余不动）
| 项 | 值 |
|---|---|
| 窗口 | 34.6 × 18.6 R1，中心 (30, 27.25)（不变）；面板 y16.25 与按键不冲突 |
| 面板 | 36.86 × 19.75，**按 max 1.60 预留**；面板 z18.84–20.44 |
| 窗框 | 背面 20.44、前面 22.0 → **1.56 厚**；背面加 **0.5 深泡棉槽**（窗 +0.2…+3.0 环，R+1.5） |
| 连接器 | FH20（C19273926，H2.0）× 本体 **9.15 × 6.14**，case x49.9–56.4 / y22.4–31.9，口朝 −x，插入深度 4.5 |
| 让位槽 A | **z18.0–21.0**（翻盖上方 +1.0 → 净空 3.0）；槽顶只剩 1.0 皮 |
| 加强带 | 槽 −x/−y/+y 三条边各 **0.8 宽加强带**（z≥20.5 局部皮厚 1.5），中间翻盖开启区仍 z18–21 |
| FPC 竖槽 | 48.4–49.9，净通道 48.4–50.4 = **2.0**（与旧 40×22 模块避让腔 + 让位槽连通） |
| B 变体（备用参数） | 浅槽 z18.0–19.4（将来 H≤1.3 低矮座用），已参数化，未选 |

## 2. 构建自检（`draft_build_v4_2_report.json`）
- 后壳：9026 tris，60×40×18，11.571 cm³，watertight（open 0 / nonman 0），与 v3.3e 相同。
- 前壳 A（深槽+加强带）：**3124 tris**，60×40×4，2.442 cm³，watertight。
- 前壳 B（浅槽）：2716 tris，60×40×4，2.527 cm³，watertight。
- 装配 60×40×22；点检查 **34 项 0 失败**（含窗口、泡棉槽、让位槽 A/B、加强带、竖槽、旧开口回填）。

## 3. FPC 21mm 走线与 S 折结论（放大剖面 `draft_v4_2_fpc_s_fold_zoom.png`）
- 面板右短边 x48.43 出线 → 竖槽（净通道 2.0）→ 水平插入 FH20（插入 4.5）。
- 剖面校核：FPC 贴面板背 18.54–18.84；槽内净空上方 **1.74**、下方距 PCB **0.44**；弯折 **r≥0.8** 在槽内完成 → **槽高 2.44 足够，不需要再加深**；槽宽 2.0 足够，不需要再放宽。
- **21mm 余量必须在面板背面的 x-y 平面内做蛇形/回折**（该 0.84 缝内单层走线），因此要求 hw/装配保证：面板背面投影区（case x10–48.4 / y18–36.5）PCB 顶面不放高件（≤0.5），FPC 用 0.3 厚（含补强）规格。

## 4. 交付（`exports/_draft_v4_2/`，全部 draft 前缀）
| 文件 | 说明 |
|---|---|
| `draft_case_v4_2_A_back_shell.STL`（451,384B） | 后壳，同 v3.3e |
| `draft_case_v4_2_A_front_shell.STL`（156,284B） | 前壳 A（FH20 深槽 z18–21 + 0.8 加强带 + 泡棉槽） |
| `draft_case_v4_2_B_front_shell.STL`（135,884B） | 前壳 B（浅槽 z18–19.4，备用参数） |
| `draft_v4_2_screen_bay_1to1.pdf`（45,462B）/ `.dxf`（3,108B） | 1:1 A4 顶视模板（窗口/面板/FPC/座/让位槽 A/泡棉槽/60mm 校核尺） |
| `draft_render_v4_2_iso.png`（92,702B） | 前壳移开等轴测（面板+FPC+FH20+PCB） |
| `draft_render_v4_2_explode.png`（86,800B） | 屏仓 z 层叠爆炸 |
| `draft_v4_2_fpc_s_fold_zoom.png`（133,682B） | FPC S 折放大剖面（4:1 示意，非 1:1） |
| `probe/_draft/draft_build_v4_2_report.json`（9,582B） | 自检报告 |

## 5. 风险 / 待确认
1. 槽顶 1.0 mm 皮 → 已加 0.8 宽加强带（局部 1.5）；若实际打印 PETG 0.2 层高仍偏软，可把加强带加宽到 1.2 或局部再加一条横向筋（待评审）。
2. FH20 最终包络 ±0.2 待 hw 复核；本体/焊盘若变大，让位槽 x/y 同步外扩。
3. 翻盖开启净空按 3.0（z18–21）预留；若 hw 实测开启高度更小，可把 A 槽顶降回 20.6（皮 1.4）。
4. FPC 21mm 余量需在面板背面蛇形，属装配工艺要求（见 §3），需 hw/装配确认 PCB 顶面净空。
5. 窗口遮光边：34.6−32.83=1.77 → 左右各 0.885；18.6−17.65=0.95 → 上下各 0.475（>0.3 可接受）。
"""

if "v4.2 屏仓草案" not in old:
    io.open(p, "w", encoding="utf-8").write(old + SEC)
    print("appended v4.2 section, new size:", len(old + SEC))
else:
    print("already present, size:", len(old))
