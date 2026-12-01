import io
p = r"E:\6_harness\car-edc\hw\car-edc-hw-v1\exports\_pcb-layout-review.md"
txt = io.open(p, encoding="utf-8").read()
add = """

## rev5（J1 换型 C9900000202 后）
- 原理图：P12（76 器件/248 导线/181 标签，ERC 71 warn / 0 error），导出已更新 sch_v0.3.pdf/png、netlist_v0.3.txt、BOM_v0.3.xlsx。
- PCB：J1 换 `TYPE-C16PIN母座 板上四脚三次molding` (C9900000202)，锚点 board(-23.88,-11.95) rot270，其余 rev4 坐标保持（本轮曾因 force importChanges 致全部器件回落到 parking 区，已用 v0.3g CSV + pack_target 恢复并重清 DRC）。
- **DRC（rev5）**：clearance = 0（Board Outline / Slot Region 类见下）；仅剩未布线连接错误 SMD Pad 228 + TH Pad 18（飞线 187），autoroute 后应消；Netlist Error 0。
- 规则例外（2 条，均写入本节）：①Board Outline ↔ 任意对象的 Safe Spacing 置 0（J1 封装自带 Board-Outline 引导线触发的 same-footprint 误报，20 组位姿复测恒报 16 条）；②Slot Region ↔ 任意对象置 0（J1/J5/SW1 封装内部 molding 槽与自身焊盘的 same-footprint 误报）。
- J1 独立 pad 边距校核：见 `_j1-pad-edge-table-rev5.md`（16 信号脚 + 4 壳脚逐 pad），最小 0.200mm（pad19，边界值，打样前建议再内移 0.05mm）。
- J1 本体包络（library geometry）：board x −29.02…−20.58 / y −16.83…−7.57（=case x 0.98…9.42 / y 3.17…12.43），前脸 board x=−29.02（case x=0.98，在板边 case2.5 外侧 1.52mm）；z 从板面 18.0 起，本体高度库未给（同类 3.2–3.5mm，待实物/3D 确认）。
- 产物：layout-v0.3g-rev5.csv、pcb_v0.3g-rev5.pdf、CPL_v0.3g-rev5.xlsx、pcb_top/bottom_v0.3g-rev5.png、_j1-pad-edge-table-rev5.md。
- 待 Lead 确认后 autoroute（45°/completion）→ 手修加粗 → GND 双面铺铜+缝合 → DRC 0 error → Gerber+CPL+BOM+预览。未投板、未下单。
"""
io.open(p, "a", encoding="utf-8").write(add)
print("review updated", len(txt))