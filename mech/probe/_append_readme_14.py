# -*- coding: utf-8 -*-
"""_append_readme_14.py - mark v3.3e as the frozen valid delivery, isolate drafts."""
import io
import os

HERE = os.path.dirname(os.path.abspath(__file__))
README = os.path.join(os.path.dirname(HERE), "README-V3-结构说明.md")

s = io.open(README, encoding="utf-8").read()

# 1) fix the stale file name in section 13.17.5
s = s.replace("case_v3_3f_front_shell.STL", "case_v3_3g_front_shell.STL")

# 2) drop any previously appended section 14 (idempotent re-runs)
marker = "## 14. 版本状态冻结"
if marker in s:
    s = s.split(marker)[0].rstrip() + "\n"

section = """
## 14. 版本状态冻结（2026-11-30 14:50）

> **当前有效交付 = v3.3e（冻结，不打印、不下单）。** v3.3f / v3.3g / v4.0 全部为草案，已隔离到
> `exports\\_draft_v3_3fg\\`、`exports\\_draft_v4_0\\`、`probe\\_draft\\`，不得混入正式交付目录。
> 恢复条件：屏幕实物 / FPC 引脚定义确认后，Lead 给「FPC 出线边与金手指朝向 / 22 还是 21mm /
> FPC 座最终位置与朝向」，再出 v4.1。

### 14.1 正式交付文件（exports 根目录，全部已复核水密）

| 文件 | 大小 | 复核 |
|---|---|---|
| `exports\\case_v3_3e_back_shell.STL` | 451,384 B | 9026 tris，60.000×40.000×18.000，11.571 cm³，watertight（open 0 / nonman 0） |
| `exports\\case_v3_3e_front_shell.STL` | 102,584 B | 2050 tris，60.000×40.000×4.000，2.653 cm³，watertight |
| `exports\\case_v3_3e_slider_cap.STL` | 14,284 B | 284 tris，3.0×5.0×2.5，0.031 cm³，watertight（滑块帽草案，随 v3.3e 一起评审） |
| `exports\\top_template_1to1_v3_3e.pdf` | 97,463 B | 1:1 A4（297.00×210.00 mm），机身 60×40 |
| `exports\\top_template_1to1_v3_3e.dxf` | 6,741 B | R12 ASCII，与 PDF 同源 |
| `probe\\build_v3_3e_report.json` | 42,891 B | `version = v3.3e-msk12c02-opening-cut`，点检查 0 失败、碰撞 0 违规 |

装配尺寸 60.000×40.000×22.000；v3.3e 关键间隙：盘缘↔屏框 0.55、盘缘↔左壁 0.25（盘心 18.25,8.7）、
SW1 开口 6.0(y)×3.5(z) @ y12.2–18.2 / z17.8–21.3（J1 净 1.2、上残壁 0.7）、刹车扫掠↔模式 0.55、
轻触帽顶 z22.5（H4.5，比盘顶高 0.5，基本齐平）、Q2/R20 不顶壳（距屏模块 ≥0.75、距屏框下沿 ≥1.4）。

### 14.2 草案隔离清单（不算交付）

| 位置 | 内容 | 状态 |
|---|---|---|
| `exports\\_draft_v3_3fg\\` | v3.3f（+J1 垫台）与 v3.3g（J1 非沉板 USB-C 开口重切）的 STL/模板，文件名 `draft_*` | 草案，暂停 |
| `exports\\_draft_v4_0\\` | v4.0 屏仓草案：1:1 顶视 PDF/DXF + iso/爆炸渲染 PNG，文件名 `draft_*` | 草案，封存等屏幕实物 |
| `probe\\_draft\\` | v3.3f/g 报告、滑块帽草案 STL、v3.3g/v4.0 预览 PNG、组件 npz | 草案 |
| `mech\\build_v3_3f.py`、`build_v3_3g.py`、`build_slider_cap_v33g.py`、`make_template_v3_3g.py`、`make_template_v4_0.py`、`render_v4_0.py` | 草案生成脚本（工具，非交付） | 保留待恢复 |

### 14.3 v4.0 屏仓草案结论（封存备查，不执行）

- 窗口 35.6×18.6 R1（面板 36.28×19.39 横放，AA 32.35×17.39，遮光边约 0.66–1.2）。
- 层叠（22mm）：后壳 0–1.5 / 喇叭腔 1.5–6.6 / 电池 6.6–16.1 / PCB 16.4–18.0 / FPC 弯折 2.0（r0.8）/
  裸屏面板 1.4（20.0–21.4）/ 前壳窗框 0.6（21.4–22.0）。
- FPC 20.09 从面板短边出 → 下折 → 板顶座；座候选 A(40,20) 路径够用，居中 (30,20) 需 25.4 > 20.09 不可行。
- **22→21 结论：按现有电池 903040 与喇叭腔不变的前提下不可行**（z18 以上只剩 3.0，屏 1.4 + 框 0.6 = 2.0，
  FPC 只剩 1.0 < 2.0 需求；PCB 下移 1.0 会压电池 0.7）。若用户接受腔高 5.1→4.6（腔体积 6.6→约 5.9 cm³）
  + FPC 空间 1.6 + 窗框 0.5，则可做 21mm，需重切后壳，作为 v4.1 的选项 B。

### 14.4 不动的部分

v3.3e 的 STL / 1:1 模板 / report 已按本文件冻结；除恢复 v4.1 外不再改动。所有交付仍为**只评审**：
不打印、不下单。
"""

s = s.rstrip() + "\n" + section
io.open(README, "w", encoding="utf-8", newline="\n").write(s)
print("README bytes:", os.path.getsize(README))
