# -*- coding: utf-8 -*-
"""_append_readme_138.py - append the v3.3c envelope-update section to README."""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(HERE, "README-V3-结构说明.md")

for enc in ("utf-8", "utf-8-sig", "gbk"):
    try:
        s = io.open(p, encoding=enc).read()
        used = enc
        break
    except UnicodeDecodeError:
        continue
else:
    raise SystemExit("cannot decode README")

sec = u"""

## 13.8 v3.3c 包络更新（hw-eda v0.3g，2026-11-30）

**壳体几何未改**（与 v3.2-A 完全相同），本版只更新「器件包络」与碰撞自检口径：

1. **编码器包络 = 本体 rot90 + 焊盘环**
   - 真本体 rot90 后 **10(x) × 11.1(y)**，bbox case **x13.25–23.25 / y3.15–14.25**（z18–20）；机械脚 1..6 落在 x15.45–23.81 / y3.30–14.10。
   - 焊盘 A/S/C/B 在 **r7.72 环**上：case **x25.97 / y4.70 / 7.23 / 10.17 / 12.70**（z18），**在本体 bbox 之外**，但在板内、且在拨盘 keepout r7.55 之外 **0.17**。
   - 口径改为「焊盘可在本体 bbox 外，但必须：在板内、keepout 外、不与其它器件干涉」；report 里 4 个焊盘作为独立包络参与两两检查。
2. **SW1 电源开关（实件 SS12D00G3_C50377147）**
   - 实际本体只有 **8.8 × 3.8**（不是 13×6）。按「13 沿 y、向板内只伸 3.8」建模：本体 **x≤6.3、y9.6–18.4、z18–23**。
   - 若 13 沿 x（向板内 8.8 → x≤11.3）则与盘缘 x11.0 **干涉 0.3**，不可行。
   - SS12D00 额定 0.5A 不够，**hw 要换 1A 型号 → 当前 SW1 包络为暂定值**；新物料到手后需复核左壁开口兼容性与「盘缘 ↔ SW1 ≥0.5」，若开口变化再出 v3.3c 开口/STL 微调（仍不打印）。
3. **微动 rot90 已由 hw 确认允许**（HX DM1-3P，旋转只改焊盘排向；长柄是打印件），结构几何无需改动。

### 13.8.1 collision-check（62 对包络，61 对结构相关）
| 对 | XY 最小间隙 | 判定 |
|---|---|---|
| SW8 焊盘 A/B/C/S → 刹车本体（x27.1） | **0.68**（方焊盘保守值；hw 按圆焊盘算 1.13） | ✓ |
| 刹车本体 → 点火轻触 | 1.05 | ✓ |
| 盘缘 → 刹车本体 | 1.60 | ✓ |
| 焊盘 A ↔ 焊盘 B | 1.63 | ✓ |
| 编码器本体 → SW1 包络（x≤6.3） | 6.95 | ✓ |
| 编码器本体 → J1 包络（x≤8.5） | 4.75 | ✓ |
| 盘缘 → 屏框下沿 | 0.55 | ✓ |
| 盘缘 → J1 本体 | 2.50 | ✓ |
| 盘缘 → SW1 本体 | 4.70 | ✓（旧口径 0.5 已放宽） |

**结论：61 对结构包络 0 干涉、0 低于 0.5；33 项点检查 0 失败。**

### 13.8.2 需要 hw 处理的内部冲突（不算结构违规）
- **J1 本体（x≤8.5、y≤10.65）↔ SW1 变体 A 本体（x≤6.3、y9.6–18.4）在 y9.6–10.65 重叠** → 已作为 `hw_internal_pairs` 单独列出（gap 0），建议 hw 把 SW1 中心上移或把开口移到 y12.5 以上。

### 13.8.3 交付文件（v3.3c）
| 文件 | 说明 |
|---|---|
| `mech\\probe\\build_v3_3c_report.json` | 33 项点检查 0 失败 + `collision_check`（62 对 / 61 结构对 / 0 违规）+ `envelope_update` + clearances |
| `mech\\exports\\case_v3_3c_back_shell.STL` / `..._front_shell.STL` | 壳体 STL（60×40×18 / 60×40×4，watertight，几何同 v3.2-A） |
| `mech\\exports\\top_template_1to1_v3_3b.pdf` / `.dxf` | 1:1 A4 顶视模板（已更新：rot90 本体 + r7.72 焊盘环 + 4 焊盘；SW1 口径按实件） |
| `mech\\exports\\v3_3c_case_coords_for_hw.csv` | hw 用坐标表（含焊盘环、SW1 8.8×3.8 暂定、J1 y≤10.65） |
| `mech\\build_v3_3c.py` / `probe\\_patch_build_v33c.py` | 生成/派生脚本 |

### 13.8.4 风险
- SW1 换 1A 型号后本体可能变大（尤其高度/拨柄位置），左壁开口（现 y11–17 占位）可能需要调整 → 等 hw 新物料。
- 编码器焊盘距刹车本体仅 0.68（方焊盘保守），若 hw 焊盘实际更大需复核；1A 开关与 J1 的 y 向重叠由 hw 解决。
"""

if "# 13.8 v3.3c" in s or "## 13.8 v3.3c" in s:
    print("already appended")
else:
    s = s.rstrip() + "\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended, total bytes", len(s.encode("utf-8")))
