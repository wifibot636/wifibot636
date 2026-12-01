# -*- coding: utf-8 -*-
"""_append_readme_1312.py - append section 13.12 (v3.3e) to the structure README."""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(HERE, "README-V3-结构说明.md")
s = io.open(p, encoding="utf-8").read()

block = u"""

## §13.12 v3.3e（SW1 = MSK12C02 开口已切 + 滑块帽，2026-11-30）

### 13.12.1 本版改动（相对 v3.3d）
| 项 | v3.3d | v3.3e |
|---|---|---|
| SW1 型号 | K3-1203S-E1（停产） | **MSK12C02 / C431540**（卧贴 SPDT H1.4，本体 8.07×5.58）+ Q2 AO3401A 走 1A |
| SW1 包络 | 12.7(y)×6.7(x)，z18–22 暂定 | **x2.50–8.08 / y11.14–19.20，z18.0–19.4** |
| 左壁开关开口 | 只记录 13.0×6.5，未切 | **6.0(y)×3.5(z) @ y12.2–18.2 / z17.8–21.3，已切进前/后壳** |
| 滑块帽 | 4×3×2.5 概念 | **5×3×2.5 已出独立 STL**（扣柄、出壁 1.0、帽顶 z21.9） |
| Q2 / R20 | 待坐标 | Q2 SOT-23 case(6,28) / R20 0402 case(8.5,30)，正面 z18–19.1，**不顶壳/屏模块** |

### 13.12.2 开口与净距（实测）
- 开口：`y12.2–18.2`（沿 y 6.0）× `z17.8–21.3`（沿 z 3.5），z 18 处过渡（后壳 0.2 + 前壳 3.3）。
- 距 **J1 USB-C 开口**（y ≤ 11）：**1.2 mm**；距**盘缘**（x11.0）：**7.5 mm**；开口上方残壁 **0.7 mm**（至前板上表面 z22）。
- SW1 本体距盘缘 **2.92 mm**；编码器本体距 SW1 本体 **5.17 mm**。

### 13.12.3 自检结果
- 前壳 STL：`tris=2050`，`60.000×40.000×4.000`，`2.65 cm³`，watertight（open 0 / non-manifold 0）。
- 后壳 STL：`tris=9026`，`60.000×40.000×18.000`，`11.57 cm³`，watertight。
- 装配 **60.000×40.000×22.000**；功能点检查 **33 项 0 失败**；包络碰撞 **99 对，0 违规，0 低于 0.5 mm**。
- 滑块帽 STL：`tris=284`，`3.000×5.000×2.500`，`0.031 cm³`，watertight；外形 x−1..2 / y12.7..17.7 / z19.4..21.9，底部口袋 1.4×2.7×1.5（开向 −z）。

### 13.12.4 交付文件
| 文件 | 说明 |
|---|---|
| `exports/case_v3_3e_back_shell.STL` | 后壳（含 6×3.5 开口后段）|
| `exports/case_v3_3e_front_shell.STL` | 前壳（含 6×3.5 开口前段）|
| `exports/case_v3_3e_slider_cap.STL` | 打印滑块帽 5×3×2.5 |
| `exports/top_template_1to1_v3_3e.pdf` / `.dxf` | 1:1 A4 顶视模板（标题 v3.3e 最终评审）|
| `probe/build_v3_3e_report.json` | 点检查/碰撞/间隙/开口/Q2R20 |
| `probe/build_v3_3e_cap_report.json` | 滑块帽水密与尺寸 |

### 13.12.5 待实测 / 风险
1. **MSK12C02 拨柄实际高度与行程**未实测：开口 z 与滑块帽口袋深（1.5）可能微调；帽顶 z21.9 与盘顶 z22 基本齐平。
2. **Q2 AO3401A 承担 1A**：开关只走栅极，需 hw 确认 P-MOS 发热与压降；结构上已不顶壳。
3. 长柄实测行程 2–3 mm 前，踏板本体 y=9.0 与柄长 5.9 仅为设计值。
4. 滑块帽为打印件，扣合松紧需按实物拨柄修（口袋可按 ±0.1 缩放）。
5. 本版仅评审：不打印、不下单；等 Lead 确认后与原理图/板框一起交用户。
"""
if "## §13.12" in s:
    print("already present")
else:
    s = s + block
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended ->", p, len(s))
