# -*- coding: utf-8 -*-
p = r"E:\6_harness\car-edc\hw\car-edc-hw-v1\exports\_pcb-layout-review.md"
txt = """

## rev6（FPC 屏 / 2026-11-30）
- 依据：rev5 clean 置位 + 原理图 P13（J3 2.54 THT → FPC1 HC-FPC-0.5-8P-FH20 C19273926；新增 Q3 SS8550H / R21 10R0603 / C29 1uF / C30 100nF / C31 100nF；LCD_BLK 删除）。
- 结果：**79 器件**（76 基线 − J3 − JP1/JP2 + FPC1/Q3/R21/C29/C30/C31），层分布 1:76 / 2:3（J2/J4/J5 背面），**DRC 0 error**（clearance/board-outline/slot/netlist 全 0），飞线 195。
- FPC1 置位 board(23.2, 7.2) rot90（口朝 −x），本体覆盖 x20.13–26.27 / y2.63–11.78，与 Lead 给 keepout x+20.0…+26.4 / y+2.5…+11.9 一致；16 信号焊盘落 x≈24.5、y5.45–8.95，距板边 ≥1.2mm。
- 禁布区自查（全部为空）：FPC keepout（20..26.4, 2.5..11.9）✓、插入净空（14.5..20, 2..12）✓、竖槽带（18.4..20.4, 2..12）✓。
- 屏投影区（x−18.4…18.4, y−2.6…17.1）内正面器件高度全部 ≤1.3mm（U1 0.8 / Y1 0.8 / 0402 0.5 / Q2 1.0 / Q3 1.0 / U3 1.1 / U4 1.0 / U5 1.1）。
- **JP1（BOOT0）、JP2（GAIN）已从 PCB 删除**：XH2.54-2P 直插高 7mm，无论放屏投影区（≤1.3mm）还是甲板开口区（≤1.5mm）都超高，且板下电池/后壳无空间 → 需 Lead 拍板：改成 SMD 焊盘/1.25 卧贴（需 v0.4 原理图换封装）或保持 DNP 不贴。
- 导出：car-edc-hw-v1_pcb_v0.3g-rev6.pdf(362,972B)、_CPL_v0.3g-rev6.xlsx(14,428B)、_BOM_pcb_v0.3g-rev6.xlsx(9,856B)、_gerber_v0.3g-rev6.zip(84,455B)、_layout-v0.3g-rev6.csv(79 行)。
- 未做：autoroute / 铺铜 / 投板。
"""
open(p, "a", encoding="utf-8", newline="\n").write(txt)
print("appended", p)
