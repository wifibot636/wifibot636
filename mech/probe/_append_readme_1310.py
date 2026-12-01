# -*- coding: utf-8 -*-
"""_append_readme_1310.py - append the two opening variants (A/B) to README."""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(HERE, "README-V3-结构说明.md")

for enc in ("utf-8", "utf-8-sig", "gbk"):
    try:
        s = io.open(p, encoding=enc).read()
        break
    except UnicodeDecodeError:
        continue
else:
    raise SystemExit("cannot decode README")

sec = u"""

## 13.10 左壁开关开口：A / B 两个预备变体（2026-11-30，Lead m02604）

只准备、不切；等 hw 定 SW1 安装 z 后 **只切一个**。两个变体的完整数据与检查都在
`mech\\probe\\build_v3_3d_report.json` 的 `power_switch_opening_variants` 里。

| 变体 | 前提 | 开口（y × z，mm） | 状态 |
|---|---|---|---|
| **A 正装矮型** | hw 选 1A、本体高 ≤4.0mm 的替代开关 | **13.0 × 6.5 @ y11.0–24.0 / z15.0–21.5** | 仅记录，未切 |
| **B 背装 SS-12D10L3** | 本体 z10.0–16.4、拨柄中心 z13.2（数值待 hw） | **13.0 × 3.0 @ y11.0–24.0 / z10.5–13.5** | 仅记录，未切 |

### 13.10.1 检查结果
- **USB-C 开口（J1）**：位于 y4.75–8.25 / z16.0–19.5。A 变体与 J1 的 y 向净距 **2.75**、z 向 5.5；B 变体 y 向净距 **2.75**、z 向 **2.5** —— 都不重叠，安全。
- **手指握持区**：按 y0–10（下边缘握持带）计，A、B 的开口都从 y11.0 起，**不在握持区**（净距 1.0）。
- **B 变体的硬冲突（需 hw 处理）**：背装后本体占 x2.5–9.2，而电池 903040 占 x8.0–48.0、z6.6–16.1 —— 在 **x8.0–9.2（1.2mm 宽）× z10.0–16.1** 与电池**干涉**；本体压在内壁上时内伸最少 8.2，仍与电池 x8.0 重叠 0.2。可选解法：电池右移 ≥1.4mm（x_min→9.4）、或换薄型开关、或 hw 另定安装方式。
- SW1 包络 z 仍标 `sw1_z_pending: true`，**不是定稿**。

### 13.10.2 模板
`mech\\exports\\top_template_1to1_v3_3d.pdf` 的「注意」第 7/8 条已写入 A/B 开口规格与 B 的电池干涉提示；顶视左壁的开口范围虚线按 y11–24 画（z 向差异不在顶视图表达）。

### 13.10.3 下一步
1. hw 回 SW1 安装 z（并在 B 变体时确认电池移动量）→ 选 A 或 B；
2. mech 按选定变体切左壁开口（需在 `build_v3_2/3_3c` 的 `BACK_BANDS` 增加 z 分带、并改 `back_region` 的 pwr 门限），重出 `case_v3_3d_*.STL`；
3. 复核 watertight / 装配 60×40×22 / 碰撞，发 Lead，确认后才 present 用户。
"""

if "## 13.10 左壁开关开口" in s:
    print("already appended")
else:
    s = s.rstrip() + "\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended, total bytes", len(s.encode("utf-8")))
