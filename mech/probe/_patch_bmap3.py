"""_patch_bmap3.py - mark BOARD_A as approved in both READMEs."""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

p1 = os.path.join(HERE, "README-V3-case-to-board-map.md")
s = io.open(p1, encoding="utf-8").read()
old = "1. 采用 BOARD_A 还是 BOARD_B（§3）；"
new = ("1. **BOARD_A 已由 Lead 批准为默认（2026-11-30）**；请按采购件 2D 回填 §3.1 包络表，"
       "并确认「本体+焊脚」不越过 board x=+26.0、本体沿 x 深度 ≤8.5 mm（否则切 BOARD_B）；")
assert old in s
s = s.replace(old, new, 1)
io.open(p1, "w", encoding="utf-8", newline="\n").write(s)
print("map README patched")

p2 = os.path.join(HERE, "README-V3-结构说明.md")
s = io.open(p2, encoding="utf-8").read()
old = "**拨轮避让板边（最终）**：板 55×35 R2，右边缘在 board y −17.5…−2.5 内缩到 **board x = +26.0**（case x 56.0，缺口 1.5 × 15 mm）；备用深缺口形状（board x = +17.0）同放在 `exports\\v3_board_fit_for_eda.dxf` 的 BOARD_B 图层。板框/开孔/器件中心/keepout 都在这份 DXF 的 case 坐标系里，可直接与 `case_v3_openings.dxf` 叠图。"
new = ("**拨轮避让板边（Lead 已批准 BOARD_A 为默认）**：板 55×35 R2，右边缘在 board y −17.5…−2.5 内缩到 **board x = +26.0**（case x 56.0，缺口 1.5 × 15 mm、内角 R0.6）；备用深缺口（board x = +17.0）保留在 `exports\\v3_board_fit_for_eda.dxf` 的 BOARD_B 图层。"
       "**BOARD_A 的成立前提**（详见映射文档 §3.1）：① 采购件 2D 确认编码器「本体+焊脚」不越过 board x=+26.0、沿 x 深度 ≤8.5 mm；② 本体最内点 x_min=57.0−d 与电池 x_max=48 的间隙 ≥0.5 mm（v3.0 假设 d=8.0 → **净间隙 2.0 mm，够**）。任一不满足改 BOARD_B。"
       "板框/开孔/器件中心/keepout 都在这份 DXF 的 case 坐标系里，可直接与 `case_v3_openings.dxf` 叠图。")
assert old in s
s = s.replace(old, new, 1)
io.open(p2, "w", encoding="utf-8", newline="\n").write(s)
print("structure README patched")
