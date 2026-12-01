# -*- coding: utf-8 -*-
"""_append_readme_13165.py - §13.16.5 draft cap + integrated arm (Lead m03005)."""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(HERE, "README-V3-结构说明.md")
s = io.open(p, encoding="utf-8").read()

block = u"""

### 13.16.5 滑块帽 + 一体内伸臂（Lead m03005 选 A，草案已出）
- **设计**（case 坐标，左壁外表面 x=0）：
  | 部位 | x | y | z | 说明 |
  |---|---|---|---|---|
  | 帽体 | −1.0 … 2.0 | 12.2 … 16.2 | 19.4 … 21.3 | 3.0×4.0×1.9，出壁 1.0，R0.6 |
  | 根部加强肋 | 2.0 … 2.6 | 12.85 … 15.55 | 19.4 … 21.3 | 帽面后方整高肋（台阶式，非圆弧） |
  | 内伸臂 | 2.0 … 3.6 | 12.95 … 15.45 | 19.4 … 20.6 | 厚 **1.2**，跨过开关本体顶 z19.4 |
  | 拨柄座 | 3.6 … 5.8 | 12.55 … 15.85 | 19.4 … 21.3 | 2.2×3.3×1.9，R0.3（口袋周围加厚） |
  | 口袋 | 4.10 … 5.30 | 12.85 … 15.55 | 19.4 … 20.8 | 深 **1.4**（**占位，待 hw 拨柄高度**）；x 壁 0.5、y 壁 0.3 |
- **顶壁 0.50**（21.3−20.8）、口袋中心 x=4.70 对准拨柄 x=4.8（覆盖 4.10–5.30，余量 0.58）。
- **可打印性**：整体为 z 向分层实体，建议打印时**帽顶面（z=21.3）朝下贴床、口袋开口朝上**，臂水平打印，无需支撑；根部加强肋替代 0.3 圆角（阶梯式，FDM 强度足够），若实物仍嫌弱可把臂厚 1.2→1.5（顶壁不变）。
- **草案产物**：`mech\\build_slider_cap_v33g.py` → `probe\\draft_v3_3g_slider_cap.STL`（716 tris，**6.800×4.000×1.900mm**，0.037cm³，watertight open=0 nonman=0），报告 `probe\\build_v3_3g_cap_draft_report.json`。
- **仍是草案**：口袋深 1.4 待 hw 实测拨柄高度；柄高 h → 口袋深 = h + 0.15~0.2，顶壁 = 1.9 − 口袋深 ≥ 0.5（h ≤ 1.2–1.25）；h > 1.25 则帽整体上移并报开口 z 上限（必要时 21.5）。臂 y 宽度待拨柄截面确认后微调。
- 最终 v3.3g 时帽+臂作为独立 STL（`case_v3_3g_slider_cap.STL`），模板标注装配方向（口袋朝 −z、扣在拨柄上、出壁 1.0）。
"""
if "13.16.5" in s:
    print("already present")
else:
    io.open(p, "w", encoding="utf-8", newline="\n").write(s + block)
    print("appended chars", len(s + block))
