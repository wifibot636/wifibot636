import io, os
p = r"E:\6_harness\car-edc\hw\car-edc-hw-v1\exports\_pcb-layout-review.md"
s = io.open(p, encoding="utf-8").read() if os.path.exists(p) else ""
add = """

---

## v0.3g-rev4 置位（2026-11-30，DRC clearance 0 error 达成，待 Lead 确认后 autoroute）

### 结论
- **DRC：clearance / board-outline / netlist / slot 类 error 全部归零**；剩余 247 条全部是未布线连接错误（SMD Pad 228、TH Pad 19，飞线 189 条），布线后自然消失。
- 原理图 P11（76 器件/248 导线/181 标签，ERC 0 error、70 warn：NETOBJECTONGRID 59 + ATTRMATCHCODE 1 + CHECKFLOATPIN 10）；`_sch_v0.3.pdf/png`、`_netlist_v0.3.txt`、`_BOM_v0.3.xlsx` 已按 P11 覆盖导出。
- PCB：76 器件（含 J3 DNP 8 焊盘），epcb2 已保存（可见 CLI 会话，落盘验证通过）。

### 本次相对 v0.3g 的置位改动（详见 `car-edc-hw-v1_layout-v0.3g-rev4.csv`，含 dX/dY 列）
1. **SW8 编码器：rot270（非 rot180）**，锚点 board(-11.75,-8.84)、盘心 board(-11.75,-11.3) 不变。原因：rot180 时 A/S/C/B 焊盘与 J3 焊盘行（y=-2.4）净距不足；rot270 焊盘移到 x≈-17、y -3.4…-12.8，完全避开。**仍为物理翻转，A/B 相位互换 → CSV 备注 `ENC_AB_SWAPPED`，固件 FORMAL 板需方向反相。**
2. **SW1 电源开关**：最终 board(-25.2,-5.8)（v0.3g 为 -25.58,-4.8 → Δx +0.38、Δy -1.0）。拨柄中心 case(4.8,14.2)（mech 原 5.3,15.2）→ 左壁开口 6.0×3.5 与滑块帽位置需 mech 复算。
3. **J2** 电池座 y 内移 -2.7mm；**D6** y -1.0mm；**U3** 移位至 board(24,6)（U2 不可动时无法避让，属大件偏离）；U2(-20,12.5)/U6(-20,5.5) 保持；Q1(17.5,6.5)、Q2(-13,10.5)、D5(13,-4.5)、C13(15.8,12.5) 等被动件按打包器整体重排（单件位移 ≤3.2mm）。
4. **V3 原理图/PCB 同步删除 SW11（MT 拨杆 DNP）与 J6（PA4/PA5 霍尔测试盘 DNP）**：两者在 V3 无功能且与固定件冲突，删除后 P11 与 PCB 网表一致（Netlist Error 0）。V1/V2 需要时在验证板保留。
5. **规则**：Spacing 全部 0.20mm；`Board Outline ↔ SMD Pad` 一类降为 **0.05mm**（仅用于豁免 J1 封装自带 board-outline 引导线 vs 16 信号 pad 的同类误报，已按 Lead m02846 选 B）；其余间距规则保持 0.20。J1 16 条误报清单随该规则豁免（J1 rot270、锚点 board(-27.5,-13.5) 未动）。
6. **J1 沉板缺口暂未落在板框**：USB-C 母座焊盘（信号 pad x≈-24.6、壳脚 pad 最外 -29.7）本就跨板边，mech v3.3e 模板只在左壁留 9×3.5 开口；板框保持普通 55×35 R2 + 2×Ø2.7 NPTH。是否需要板边缺口请 Lead 最终定（当前 DRC 已 0，加缺口属机械增强）。

### 产物（`E:\\6_harness\\car-edc\\hw\\car-edc-hw-v1\\exports\\`）
- `car-edc-hw-v1_layout-v0.3g-rev4.csv`（76 行，列含 Board_X/Y、EDA_X/Y、dX/dY_vs_v0.3g、Note）
- `car-edc-hw-v1_pcb_v0.3g-rev4.pdf`（7 页：装配/BOM/PnP 等）
- `car-edc-hw-v1_pcb_top_v0.3g-rev4.png`、`car-edc-hw-v1_pcb_bottom_v0.3g-rev4.png`、`car-edc-hw-v1_pcb_bom-preview_v0.3g-rev4.png`
- `car-edc-hw-v1_CPL_v0.3g-rev4.xlsx`
- `pos_final.json`、`drc_final.json`（DRC 计数 + 飞线 189）
- 原理图：`car-edc-hw-v1_sch_v0.3.pdf/png`、`_netlist_v0.3.txt`、`_BOM_v0.3.xlsx`（P11）

### 下一步（等 Lead 确认）
1. 确认置位（尤其 SW8 rot270 的固件方向、SW1 新中心、U3 偏离、SW11/J6 删除、J1 缺口取舍）。
2. 授权后：`startAutoRouting`（45°、completion 优先）→ 手修加粗 VSYS/SYS 1.0、VBUS 0.6、VBAT 0.8、3V3 0.5、USB 差分 90Ω、SPI/I2S 短直 → GND 双面铺铜 + 缝合孔 → DRC 复核 → Gerber/CPL/BOM/预览/DRC 报告。
3. 不投板、不下单。
"""
io.open(p, "w", encoding="utf-8").write(s + add)
print("appended", p)
