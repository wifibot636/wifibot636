# car-edc-hw-v1 原理图 v0.3 + PCB 布局草案 说明（面向用户）

- 日期：2026-11-30 ｜ 设计：hw-eda ｜ 依据：`docs/pinmap.md` v0.2、`docs/interface-mech-hw.md` v0.3.1、`docs/power-audit-v1.md`
- 一句话：**原理图 v0.3 已完成并能导出 PDF/网表/BOM（ERC 0 error）**；PCB 只做到「板框 + 布局坐标 + 预览图」，真实 Gerber 需要你在 GUI 里点几步导（原因见 §5）。
- 详细改动清单见 `hw\car-edc-hw-v1\CHANGELOG-v0.3.md`。

## 1. 现在能直接拿去用的文件

目录：`E:\6_harness\car-edc\hw\car-edc-hw-v1\exports\`

| 文件 | 用途 |
|---|---|
| `car-edc-hw-v1_sch_v0.3.pdf` | 原理图，A4 一页，打印/发给板厂或评审看 |
| `car-edc-hw-v1_sch_v0.3.png` | 同上的图片版，发微信/贴文档 |
| `car-edc-hw-v1_netlist_v0.3.txt` | 网表（给 PCB 或做连通性核对） |
| `car-edc-hw-v1_BOM_v0.3.xlsx` | 元件清单（含立创料号，DNP 已剔除） |
| `car-edc-hw-v1_board_outline.dxf` | 板框 55×35、R3、四角 Ø2.2 孔，可导入 EDA/结构软件 |
| `car-edc-hw-v1_layout-v0.3.csv` | 78 个器件的布局坐标（XY/层/角度），PCB 里拖位置照它来 |
| `car-edc-hw-v1_pcb-layout-v0.3.png` | 布局草案预览（蓝=正面，绿=背面，灰=DNP） |
| `_headless-empty-board-demo/` | 空板导出演示，**不能打样**（见其中 README） |

工程本体：`E:\6_harness\car-edc\hw\car-edc-hw-v1\car-edc-hw-v1.eprj3`（双击用嘉立创 EDA 专业版打开，原理图在 Schematic1 / 页 P7）。

## 2. 电路方案（v0.3）

**电源链**（按审计全部修正）：

```
USB-C VBUS ──TP4056(U2)──> BAT_RAW ──LM66100(U6 理想二极管)──┐
      │                      │                                ├─> VSYS ──SW1 电源开关──> SYS ──AP2112K(3.3V/600mA)──> 3V3
      └──SS14(D6)────────────┴────────────────────────────────┘
