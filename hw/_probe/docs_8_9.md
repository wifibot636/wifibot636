
## 8.9 v0.3f（V3 板最终置位候选，2026-11-30，Lead m01919）

> v0.3e 基础上三处收口：删 V1/V2 五键 DNP 件、轻触换 4.0mm 高、其余锁值。**不布线、不投板**。

1. **PCB 置位删除 5 件**：`SW2/SW3`（DNP 左右转键）、`SW12/SW13`（DNP 油门/刹车备用轻触）、`J3`（2.54 8P LCD 排针）。依据 mech v3.2-A：SW3 与刹车微动本体干涉、SW12/SW13 本体伸出甲板 y16.5、J3 在屏下。**原理图保留这些件（DNP）**，网表/ERC 不变；V1/V2 以后用独立板。
2. **SW6/SW7 轻触换 4.0mm 高（帽顶 z22 = 盘顶）**：`TS-1102S-6x6x4.0-250`（C48533243，6×6，H4.0，SMD，焊盘 6.0×6.0 P4.50 LS9.0）。原 `TS-1187A-B-A-B`（C318884，H5.1）帽顶 23.1 高 1.1mm。**焊盘与旧 5.1×5.1 P3.70 不兼容 → v0.4 换 symbol/footprint + BOM**；本 CSV 器件名/尺寸按新料号占位。若不想换封装，可改 `TS-1187A-B-I-B`（C2885114，5.1×5.1 P3.70，H4.5，帽顶 22.5，高 0.5mm），待 Lead 拍板。
3. **其余锁值**：电池中心 case 28、SW8 正面 rot180 盘心 case(51.0,8.7)、SW10 case(34,5.9)、板框普通 55×35 R2、J2 裸焊盘、J6/JP1/JP2 DNP/待改、RGB 甲板开口；mech v3.2-A 已确认**不需要月牙/缺口**（盘 z20–22 悬在甲板凸边 z18–19.5 上方 0.5mm，屏框留 0.55mm）。
4. **校验**：`exports\car-edc-hw-v1_layout-v0.3f.csv` **89 行 = 75 器件 + 14 结构行**（DNP 2：SW11/J6），与 mech 表 8 锚点 **0.00mm**；SW8 盘缘 case x43.75–58.25/y1.45–15.95（距右壁 0.25mm）、焊盘距盘心 7.86–8.70>7.25 可焊；SW10 与 SW7 间隙 0.05mm。
5. **产物**（`hw\car-edc-hw-v1\exports\`）：`car-edc-hw-v1_layout-v0.3f.csv`、`…_pcb-layout-v0.3f.png`、`…_pcb-v0.3f_overlay-mech.png`、`…_coord-check-v0.3f.md`、`…_board_outline_v0.3f.dxf`；复现 `hw\_probe\gen_layout03f.py`。变更记录见 `hw\car-edc-hw-v1\CHANGELOG-v0.3.md` §12.10。
6. **v0.4 待办**：轻触封装/料号、J2 裸焊盘符号、J6/JP1/JP2 改 1.25 卧贴、J5 pogo 定义、BOM 删五键/更新轻触、原理图重导复核 29/29 + 0 error。
