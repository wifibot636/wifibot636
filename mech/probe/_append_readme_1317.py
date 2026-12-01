# -*- coding: utf-8 -*-
"""_append_readme_1317.py - append README section 13.17 (v3.3g)."""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(HERE, "README-V3-结构说明.md")
s = io.open(p, encoding="utf-8").read()

sec = """

## 13.17 v3.3g：J1 换非沉板 USB-C（C9900000202）+ 左壁 USB-C 开口重切（2026-11-30）

### 13.17.1 改动（仅左壁，其余几何同 v3.3f）
| 项 | v3.3f | v3.3g |
|---|---|---|
| J1 | 沉板 USB-C（旧包络 x≤8.5 / y≤10.65，z18–21.5）| **非沉板 C9900000202**：本体 case **x0.98–9.42 / y3.17–12.43**，前脸 **x≈0.93**，z18.0–21.5（最坏 3.5）|
| 左壁 USB-C 开口 | 9.0(y)×3.5(z) @ y2.0–11.0 / z16.0–19.5（旧）| **9.8(y)×3.8(z) @ y2.9–12.7 / z17.7–21.5**（旧开口先回填再切新口）|
| 左壁开关开口 | 6.0×3.5 @ y12.2–18.2 / z17.8–21.3 | 6.0×3.5 @ **y11.6–17.6** / z17.8–21.3（按已批准值，帽仍待实测）|
| 滑块帽 | 5×3×2.5 草案 | **不在本版**（v3.3h：等 MSK12C02 拨柄实测）|
| 其余（盘/踏板/轻触/屏/电池/喇叭/螺丝/垫台）| — | 不变 |

### 13.17.2 自检（build_v3_3g.py → probe\\build_v3_3g_report.json）
- back_shell：**9176 tris，60.000×40.000×18.000，11.601 cm³，watertight（open 0 / nonman 0）**
- front_shell：**2386 tris，60.000×40.000×4.000，2.647 cm³，watertight**
- 装配 **60.000×40.000×22.000**；点检查 **全部通过**（含 6 项 v3.3g 开口专项）
- 碰撞：**0 违规 / 0 低于 0.5**（mech 对）；`hw_internal` 里 J1↔SW1 本体 gap **0.00**（见 13.17.4）

### 13.17.3 两个几何事实（与 Lead 假设不同，已实测 STL）
1. **开口"上方 0.5 残壁"不存在**：甲板区立面只到 **z19.5**（后壳壁 z0–18 + 前壳裙边 z18–19.5），其上为开敞甲板。切到 21.5 不增加材料去除；实际开口 **z17.7–19.5（高 1.8）**。
2. **两个开口合并**：USB-C 开口 y≤12.7 与开关开口 y≥11.6 在 **y11.6–12.7 重叠 1.1**，左壁在 **y2.9–17.6** 成为一处连续开口（立面 z>17.7 无壁）；底边 y0–2.9、顶边 y17.6–40 仍有壁。

### 13.17.4 风险 / 待 hw 确认
| # | 项 | 数值 | 结论 |
|---|---|---|---|
| R1 | J1 本体↔SW1 本体（hw 自身布局）| y 向重叠（J1 y≤12.43 vs SW1 y11.14–19.20），z 重叠 1.4 | **hw_internal 冲突，需 hw 调 SW1 位置或 J1 型号** |
| R2 | J1 本体↔滑块帽扫掠（v3.3h）| xy gap **0.27**（<0.5）| 帽需上移/缩窄，或 SW1 上移 |
| R3 | J1 安装面 / z | CSV 标 `Side=B`（底面）但 z 给 18–21.5（板上面）| **待 hw 确认**；若底面安装本体 z≈12.9–16.4，则与电池 x8–9.42 冲突、且开口 z 需改 |
| R4 | 开口余量 vs 本体 | y 各 0.27（≥0.3 略差）、z 下 0.30 / 上 0.00 | 建议开口 y 加到 **2.85–12.75**（各 0.32）或确认本体 y≤12.43 |
| R5 | 合并开口后左壁刚度 | y2.9–17.6 立面基本无壁 | PETG 1.5 壁可打印；建议贴泡棉/网片防尘（可选）|

### 13.17.5 交付文件
- `exports\\case_v3_3g_back_shell.STL` / `case_v3_3f_front_shell.STL`（注意：front 文件名见实际、均 60×40）
- `exports\\top_template_1to1_v3_3g.pdf` / `.dxf`（1:1 A4，页面 297.00×210.00mm）
- `probe\\build_v3_3g_report.json`、`probe\\top_template_1to1_v3_3g.png`
- 脚本：`build_v3_3g.py`（由 `probe\\derive_v33g.py` 自 v3.3f 派生）、`make_template_v3_3g.py`

### 13.17.6 门控
- J1 若再改包络/安装面/z，或 SW1 位置调整 → 重跑 `build_v3_3g.py` 并重出模板；
- 本版**只评审**，不打印、不下单。
"""

assert "## 13.17 v3.3g" not in s
s = s.rstrip("\n") + sec
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("README appended, size", len(s.encode("utf-8")))
