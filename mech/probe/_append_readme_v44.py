# -*- coding: utf-8 -*-
"""_append_readme_v44.py - append the v4.4 chapter (carrier frame + screws)."""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(HERE, "README-V4-屏仓-v4.1草案.md")
extra = """
---

## v4.4 屏仓草案（裸 FPC 屏 + 3D 打印压框，仅评审）

> 草案，未打印、未下单。**当前有效交付仍是 v3.3e**（`exports` 根目录）。
> v4.4 产物全部在 `exports\\_draft_v4_4\\`。基于 Lead m03854：屏 36.28×19.36、
> 屏腔 36.4×19.5、窗口 34.6×18.6 R1 不变、改「打印压框 + 螺丝」固定。

### 1. 关键参数

| 项 | 值 |
|---|---|
| 裸屏 LCM | 36.28×19.36×1.56（AA 32.35×17.39），z **19.40–20.96** |
| 屏腔（前壳） | 36.4×19.5，腔底 19.40（= 屏下净高 18.00→19.40 = **1.40**） |
| 前壳窗框 | z 20.96–22.0（**1.04**），窗口 34.6×18.6 R1，背面泡棉槽 0.5（z20.96–21.46） |
| 3D 打印压框 | **36.4×19.5×1.2**，z **18.20–19.40**；中央开口 **33×16**；泡棉槽 0.5 环（z18.9–19.4，贴 0.5 泡棉压屏四边）|
| 压框固定 | **2×M2×3.5 自攻**：前壳 Ø4.6 吊柱 @ case **(10.2,35.5)/(49.8,35.5)**，z19.4–20.96，Ø1.6 导孔；压框两侧 tab（x8.0–12.4 / 47.6–52.0，y34.0–37.0）上 Ø2.2 通孔 + Ø3.6×0.5 沉头（头在 z18.2–18.7）|
| FPC 出口槽 | 压框右border **1.7×10**（x46.5–48.2 / y22.4–32.4，通到外缘；1.5 会在外缘留 0.2 壁挡排线）|
| FPC 座 | FH20（C19273926）9.15×6.14×H2.0，case x49.9–56.4 / y22.4–31.9，口朝 −x，插入 4.5 |
| 总厚 | 22.0（不做 21mm）|

### 2. 装配顺序（干装）

1. 屏幕放入前壳屏腔（面板 z19.40 贴在腔底/屏框背面）。
2. 压框背面贴 0.5 泡棉，扣在屏背（z18.20–19.40），FPC 从压框右槽引出。
3. 2×M2×3.5 自攻从下方穿过压框 tab（Ø2.2）、拧入前壳 Ø4.6 吊柱导孔（Ø1.6）。
4. FPC 在压框开口内 180° 回折 → 穿过右侧竖槽 → 90° 折 → 插入 FH20（口朝 −x，插入 4.5）。

### 3. FPC 路径与间隙（4:1 剖面 `draft_v4_4_fpc_fold_zoom.png`）

- 屏背 19.40 与 PCB 18.00 之间净空 **1.40**；FPC 0.30 厚。
- 180° 回折 r0.5 → 叠层高 2t+2r ≈ **1.10 < 1.40** ✓；层 1 19.10–19.40、层 2 18.50–18.80。
- 层 2 底 → PCB **0.50**；层 1 顶 → 压框底 **0.30**；座口 18.85–19.15 → PCB **0.85**；净通道（面板缘→座）≈1.7。

### 4. 自检（`probe\\_draft\\draft_build_v4_4_report.json` / `..._carrier_report.json`）

| 件 | tris | bbox | 水密 |
|---|---|---|---|
| back shell（与 v3.3e 相同）| 9026 | 60.000×40.000×18.000 | ✓ |
| front shell A（深槽 FH20）| 6640 | 60.000×40.000×4.000 | ✓ |
| front shell B（备用浅槽）| 5836 | 60.000×40.000×4.000 | ✓ |
| carrier frame | 1844 | 36.400×19.500×1.200 | ✓ |

点检查 0 失败；压框 FPC 槽、tab、沉孔、泡棉槽环均已建出。

### 5. 文件（`exports\\_draft_v4_4\\`）

- `draft_case_v4_4_A_back_shell.STL`（451,384B）
- `draft_case_v4_4_A_front_shell.STL`（339,284B）/ `_B_front_shell.STL`（299,084B，FH20 深槽备用）
- `draft_carrier_v4_4.STL`（92,284B）
- `draft_v4_4_screen_bay_1to1.pdf`（35,453B）/ `.dxf`（23,622 chars / 376 LINE）
- `draft_render_v4_4_iso.png`、`draft_render_v4_4_explode.png`
- `draft_v4_4_fpc_fold_zoom.png`
- 报告：`probe\\_draft\\draft_build_v4_4_report.json`、`draft_build_v4_4_carrier_report.json`

脚本：`build_v4_4.py`、`build_carrier_v4_4.py`、`make_template_v4_4.py`、`make_dxf_v4_4.py`、`make_fpc_fold_v44.py`、`render_v4_4.py`。

### 6. 待确认 / 风险

1. **M2×3.5 自攻**有效螺纹长度 3.5 中约 2.4 进入 Ø1.6 导孔（吊柱 z19.4–20.96 仅 1.56 高）：建议改 **M2×4 或 4.5**，或把导孔加深到 z21.4（本版导孔按 z21.4 计）。
2. 压框 1.2 厚 + 泡棉槽 0.5 → 仅 0.7 实体，中央开口大，建议打印 PLA/PETG 0.2 层高 4 壁。
3. FH20 翻盖开启净空 3.0（z18–21 已留）；座包络 ±0.2 待实物。
4. 屏投影区正面元件 ≤1.3（hw2 约束，本版净高 1.40）。
5. FPC 实际折弯 r 与排线补强板尺寸需实物；若 r 不足可把窗框 1.04→0.9（净空 1.54）。
6. v3.3e 仍为唯一有效交付；v4.x 未打印未下单。
"""
with io.open(p, "a", encoding="utf-8", newline="\n") as f:
    f.write(extra)
print("appended", len(extra), "chars; new size", os.path.getsize(p))
