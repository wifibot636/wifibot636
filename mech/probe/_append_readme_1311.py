# -*- coding: utf-8 -*-
"""_append_readme_1311.py - append the 2a switch decision to README."""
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

## 13.11 SW1 定 2a：K3-1203S-E1 + P-MOS AO3401A（2026-11-30，Lead m02663）

**§13.10 的 A/B 开口变体作废**（B 背装不可操作；A 需要的「1A 且 ≤4mm」滑动开关在市场不存在）。
最终方案 2a：低矮贴片开关 K3-1203S-E1（H0.7）+ P-MOS AO3401A 承担 1A，开关只走栅极电流。

### 13.11.1 结构口径（待 hw 给柄细节后定稿）
| 项 | 值 | 状态 |
|---|---|---|
| 开关件 | K3-1203S-E1（C92661，卧贴，H0.7，本体 7.89×5.04） | 已定 |
| 1A 承担 | AO3401A（C15127，SOT-23）+ 100k | 已定 |
| 本体位置 | 贴 PCB 正面 **z18.0–18.7**；x 内伸待 hw 置位 | 待 hw |
| 拨柄中心 z | **≈18.35 暂定** | 待 hw |
| 左壁开口 | **待定 6.0（y）×3.5（z）** @ 中心 y≈14.0；z 中心 ≈18.35 | 待 hw 柄 z/方向/行程 |
| 盘缘 ↔ SW1 包络 | **1.8**（≥1.8 ✓，与旧包络口径相同） | 复核 |

### 13.11.2 新增打印件：滑块帽（单出 STL）
- 尺寸 **4.0 × 3.0 × 2.5**，四角圆角；**扣在 2.5×1.0 拨柄**上，穿出壁面约 **1.0mm**，靠指甲推动；行程 **~2mm 沿 y**。
- 等 hw 给柄的最终 z/方向/行程后建模，作为独立 STL 交付（不并入前/后壳）。

### 13.11.3 待确认（Q2/R20）
- Q2、R20 拟放板正面 SYS/VSYS 附近；结构判据：正面元件必须落在**开放甲板**（case y2.5–16.5）内，或**避开屏模块投影**（case x10–50 / y16.25–38.25），否则会顶屏模块/前壳。**等 hw 给坐标后复核**（report 里已留 `deck_front_check`）。

### 13.11.4 当前文件状态
- `probe\\build_v3_3d_report.json`：新增 `power_switch_2a`、`slider_cap`、`deck_front_check`；`power_switch_opening_variants` 标注 SUPERSEDED；开口仍为记录态（未切）。
- `exports\\top_template_1to1_v3_3d.pdf`（1:1 A4）：头部/图例/关键尺寸/注意已改为 2a 口径（开口待定 6×3.5、滑块帽、Q2/R20 待坐标）。
- 壳体 STL 未重切；碰撞 62 对 0 违规、33 检 0 失败、watertight、装配 60×40×22 不变。

### 13.11.5 下一步
1. hw 给 SW1' 柄 z/方向/行程 + Q2/R20 坐标 → mech 定开口（含 z 分带/门限）并检查 Q2/R20；
2. 出滑块帽 STL；
3. 切开口后重出 `case_v3_3d_*.STL`，复核水密/碰撞，发 Lead；确认后才 present 用户。
"""

if "## 13.11 SW1 定 2a" in s:
    print("already appended")
else:
    s = s.rstrip() + "\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended, total bytes", len(s.encode("utf-8")))