电池 J2(903040 1000mAh) ── DW01A(U5)+FS8205A(Q1) 负端保护 ──> BAT_RAW
```

- 充电：TP4056（C382139），PROG 2.4kΩ ≈500mA；TEMP 接地取消温检。
- 插 USB 自动开机、电池不过放/过流：D6 + LM66100 或门 + DW01A/FS8205A。
- 电源开关在或门之后：关掉开关只充电不开机；VSYS 100µF 保功放峰值。
- VBUS 检测 → PA9；电池电压分压 → PA3（100k/100k）。

**控制/显示/音频**：
- 转向：SIQ-02FVS3 拨轮编码器（A/B→PA6/PA7，推按→PB0）
- 油门/刹车：2× HX DM1-3P 长柄微动（PB10 / PB14）
- 启动/模式：2 个 5.1mm 轻触（PC13 / PA8），无键帽
- 左右转轻触（SW2/SW3）焊盘保留，**V3 不贴**；换挡拨杆位（SW11）预留，不贴
- 屏：8P 2.54 排针（SPI3：SCK PB3 / MOSI PB5 / CS PA15 / DC PB4 / RST PB6 / BL PB7 经 100Ω）
- 音频：MAX98357A（I2S2：PB13/PB12/PB15），喇叭 JST1.25 2P
- 调试：5P 2.54 pogo（3V3/SWDIO/SWCLK/NRST/GND）；BOOT0 跳线进 DFU
- RGB 三色：PA0/PA1/PA2 各串 330Ω；充电/充满双色指示

## 3. BOM 与采购

- 元件清单：**78 个器件（74 个贴装 + 4 个 DNP）**，全部为立创商城料号，见 `car-edc-hw-v1_BOM_v0.3.xlsx`。
- 直接能买：MCU(F411CEU6)、TP4056(C382139)、LM66100(C717054)、DW01A(C18164398)、FS8205A(C2830320)、SS14(C53058726)、AP2112K、MAX98357A、USB-C 16P、SIQ 编码器(C2925423)、HX 微动(C25168851)、5.1mm 轻触、JST1.25、8P 排针、pogo 5P、晶振、全部阻容。
- **不需要自建库**：所有器件都来自系统库（半离线模式自带立创库），符号/封装/3D 齐全。
- 需要你确认的机械件（不在 PCB BOM 内）：拨轮帽、微动手柄/踏板、5.1mm 键帽、Ø8.5 按钮帽（如果做 V1/V2）。
- 成本估算（未抓实时价）：单板器件 ≈**¥47–53**；5 片含 PCB+SMT ≈ **¥420–560（¥84–112/片）**；不含电池/屏/喇叭/外壳。

## 4. 引脚契约（29 项全部核对一致）

见 `CHANGELOG-v0.3.md` §4 表格。要点：PB3/PB5/PA15/PB4/PB6/PB7=屏；PA6/PA7/PB0=拨轮；PB10/PB14=油门/刹车；PC13/PA8=启动/模式；PB13/PB12/PB15=I2S；PA11/PA12=USB；PA0/PA1/PA2=RGB；PA3=电池采样；PA9=VBUS 检测；PA13/PA14=SWD。

## 5. PCB 只做到「布局草案」的原因（重要）

嘉立创 EDA 的 CLI/MCP 在 **headless 隐藏窗口**下，PCB 画布的「导入变更 / 移动器件 / 画线 / 保存」全部不生效（接口返回 true 但实际不落盘，导出的 Gerber 是空板）。原理图/Source 接口没有这个问题，所以原理图是全自动生成的。

因此 PCB 实体需要你在 GUI 里做一遍（约 20~30 分钟出第一版 Gerber）：

1. 双击 `.eprj3` 打开工程 → 打开 `PCB1`。
2. 菜单「设计 → 导入变更 / Update PCB」，把 78 个器件带进 PCB。
3. 「设计 → 板框 → 导入 DXF」选 `car-edc-hw-v1_board_outline.dxf`。
4. 按 `car-edc-hw-v1_layout-v0.3.csv` 拖器件（XY 单位 mm，原点=板左下角；Layer=B 的翻到背面；Rotation=逆时针角度）。
5. 布 2 层线（先通电源 VSYS/SYS/3V3、SPI、I2S、USB），跑 DRC。
6. 制造 → 导出 Gerber / 贴片坐标 / BOM / PCB PDF。

> 只是"看看板子长什么样"的话，导入器件+板框后截图即可，`pcb-layout-v0.3.png` 已经是同一份布局。

## 6. 待确认 / 风险（需要你或结构/固件拍板）

1. **LM66100 的 CE# 接法**：现用 100k/100k 从 VBUS 分压（USB 在时关断电池通路），ST 悬空。按 TI 手册推断可行，样机需实测。
2. **SIQ-02FVS3 拨轮机械尺寸**（12×12 出轴/帽）+ **HX DM1-3P 手柄长度/行程**：需结构件打样确认；V3 的整机 60×40×22（v0.3.1+喇叭加厚）要先按实物量。
3. **V1/V2 兼容**：v0.3 为 V3 优化，只留了 2 个 5.1mm 轻触；V1/V2 的"5 键方案"需 v0.4 恢复焊盘或另出 BOM 变体。
4. **电源开关额定**：SS12D00G3 只有 0.5A，系统峰值 0.6~1A 偏紧，建议换 1A 型号（v0.4）。
5. **功放模式**：MAX98357A 的 SD_MODE 接 3V3 是左声道，固件写 L=R 即可；插 USB 与电池供电音量差 2~3dB 需固件补偿。
6. **电池连接**：J2 目前是 JST1.25 2P 座（原计划焊线），结构要留插拔空间；要焊线可改焊盘。
7. **PCB 未布线**：布局只是草案，电源/SPI/I2S 关键线需在 GUI 里实际走线并通过 DRC 才能打样。

## 7. 下一步建议

- 你在 GUI 里导入器件+板框、按 CSV 摆位、布线 → 导出 Gerber/贴片图，我这边可以帮你核对网表/DRC 与 BOM 差异。
- 结构确认拨轮/微动尺寸后，我出 v0.4：V1/V2 焊盘恢复、SW1 换 1A、LM66100 若实测不稳换 AO3401 方案、NTC 选配（PA4/PA5 测试盘 J6 已加，DNP）。
- 屏/电池/喇叭到货后先单独点灯验证（F411 最小系统飞线即可），再投第一版 5 片。

## 8. v0.3b 置位修订（2026-11-30，task-33）

> 只调 PCB 置位口径与板框，不改电源拓扑；原理图仅加 2 颗 DNP 轻触（SW12/SW13）。

### 8.1 原理图变化
- 新增 SW12/SW13（TS-1187A 5.1mm 轻触，DNP）与 SW9 油门 / SW10 刹车并联——V1/V2 五键版可贴，V3 不贴。
- 器件数 78 → **80**（74 贴装 + 6 DNP），ERC 319 warn / **0 error**，网表 29/29 仍一致。
- U3（AP2112K）EN=SYS 常使能、SW1 切 VSYS→SYS；U6（LM66100）CE# 由 VBUS 100k/100k 分压控制（插 USB 断电池、拔 USB 通电池）。

### 8.2 板框（BOARD_A，Lead 定稿）
- 55×35 mm、**R2** 圆角、1.6 mm 厚；右边缘在 board y −17.5…−2.5 内缩到 board x=+26.0 形成 1.5×15 拨轮缺口（内角 R0.6）。
- 2×M2 Ø2.2 孔 board (±25.3,+16)；坐标文件 exports\car-edc-hw-v1_board_outline_v0.3b.dxf（case 坐标，含 HOLES / KEEPOUT_REF / DECK_REF 图层）。

### 8.3 置位表（可直接照摆）
- exports\car-edc-hw-v1_layout-v0.3b.csv：90 行 = 80 器件 + 10 结构行；列 Ref,Device,Side(F/B/E),Rot,Case_X,Case_Y,Board_X,Board_Y,**Board_Y_raw**,EDA_X,EDA_Y,Note。
- 坐标约定见 mech README-V3-case-to-board-map.md：oard_x = case_x−30、oard_y = case_y−20；EDA 画布 eda_x = board_x+27.5、eda_y = 17.5−board_y。
- 与 mech 板心原点表逐项核对 **误差 0.00 mm**（exports\car-edc-hw-v1_coord-check-v0.3b.md）。
- 预览：exports\car-edc-hw-v1_pcb-layout-v0.3b.png（壳 60×40 + 板 + 屏窗/开口/甲板/电池投影/keepout + 器件矩形）；叠图：exports\car-edc-hw-v1_pcb-v0.3b_overlay-mech.png。

### 8.4 需要你/结构确认的 5 件事
1. **拨轮编码器本体超尺寸**：SIQ-02FVS3 封装实测本体 **14.75×14.70 mm**，而 BOARD_A 要求沿 x 深度 ≤8.5 mm；本体最内点（case x≈46.6）与电池（x≤48）**干涉约 1.4 mm**。→ 需要实物 2D 包络 + 选：电池左移（中心 28→26.5）/ 改 BOARD_B（右缘内缩到 board x=+17）/ 换更小封装编码器。
2. **mech 的 3_board_fit_for_eda.dxf BOARD_A 图层画错了**（缺口在 case x≈26 应为 56、左边缘斜线、OPENINGS y 越界）；本版按 mech CSV/README 数字重建，DXF 待 mech 修。
3. **RGB 导光**：结构 V3 无导光孔，D3/D4/D5 目前放正面左边缘——要开孔还是要侧发光/导光柱？
4. **J2 电池座高度**：JST1.25 座体 5.33 mm 会越过板顶约 1.4 mm 并压电池上缘 → 建议改焊线盘或更矮座；请结构确认电池仓空间。
5. **J5 SWD pogo** 在背面左侧，后盖需留探针窗口；**J4 喇叭焊盘**已按 mech 建议从 (+14,−9) 改到 (+20,−3)（原位置在电池投影内）。

### 8.5 仍未做
- PCB 实体/布线/DRC/Gerber：headless 下 PCB 画布接口不落盘（见 §5），需 GUI 完成后导出；本版交付的是「板框 DXF + 置位 CSV + 预览图」。
- 不投板、不下单。

### 8.6 v0.3c 修订（2026-11-30 晚，编码器 2D 定案）

> datasheet 复核结论：SIQ-02FVS3 是**平贴拨盘**（拨盘轴垂直板面，z 向），总高 4.0 mm；不是竖轮。据此缺口板框作废。

1. **板框改普通 55×35 R2（无缺口）**：BOARD_A/BOARD_B 的拨轮缺口全部作废。文件 `exports\car-edc-hw-v1_board_outline_v0.3c.dxf`（层 BOARD/HOLES/KEEPOUT_REF/DECK_REF）。
2. **编码器尺寸（官方 datasheet）**：安装面积 **11.1×10 mm**、拨盘 **Ø14.5×2.0 mm**、封装总高 **4.0 mm**（焊盘面→盘顶）、盘中心相对封装原点 local **(0,+2.46)**；信号脚 **A/B=编码器、C=COM、S=按压（PUSH）**；6 个机械脚坐标见 `CHANGELOG-v0.3.md §12.1`。装板背面时盘体占板下 z 12.4…16.4（case），盘缘 x_min=case 48.5，与电池 x_max=**47** 留 **1.5 mm**（Lead 定稿：电池中心 case 28→**27**，投影 x7…47，v0.3c-final；这样本体 11.1/10 沿 x 的 0.6 mm 不确定性被吸收）。
3. **RGB D3/D4/D5** 移到甲板开口区（board x −24，y −9.5/−12/−14.5，正面朝上），开口处直接可见；若结构要导光柱按此坐标开 Ø2.5 孔。
4. **J2 电池接口**改**裸焊线盘**（1.5×1.5 mm ×2、间距 2.5 mm）；原理图 v0.3 仍用 JST 符号，换料留到 v0.4。
5. **J6/JP1/JP2（XH2.54 直插 7 mm 高）** 标 DNP/焊盘预留，v0.4 换 1.25 卧贴或贴片焊盘。
6. **J5 SWD pogo** 位置 board x −27.6…−22.0、y −6.6…+6.6，后盖需 5×Ø1.8 探针孔 + 1 mm 凹台。
7. 置位文件：`exports\car-edc-hw-v1_layout-v0.3c.csv`（90 行，误差 0.00 mm）、预览 `…_pcb-layout-v0.3c.png`、叠图 `…_pcb-v0.3c_overlay-mech.png`、对照 `…_coord-check-v0.3c.md`。
8. **电池/结构定稿（Lead m01700）**：电池中心 case 28→**27**（case x7…47 / board −23…+17，y5…35，z6.6…16.1），与盘缘 48.5 留 **1.5 mm**；J5 pogo 结构窗 case x2.4…8、**case y13.4…26.6**（5×Ø1.8 + 1mm 凹台）。
9. **待确认**：①盘体在板下是否需要让位（盘与电池投影 y 向是否叠加）；②侧壁槽按「盘厚 2 mm 那一层（z≈12.4…14.4）」开，请结构定 v3.1 槽尺寸；③mech DXF 的 BOARD 图层仍是旧缺口版，请以本合同 CSV/README 数字为准。

## 8.7 v0.3d 修订（2026-11-30，用户方案 A：拨轮装正面）

> 用户拍板：**拨轮装 PCB 正面、盘朝上（甲板面）**，转向改 **8°/格**；右壁槽 / 63mm 加宽 / 缺口板框全部作废。

1. **SW8 装正面**：side **F**、rot **180**，封装原点 board(21.45,−9.29)=case(51.45,10.71)；盘心 **case(51.45,8.25)**=board(21.45,−11.75)；盘缘 case x**44.20–58.70** / y**1.00–15.50**；盘顶 **z≈22.0**（本体 z18–20、盘 z20–22）。焊盘 A/S/C/B 距盘心 7.86–8.70mm > 7.25，**全部在盘投影外、可焊不被盘体挡**；6 机械脚在盘投影内（正常贴装，返修需拆盘）。
2. **SW10 刹车微动让位**：case(46,7) → **case(34,6)**；与 SW9 间隙 6.90mm、与 SW6 0.775mm、距板边 0.45mm、距盘缘 3.65mm；**与 SW7 本体 y 向重叠 0.05mm**，建议移到 case(34,5.9) 或由 mech 让 SW7。
3. **电池中心回 case 28**（投影 case x8–48 / y5–35；正面装盘在板上方 z20–22，与电池无冲突）；板框普通 **55×35 R2 无缺口**。
4. **待 mech v3.2-A 顶视图**：①盘缘 case x58.70 > 侧壁内面 58.5（**侵入 0.20mm**，可把盘心收到 ≤51.25 避开）；②盘缘 case y1.00 进入底条 y0–2.5 区（1.50mm），底条前壳 z20.5–22 与盘 z20–22 相撞 → 需底条避让/开槽，或盘心 y≥9.75；③键帽顶面标高（盘顶 z22 与轻触帽顶差 0.5–1.5mm）；④甲板在盘心处是否扩 Ø≥15.5 露盘缺口。
5. **固件注意**：SIQ-02FVS3 = **15 detent/圈（24°/格）**，无 8°/格 硬件档位；8°/格 = 每 detent 拆 3 步。
6. **产物（v0.3d）**：`exports\car-edc-hw-v1_layout-v0.3d.csv`（92 行、80 器件、与 mech 表 max error 0.00mm）、`…_board_outline_v0.3d.dxf`、`…_pcb-layout-v0.3d.png`、`…_pcb-v0.3d_overlay-mech.png`、`…_coord-check-v0.3d.md`；复现脚本 `hw\_probe\gen_layout03d.py`。
7. **按键功能定稿**（同步 `docs\pinmap.md` v0.3，网表未动）：V3 = PB10 油门(SW9)、PB14 刹车(SW10)、PA6/PA7 转向(SW8)、PB0 编码器按下(预留 aux)、PC13 点火(SW6)、PA8 模式(SW7)；验证板 = PC13 油门、PB0 刹车、PA8 模式、编码器转向。

## 8.8 v0.3e 置位定稿草案（2026-11-30，Lead m01890 收口）

> 在 §8.7 基础上做最后一次 0.2–1mm 级微调；**仍不布线、不投板**。

1. **SW8 盘心 → case(51.0, 8.7)** = board(21.0,−11.3)；side F、rot180、封装原点 board(21.0,−8.84)=case(51.0,11.16)。盘缘 **case x43.75–58.25 / y1.45–15.95**，离右壁内面 58.5 留 **0.25mm**；下沿进底条 y0–2.5 区 1.05mm → **结构开月牙让位（mech v3.2-A 出图）**。
2. **SW10 → case(34, 5.9)**（与 SW7 本体间隙 0.05mm，重叠消除）；电池中心 28、板框普通 55×35 R2 不变；键帽高度差归结构，PCB 不动。
3. 焊盘复核：A/S/C/B 在 board x 17.00/19.53/22.47/25.00、y −3.58，距盘心 7.86–8.70mm > 7.25 → 盘投影外可焊；6 机械脚在盘投影内（正常）。
4. 产物：`exports\car-edc-hw-v1_layout-v0.3e.csv`（92 行、与 mech 表 0.00mm）、`…_board_outline_v0.3e.dxf`、`…_pcb-layout-v0.3e.png`、`…_pcb-v0.3e_overlay-mech.png`、`…_coord-check-v0.3e.md`；复现 `hw\_probe\gen_layout03e.py`；变更记录见 `hw\car-edc-hw-v1\CHANGELOG-v0.3.md` §12.9。
## 8.9 v0.3f（V3 板最终置位候选，2026-11-30，Lead m01919）

> v0.3e 基础上三处收口：删 V1/V2 五键 DNP 件、轻触换 4.0mm 高、其余锁值。**不布线、不投板**。

1. **PCB 置位删除 5 件**：`SW2/SW3`（DNP 左右转键）、`SW12/SW13`（DNP 油门/刹车备用轻触）、`J3`（2.54 8P LCD 排针）。依据 mech v3.2-A：SW3 与刹车微动本体干涉、SW12/SW13 本体伸出甲板 y16.5、J3 在屏下。**原理图保留这些件（DNP）**，网表/ERC 不变；V1/V2 以后用独立板。
2. **SW6/SW7 轻触定 4.5mm 高（同封装，Lead m02004）**：`TS-1187A-B-I-B`（C2885114，5.1×5.1 P3.70，H4.5）→ 帽顶 z22.5，仅比盘顶 z22 高 0.5mm，基本齐平；**封装/坐标不变**，v0.4 只换料号 + 更新 BOM。原 TS-1187A-B-A-B（C318884，H5.1，帽顶 23.1）高 1.1mm。精确 4.0mm 的 6×6 P4.50 方案否决（换封装/结构孔不值得）。
3. **其余锁值**：电池中心 case 28、SW8 正面 rot180 盘心 case(51.0,8.7)、SW10 case(34,5.9)、板框普通 55×35 R2、J2 裸焊盘、J6/JP1/JP2 DNP/待改、RGB 甲板开口；mech v3.2-A 已确认**不需要月牙/缺口**（盘 z20–22 悬在甲板凸边 z18–19.5 上方 0.5mm，屏框留 0.55mm）。
4. **校验**：`exports\car-edc-hw-v1_layout-v0.3f.csv` **89 行 = 75 器件 + 14 结构行**（DNP 2：SW11/J6），与 mech 表 8 锚点 **0.00mm**；SW8 盘缘 case x43.75–58.25/y1.45–15.95（距右壁 0.25mm）、焊盘距盘心 7.86–8.70>7.25 可焊；SW10 与 SW7 间隙 0.05mm。
5. **产物**（`hw\car-edc-hw-v1\exports\`）：`car-edc-hw-v1_layout-v0.3f.csv`、`…_pcb-layout-v0.3f.png`、`…_pcb-v0.3f_overlay-mech.png`、`…_coord-check-v0.3f.md`、`…_board_outline_v0.3f.dxf`；复现 `hw\_probe\gen_layout03f.py`。变更记录见 `hw\car-edc-hw-v1\CHANGELOG-v0.3.md` §12.10。
6. **v0.4 待办**：轻触**已定 4.5 同封装**（只换料号/BOM）；其余：J2 裸焊盘符号、J6/JP1/JP2 改 1.25 卧贴、J5 pogo 定义、BOM 删五键件、原理图重导复核 29/29 + 0 error。

---

## §8.10 PCB 置位 v0.3g（mech v3.3b：拨轮左手 case18.25 / 微动 rot90 / 轻触重排）

**状态**：置位草案（不布线、不投板）。产物 `hw\car-edc-hw-v1\exports\*v0.3g*`，与 mech `v3_3b_case_coords_for_hw.csv` 8 锚点 **maxerr=0.0**。

1. **SW8 拨轮**：正面装、盘朝上、轴 z；盘心 case(18.25,8.7)、盘 Ø14.5、盘 z20..22、本体 11.1×10 z18..20、keepout r7.55。封装 **rot90**，原点 board(-9.29,-11.3)=case(20.71,8.7)；信号焊盘 A/S/C/B 在 case x25.97 / y4.70..12.70，机械脚在 case x15.45..23.81 / y3.30..14.10。
2. **SW10 刹车 / SW9 油门**：case(30,9) / case(50,9)，本体 rot90（5.8×12.8），长柄 +y 到 y14.9（z25.3..31.3 外凸）。
3. **SW6 点火 / SW7 模式**：case(36.5,12.5) / case(41.5,5.5)，TS-1187A-B-I-B（5.1×5.1，H4.5，帽顶 z22.5）。
4. **RGB D3/D4/D5**：case(33.8,4.5)/(33.8,6.3)/(33.8,8.1)，在 SW10/SW9 之间的空档，距盘 keepout 15.6mm，甲板开口内可见。
5. **J1/SW1 不变**（左壁）；删除件 SW2/SW3/SW12/SW13/J3 仍不置位；电池 28、普通 55×35 R2 板框不变。
6. **待确认**：① SW1 的 13mm 方向（库件 SS12D00G3 本体仅 8.8×3.8，只有「长边沿 y、内伸 3.8」可行；且需换 1A 型号）；② 微动 rot90 仅转焊盘排向（长柄为打印件，结构按 +y 建模）；③ 编码器焊盘距盘心 7.72mm，必然超出 mech 的本体 bbox，需按「焊盘在板内/keepout 外/不撞器件」口径确认。详见 CHANGELOG §12.11.3。

## §8.11 SW1 电源开关换型候选（2026-11-30，Lead m02152）

- 现开关 SS12D00G3（C50377147）额定 0.5A，不够 V3 峰值 0.6~1A；13×6 是结构开口而非本体（本体 8.8×3.8）。
- 两个候选（均 SPDT、3 脚信号、TH、长边沿 y、拨柄朝 −x 穿左壁）：
  - **A（推荐）C319013 `SS-12D10L3`，3A，本体 12.7×6.7×6.4，柄 3mm**；内伸到 case x 9.2，盘缘间隙 1.8mm；左壁开口 13×6 只需 z +0.5 → 13.0×6.5。
  - **B C2930976 `SK-12D02-G040`，1A，本体 8.6×4.7×8.5，柄 4mm**；内伸 case x 7.2，间隙 3.8mm；左壁开口要改小到 ≈9.5×5.2。
- 详细数据/等价变体/datasheet：`hw\car-edc-hw-v1\exports\car-edc-hw-v1_SW1-candidates-v0.3g.md`。
- 待 Lead 拍板后再同步：原理图 SW1 符号/封装、BOM、v0.3g CSV 的 SW1 行、coord-check 的「长边沿 y / 内伸 x≤? / 行程方向」。


## §8.12 v0.3g-rev3：SW1 低矮开关 + Q2 P-MOS（2a 方案）

- 背景：旧 SW1（SS12D00G3，0.5A）不够 V3 峰值 0.6～1A；1A+ 平放滑动开关全部 ≥ 6.4mm，而板上净空仅 2.5mm。改为“低矮 300mA 以下开关只走栅极 + P-MOS 承担 1A”。
- 实际选型：**SW1 = MSK12C02（C431540，H1.4mm，50mA/12V）**（Lead 原定 C92661 K3-1203S-E1 已停产，仓备选 C502335 K3-1208S-E1）；**Q2 = AO3401A（C15127）**；R20 = 100k（C25741）。
- 接法：VSYS → Q2 S；Q2 D → SYS；Q2 G → R20（上拉 VSYS）+ SW1 COM；SW1 throw → GND，另一 throw NC。推到 ON 时栅极拉低导通，OFF 时默认断开。旧 SW1 pin2(COM) 开路 bug 已修。
- 原理图：P8 → **P9（25606723c7e17201）**，82 件 / 265 线 / 193 标签；**ERC 326 warn，0 error**；PDF/PNG/网表/BOM 已重导。网表：SW1 pin2=GATE、pin1=GND、pin3=NC；Q2 G=GATE/S=VSYS/D=SYS。
- 置位（v0.3g-rev3，文件名仍为 v0.3g）：SW1 board(-25.58,-4.80) rot90 封装锚点 case(4.42,15.2)，本体 **case x2.50..8.08 / y11.14..19.20**；Q2 board(-24,8)=case(6,28)；R20 board(-21.5,10)=case(8.5,30)（均在屏模块投影外）。
- 左壁开口（暂定）**6.0×3.5 @ case y12.2..18.2 / z17.8..21.3**；拨柄中心 case(5.3,15.2)、行程 ~2.0mm；打印滑块帽 5×3×2.5、顶 z≤22。待 mech 按实物件复核。
- 产物：`car-edc-hw-v1_layout-v0.3g.csv`（97 行/77）、`_pcb-layout-v0.3g.png`、`_pcb-v0.3g_overlay-mech.png`、`_coord-check-v0.3g.md`、`_board_outline_v0.3g.dxf`；脚本 `build9c.js` / `gen_layout03g.py`。
- 仍不布线、不投板；待 Lead 确认 MSK12C02 替代与 mech 开口/帽实物尺寸后再锁定。
