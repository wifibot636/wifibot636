# -*- coding: utf-8 -*-
"""_append_readme_139.py - append the v3.3d switch-envelope section to README."""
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

## 13.9 v3.3d：SW1 换 C319013 SS-12D10L3（2026-11-30，Lead m02479 / m02511）

**壳体 STL 未重切**（等 hw 确认 SW1 安装 z 后再出）；本版只更新包络、碰撞自检、开口规格与模板。

### 13.9.1 SW1 包络（替换旧 8.8×3.8）
| 项 | 值 | 来源 |
|---|---|---|
| 型号 | **C319013 SS-12D10L3**（SPDT 3A，拨柄 3mm，直插 3 脚） | Lead m02468/m02479 |
| 本体 | **12.7(y) × 6.7(x) × 6.4(z)** | Lead m02479 |
| 内伸 | **x ≤ 9.2**（本体 x2.5–9.2） | Lead m02479 |
| 本体 y | **11.15–23.85**（沿 y 12.7，行程沿 y ≈2mm） | Lead m02479 |
| 本体 z | **18–22 暂定**（风险：6.4 高本体正装 z18→z24.4 超总厚 22，hw 在确认背装/换矮型） | 待 hw |

### 13.9.2 左壁开关开口（只记录，STL 未切）
- 新规格：**13.0（沿 y）× 6.5（沿 z）@ case y11.0–24.0，z15.0–21.5**（Lead m02511）。
- 旧规格：13×6 @ y11–17；模型里实际是 4×4 的切槽（y12–16 / z15.5–19.5），本次一并记录待后续统一。
- 待 hw 确认 SW1 安装 z 后，再按最终 z 重切开口并重出 v3.3d 壳体 STL。

### 13.9.3 碰撞自检（v3.3d report）
- **62 对包络 / 61 结构对 / 0 违规 / 0 低于 0.5**；**33 项点检查 0 失败**；装配 60×40×22；两件 STL watertight（几何与 v3.3c 相同）。
- 关键间隙：**盘缘 ↔ SW1 包络 1.8**（≥1.8 要求 ✓）、编码器本体 ↔ SW1 包络 **4.05**、编码器本体 ↔ J1 4.75、焊盘 ↔ 刹车本体 **0.68**（保守保留）、J1 ↔ SW1 **0.5**（hw 内部对，已不重叠）。
- 编码器包络：本体 rot90 + 焊盘环 **r7.8**（实际焊盘环 7.72），焊盘在 case x25.97 / y4.70·7.23·10.17·12.70（z18）。

### 13.9.4 交付文件（v3.3d）
| 文件 | 说明 |
|---|---|
| `mech\\probe\\build_v3_3d_report.json` | 33 检 0 失败 + 碰撞 62 对 0 违规 + `power_switch_opening` 规格 + `envelope_update` |
| `mech\\exports\\top_template_1to1_v3_3d.pdf` / `.dxf` | 1:1 A4 顶视模板（标题 v3.3d；含新 SW1 包络、开口范围虚线、盘缘 1.8） |
| `mech\\exports\\case_v3_3d_back_shell.STL` / `..._front_shell.STL` | 壳体 STL（几何同 v3.2-A / v3.3c；**开关开口尚未重切**） |
| `mech\\build_v3_3d.py` / `make_template_v3_3d.py` + `probe\\_patch_build_v33d.py` / `_patch_tpl_v33d.py` | 生成脚本 |

### 13.9.5 待办 / 风险
1. **SW1 z 安装高度未定**（背装 / 矮型替换）→ 定后重切左壁开口并重出 STL。
2. 开口 13.0×6.5 的 z 位置（15.0–21.5）需与 SW1 实际 z 对齐，避免开口高于壳顶或与屏框/手指区冲突。
3. 焊盘↔刹车 0.68 为方焊盘保守值（hw 圆焊盘 1.13），保留。
"""

if "## 13.9 v3.3d" in s:
    print("already appended")
else:
    s = s.rstrip() + "\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended, total bytes", len(s.encode("utf-8")))
