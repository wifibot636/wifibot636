# -*- coding: utf-8 -*-
"""_freeze_v43.py - record the v4.3 "shell candidate" freeze in the docs."""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
readme = os.path.join(HERE, "README-V4-屏仓-v4.1草案.md")
idx = os.path.join(HERE, "exports", "README-交付清单.md")

extra = """
### 6. v4.3 冻结（壳体候选）

> 2026-11-30：Lead 审核 **v4.3 几何通过**（面板 19.40–20.96 / 屏下净高 1.40 / 窗框 1.04 /
> 泡棉槽 0.5 / 加强带 0.8×1.0 / 槽 z18–21）。**v4.3 冻结为"壳体候选"，不再改壳**；
> 等屏供应商确认排线形态后再定最终版。

FPC 方案（Lead 定调，三选一，壳体不迁就 21mm）：
1. **首选**：供应商**预折 Z 折**（折弯定型），壳体侧只保留 **~8–10mm 直段**插入座；
2. 备选：换/定制**短尾 10–12mm** 版本；
3. 兜底：加 **8P FPC 转接小板**（成本 +¥2–3、厚度 +0.5），尽量不用。

**短尾直段预复核（几何，未改壳）**：面板右短边出线（z≈20.2）→ 槽内 1 次 90° 折（r0.8）→
垂直段 0.8 到插入口 z19.4 → 水平 1.5 插入（插入深度 4.5）。需要直线长度 ≈ 0.8+1.5+1.26(弧)
≈ 3.6mm；短尾 8mm 就有 **≈4.4mm 余量**，10–12mm 更宽松 → **槽 2.0×9.6×3.0 足够**。
若供应商只能 21mm，再讨论转接板方案。
"""

with io.open(readme, "a", encoding="utf-8", newline="\n") as f:
    f.write(extra)

# index: add a "壳体候选（冻结）" line
txt = io.open(idx, encoding="utf-8").read()
line = "\n- `_draft_v4_3\\` —— **v4.3 屏仓壳体候选（已冻结，仅评审）**：面板 19.40–20.96、屏下净高 1.40、\n  窗框 1.04、泡棉槽 0.5、加强带 0.8×1.0、FH20 让位槽 z18–21；FPC 方案待屏供应商确认（预折/短尾/转接板）。\n"
if "_draft_v4_3" not in txt:
    txt = txt.rstrip("\n") + "\n" + line
    io.open(idx, "w", encoding="utf-8", newline="\n").write(txt)

print("readme", os.path.getsize(readme), "index", os.path.getsize(idx))
