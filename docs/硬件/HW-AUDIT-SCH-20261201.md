# car-edc-hw-v1（P13 原理图）硬件审计报告

- 审计对象：EasyEDA Pro 工程 `car-edc-hw-v1` / PCB `PCB1`(d35ae42e90f8c146) / 原理图单页 `P13`(260d00fb47e8bb63)
- 审计日期：2026-12-01 09:20–09:35（Asia/Shanghai）
- 审计方式：**只读**。全程只执行 `easyeda health/list/get/sch connectivity/sch check/sch drc/sch bridge-check/bom export/doc` 等只读命令，未做任何 save / import-changes / 器件移动 / 规则修改（见 §一 命令清单，可原样复跑）
- 结论规模：**Blocker 1 条、Warning 8 条、Note 17 条、待用户决策 6 条**
- 一句话结论：**P13 的电气连接本身是干净的**（60 网 / 260 连接 / 0 单 pin 网 / 0 分裂网 / 0 短路 / bridge-check 0 问题），但**转向输入这条功能链在 FORMAL 固件下没有任何硬件来源**（Blocker），另有 8 处会在下一版改板或首批装配时咬人的问题（Y1 负载电容、GAIN 跳线空挂、编码器无外部上拉、背光无恒流、充电超 USB-C 预算、Q2 缺料号、出图不规范、pinmap 文档与实现不符）。

---

## 结论表

> **快照说明**：全表基于 09:22 的 `sch-now.json`。审计收尾时 `hw-edit` 已开始在同一工程动手（3×10k 上拉 / `JP2.2`→GND / `U6.5` 打 NC），受影响条目是 **W-1、W-2、N-2、N-4 与 §十一**，预期量化变化与回归命令见 **§十六**。

| 编号 | 级别 | 位号 / 网络 | 问题（一句话） | 是否需动下一版 PCB |
|---|---|---|---|---|
| **B-1** | **Blocker** | U1.19/20 (PB1/PB2)、SW8、(缺 SW2/SW3) | FORMAL 固件把转向绑在 PB1/PB2（图上无网络无焊盘），同时 `BOARD_HAS_ENCODER 0` 关掉了唯一的转向输入编码器 → 转向功能 100% 不可用 | 是（加 2 个 DNP 焊盘）或改固件（不动板） |
| W-1 | Warning | SW8.A/B/S、U1.16/17/18、SW8.C | 编码器 A/B/S 三根线**只有 MCU 内部 40k 上拉**，无外部上拉/RC；`docs\pinmap.md` L38-40 明写"10k 上拉" | 是（加 3×10k + 3×100nF） |
| W-2 | Warning | JP2.2、U4.2 (GAIN) | `GAIN` 网只有 JP2.1+U4.2，**JP2.2 悬空** → 跳线形同虚设，增益固定（悬空=9dB），无法选 6/12/15dB | 是（JP2.2 接 3V3 或 GND） |
| W-3 | Warning | Y1、C15、C16 | 晶振 NX5032GA-25MHz 的 **CL=8pF**，却配 20pF 负载电容（应为 10pF） | 否，改 BOM（2 颗电容） |
| W-4 | Warning | R21、Q3、R16、FPC1.1 | 背光只有 **10Ω 直串、无恒流**；面板 LED 串并/Vf 无规格书 → 电流可能 0~25mA 漂移（不亮或过流） | 视实测结果（可能加恒流 SOT-23） |
| W-5 | Warning | R3、U2、D6、J1 | 充电 **500mA**（PROG 2.4k）+ 系统负载 60~250mA 会超出标准 USB-C 主机口 500mA 预算；无输入限流/电源路径管理 | 否，可改 R3 或固件限流 |
| W-6 | Warning | Q2 | Q2 的立创料号 `C15127` 填在 Manufacturer Part 列，**Supplier Part 为空** → BOM 不能直接下单；且 `ATTRMATCHCODE` 也报它 | 否，改 BOM 属性 |
| W-7 | Warning | 图签、U6 区 VSYS 旗（`edafd24f8beb1c81`）、C1/C2/C3/C4 | `sch check` 39 条里含 **1 条 error 级 out-of-sheet**（VSYS 网络旗落在图纸外）、12 处器件/导线侵入图签、图签 3 项未填、无分块框 | 否，改图纸 |
| W-8 | Warning | 文档 `docs\pinmap.md` v0.3 | 文档与实现不符：承诺的 SW2/SW3 转向焊盘不存在、ENC 说 10k 上拉实际没有、MAX 电源写"VBAT 直接接电池"实际接 VSYS、PA9/PA10 说"UART 测试点"实际 PA9 是 VBUS_DET、背光极性文字写反 | 否，改文档 |
| N-1 | Note | U3.1、U3.3、SYS | `SYS` 把 AP2112K 的 VIN 与 EN 并在一起：**合理**（EN 短接 VIN = 常使能） | 否 |
| N-2 | Note | U6.5 (ST)、U6.3 (CE#) | LM66100 的 ST 悬空可用；CE# 由 VBUS 100k/100k 分压得 2.5V，两种 VIH 判定下都安全（见 §四.3） | 否 |
| N-3 | Note | D6、VSYS、U2、U6 | VBUS 经 D6 直灌 VSYS 与 TP4056 充电路径**不冲突**：插 USB 时 U6 被 CE# 关断、D6 反向截止，VSYS=VBUS−0.35V≈4.6V | 否 |
| N-4 | Note | 全局 | 60 网全部 ≥2 pin，**单 pin 网 0**、**分裂网 0**（无 VSYS/VBAT、3V3/VCC、GND/AGND/PGND 并存）、无 VCC 命名、GND 唯一（72 脚）、`bridge-check` 0 问题 | 否 |
| N-5 | Note | R16、Q3、SW1 | **R16=1kΩ 正确**（100Ω 会把基极电流推到 26mA，超 MCU 单脚 25mA 绝对最大值）；背光极性 PNP 高边 + PB7 低有效，与固件一致 | 否 |
| N-6 | Note | SW6.2/4、SW7.2/4 | 4 脚轻触的 B/D 脚悬空；能工作，但建议 B 并 A、D 并 C（抗振/冗余） | 可选 |
| N-7 | Note | U1.14/15 (PA4/PA5)、U1.45/46 (PB8/PB9) | 文档声称的 I2C1/UART 预留焊盘都不存在，且两份文档互相矛盾（pinmap 写 PB8/PB9，hw-rev6 §3 写 PA4/PA5） | 可选（补测试点） |
| N-8 | Note | J2、BAT_RAW | 电池入口无防反接（2P 座无极性保护，反插会打 TP4056/U4）；靠装配纪律 | 可选 |
| N-9 | Note | U4.4 (SD_MODE#) | SD_MODE 硬接 3V3，未按 pinmap"预留 0Ω/焊盘可改 GPIO 控制"留位 | 可选 |
| N-10 | Note | J1、VBUS_5V | 无 USB ESD（USBLC6-2SC6）、无 VBUS TVS；项目文档里是有意省略（成本/体积） | 可选 |
| N-11 | Note | U1.9 (VDDA)、C5/C17 | VDDA 只靠 AP2112K PSRR + 1µF，无磁珠/LC 隔离；本板用内部 ADC 测电池 + 内部时钟，够用 | 可选 |
| N-12 | Note | FPC1.7、3V3 | FPC 座旁无局部储能（屏的瞬时电流），只有 3V3 网远处的 12 颗电容 | 可选 |
| N-13 | Note | U2.1 (TEMP) | TEMP 直接接地 = 禁用温度检测；903040 1000mAh @500mA=0.5C 可接受，但软包无 NTC 监控 | 可选 |
| N-14 | Note | VCAP 网络、R13、D6、Y1 | `VCAP` 网络有两个名字（`sch drc` ONENETNAME `$5N24`）；R13 的 Comment 填的是料号 `0402WGF1000TCE`、D6 写成 `SS14_C53058726`、Y1 的 Comment 为空 → BOM 可读性差 | 否 |
| N-15 | Note | SW7、`BTN_MODE` | 四个按键里**唯独模式键没有 100nF 消抖**（SW6/SW9/SW10 都有 C25/C23/C24），固件有软件消抖故功能可用 | 可选（补一颗 C） |
| N-16 | Note | U1.43 (PB7)、Q3 | `hw-rev6 §1` 写"上电默认 OFF"，但 `gpio.c:27` 在配置输出前就写 RESET（低）→ 实际**上电即点亮背光**，文档描述与实际相反 | 否 |
| N-17 | Note | D4、D5、R9、R10 | 绿/蓝 LED 用 330Ω，在 Vf≈3.0V 时只有 0.3~1.2mA，可能白天看不清（红 3.9mA 正常）；建议绿/蓝改 100Ω | 可选 |

> 每条正文见 §二~§十一；证据均可由 §一 的命令复跑；网络结论逐条可与 `E:\6_harness\car-edc\hw\_pilot\PM-BASELINE-SCH.json` 对齐（已交叉核对，见 §十一.3）。

---

## 一、审计范围、方法与证据链

### 1.1 环境与连通性（`easyeda health`）

daemon v1.22.0 @ 127.0.0.1:60832，connector v1.22.0，EasyEDA Pro 4.1.105；工程 `car-edc-hw-v1` 有 2 个文档：`PCB1`(d35ae42e90f8c146)、`P13`(260d00fb47e8bb63)。

### 1.2 复用的快照（未重跑，避免动工程）

| 文件 | 内容 |
|---|---|
| `E:\6_harness\_tools\easyeda-build\sch-now.json` | `sch connectivity --all-pages` 的 IR：schemaVersion 1.4，**81 器件 / 60 网 / 260 连接 / 37 issues**（issues 全部 code=`unconnected-pin`、severity=`warning`） |
| `E:\6_harness\_tools\easyeda-build\pilot-board.json` | PCB dump：81 器件 / **305 pad** / 0 routedLines / 2 层 |
| `E:\6_harness\_tools\easyeda-build\pilot-drc.json` | PCB DRC（布局问题，不在本报告范围） |
| `E:\6_harness\car-edc\hw\_pilot\PM-BASELINE-SCH.json` | Lead 落盘的网表基线（net→"位号.引脚(焊盘名)" 全表 + 37 未连接脚 + `single_pin_nets: []`） |

### 1.3 本次实际执行的只读命令

```
easyeda health
easyeda doc list --project car-edc-hw-v1
easyeda sch list --include-pins --page P13 --project car-edc-hw-v1      # 258KB，存 pins-raw.txt
easyeda bom export --type csv --enrich=false --project car-edc-hw-v1     # 产物 20261201-092204-schematic_bom-c755bc0c.csv
easyeda sch check --page P13 --project car-edc-hw-v1                     # 39 findings
easyeda sch drc --json                                                   # 325 findings（全 warn）
easyeda sch bridge-check                                                 # 0 problem
```

辅助脚本（只读旧快照，不连 daemon）：`chk11.py`（与 Lead 基线逐网比对）、`gen2.py`（生成附录 A/B/C 表）。

### 1.4 本报告对"任务描述"的三处更正

1. 任务里"260 pin vs 297 pad"的表述不成立：sch 侧 **297 个 footprint 信号脚**（81 器件，其中 J5 10 pad/5 号、SW8 10 pad/4 号+6 机械，故 pad 总数 305），PCB 侧 **305 pad**；**净网络差异 0**（§十一）。
2. 任务里 `Src\board.c` / `Inc\board.h` **在工程里不存在**；板级事实源是 `E:\6_harness\car-edc\f4_vcp_dash\Inc\board_config.h`（v3.0，175 行）+ `docs\pinmap.md` v0.3。
3. 任务里 `docs\fw-i2s-bringup.md` 存在；但 `docs\pinmap.md` 我按 `f4_vcp_dash\docs\pinmap.md` 找过不存在，真实路径是 `E:\6_harness\car-edc\docs\pinmap.md`（另有副本 `E:\6_harness\car-edc\交付\07-文档\pinmap.md`）。

## 二、检查 1：从 IR 重建 net→pins，查单 pin 网与分裂网

**现象**：60 个网络全部 ≥2 pin；没有出现同一功能被拆成两个网（分裂网），也没有出现两个本该分开的电源被短接。

**证据**（全部来自 `sch-now.json`，逐网见附录 A，原始文本 `E:\6_harness\car-edc\hw\_pilot\netlist.txt`）：

| 怀疑的分裂 | 实际 | 判定 |
|---|---|---|
| SYS vs VSYS | `SYS`(5 脚：C19.1, C20.1, Q2.3, U3.1, U3.3) 与 `VSYS`(10 脚：C21.1, C22.1, C28.1, C3.1, D6.1, Q2.2, R20.2, U4.7, U4.8, U6.6) 是**两个独立网**，只通过 Q2(D-S) 相连 | 无分裂，符合设计 |
| 3V3 vs VCC / VDD | 工程里**没有** VCC/VDD/VBAT 网名；MCU 的 VDD/VDDA/VBAT 全部直接挂 `3V3` | 无分裂；命名统一 |
| GND 变体 | 只有 `GND` 一个网，**72 脚**；没有 AGND/PGND/GNDA/EARTH/GND_DIG | 无分裂（单点地，靠 PCB 铺铜） |
| BAT_RAW vs B_MINUS | `BAT_RAW`(6 脚：C2.1, J2.1, R1.1, R13.1, U2.5, U6.1) 是电池正端；`B_MINUS`(4 脚：C26.2, J2.2, Q1.1, U5.6) 是**经保护管切换后的负端**，与 `GND` 分开 | 正确（负端保护拓扑） |
| VBUS_5V vs VBUS_DET | `VBUS_5V`(12 脚) 是电源；`VBUS_DET`(4 脚：C27.1, R17.2, R18.1, U1.30) 是 100k/100k 分压检测 | 正确，不是分裂 |
| PROT_* 四网 | `PROT_DOUT`(Q1.6,U5.1)、`PROT_COUT`(Q1.4,U5.3)、`PROT_VDD`(C26.1,R13.2,U5.5)、`PROT_VM`(R14.1,U5.2) 各自成立，无短路 | 正确 |
| 单 pin 网 | **0 个**（Lead 的 `PM-BASELINE-SCH.json` 里 `single_pin_nets: []` 与此一致） | 通过 |
| 悬空命名网 | 0 个（37 条 issue 全是**未连接引脚**，不是悬空网络） | 通过 |

**影响**：无。这一项是本工程的强项——网表干净、命名自洽。
**建议**：不需要改。唯一命名瑕疵是 `VCAP` 网络上有两个网络名（`sch drc` 的 `ONENETNAME`，primitive `$5N24`，net 名显示 `VCAP/VCAP`），电气无害，见 N-14。

---

## 三、检查 2：固件引脚映射逐条核对

### 3.1 逐条对照表

完整 22 行见 **附录 C**。结论：**21 项一致，1 项不一致（B-1）**。

### 3.2 B-1（Blocker）：转向输入在 FORMAL 固件下没有任何硬件来源

**现象**：把板子装好、烧 FORMAL 固件、开机——拨动 SIQ-02FVS3 编码器，转向灯不会亮，因为固件既没有启用编码器，也没有任何按键接到 PB1/PB2。

**证据**（三条互相独立，缺一不可）：

1. `E:\6_harness\car-edc\f4_vcp_dash\Inc\board_config.h:42`
   ```c
   #define BOARD_HAS_ENCODER     0      /* EC11 DNP，不读编码器 */
   ```
   同一文件 `:64-69`：
   ```c
   #define BTN_TURN_L_PIN        GPIO_PIN_2   /* PB2 */
   #define BTN_TURN_R_PIN        GPIO_PIN_1   /* PB1 */
   ```
   `:141-144` keymap 的 FORMAL 分支也把转向映射到 PB1/PB2；`Src\input_buttons.c` 的 `InputButtons_Init()` 会把 TURN_L/TURN_R 一并初始化为输入（`GPIO_PULLUP`）。
2. 原理图侧：`PB1 = U1.19`、`PB2 = U1.20` 在网表里**没有任何连接**（附录 B 中 `U1.19 (PB1)`、`U1.20 (PB2)` 两行），`sch check` 把它们列为 floating-pin；PCB 侧 `pilot-board.json` 的 U1 有 9 个无网络 pad，与这 9 个悬空脚一一对应 —— 也就是说**连一个 DNP 焊盘都没留**。
3. `E:\6_harness\car-edc\docs\pinmap.md:38-42`（固件/硬件"唯一事实源"）明确承诺：
   > "左/右转轻触 SW2（PB2）/SW3（PB1）保留焊盘但 V3 DNP"

   但 BOM 39 行与原理图 81 器件里**没有 SW2、SW3、SW11、SW12、SW13 任何位号**。

**影响**：这是"板子按设计不能用"级别的功能缺失——转向是车机面板的主功能之一。不是概率问题：FORMAL 构建下 `BOARD_HAS_ENCODER=0`，`encoder.c` 的初始化不会被调用，PB1/PB2 也没有任何东西可读，**转向 100% 不可用**。
**建议**（三选一，见 §十二 D-1）：
- 方案 A（改版才做，推荐随下一版一起）：在 PB1/PB2 各加 1 个 TS-1187A DNP 轻触 + 100nF 到地，兑现 pinmap 承诺；
- 方案 B（不动板，立刻可用）：FORMAL 打开 `BOARD_HAS_ENCODER 1`，转向改由编码器（PA6/PA7）产生；需同步核对 `ENC_DIR_SIGN (-1)` 与 20ms 消抖；
- 方案 C：产品定义改为"转向只由编码器" —— 那就必须删掉 pinmap 里 SW2/SW3 的承诺（属 W-8 的文档问题）。

### 3.3 W-8：pinmap v0.3 与实现不符（5 处）

| # | 文档说法 | 实际 | 判定 |
|---|---|---|---|
| 1 | L42 "SW2(PB2)/SW3(PB1) 保留焊盘 DNP" | 图上无位号、无焊盘 | 不符（并触发 B-1） |
| 2 | L38-39 "ENC_A/ENC_B … 10k 上拉" | 三根线只有 MCU 内部 40k 上拉 | 不符（W-1） |
| 3 | L74 "MAX 电源 VBAT 直接接电池（3.0~4.2V）" | U4 VDD 接 **VSYS**（4.6V 插 USB / 3.7V 电池） | 不符（实现更好，文档要改） |
| 4 | L103 "UART1 PA9/PA10 测试点" | PA9 = VBUS_DET（分压占用），PA10 悬空，**无测试点** | 不符 |
| 5 | L104 "I2C1 PB8/PB9 预留" 与 hw-rev6 §3 "I2C1 PA4/PA5 预留" | 四个脚全悬空、无焊盘；两份文档互相矛盾 | 不符（N-7） |

**影响**：文档是后续固件/硬件改版的唯一事实源，5 处不符会让下一个人按文档改错板。
**建议**：以本报告附录 A/C 为准修订 pinmap v0.3 → v0.4；背光极性那条（`项目分析-20261130.md:144` 记录 pinmap 写"默认高=亮"）也一并改成"PB7 低=亮"。

---

## 四、检查 3：电源域

### 4.1 实际拓扑（据附录 A 网表重画）

```
 USB-C VBUS ──┬── VBUS_5V ──┬── D6(SS14, A=VBUS/C=VSYS) ──┐
              │             ├── U2.VCC(4)  U2.CE(8)       │
              │             ├── R4(1k)→D1(红,CHRG#)       ├── VSYS ──┬── Q2.S
              │             ├── R5(1k)→D2(绿,STDBY#)      │          ├── U4.VDD(7,8)
              │             ├── R15(100k)/R19(100k)→U6.CE#│          ├── C3 100uF/C28 10uF/C21 1uF/C22 100nF
              │             └── R17(100k)/R18(100k)→PA9(VBUS_DET)     └── R20(100k 上拉, Q2.G)
              └── CC1/CC2 ── R11/R12 5.1k ── GND
 BAT+ (J2.1) ── BAT_RAW ──┬── U2.BAT(5)
                          ├── R1(100k)→BAT_SENSE→R2(100k)→GND  (C6 100nF)
                          ├── R13(100Ω)→U5.VDD  (C26 100nF)
                          └── U6.VIN(1) ──[CE# 低有效]── U6.VOUT(6) = VSYS
 BAT- (J2.2) ── B_MINUS ──┬── U5.VSS(6)
                          └── Q1.S1(1) ─[Q1 双 NMOS 共漏 PROT_D]─ Q1.S2(3) ── GND
                                  G1←U5.DOUT   G2←U5.COUT   U5.VM←R14(2k)→GND
 VSYS ── SW1(1↔2) ── GATE ── Q2.G ;  Q2.D ── SYS ──┬── U3.VIN(1) / U3.EN(3)
                                                   └── C19 1uF / C20 100nF
 U3.VOUT ── 3V3 ──(12 颗电容 + U1 的 VDD/VBAT/VDDA + 屏 + LED 共阳 + Q3.E + J5.1 + JP1.1)
```

### 4.2 充电 IC U2（TP4056，ESOP-8-EP，C382139）

- `PROG_2K4`：R3=2.4kΩ → **I_chg = 1200/2400 = 500mA**（TP4056 公式 I=1200/Rprog，验证过 2.4k→500mA）。
- `TEMP`(1)→GND = 禁用温度检测（N-13）；`CE`(8)→VBUS_5V = USB 在就充电（无软启停）；`EP`(9)→GND ✓（ESOP-8 必须焊盘散热）。
- `CHRG#`(7)→D1(红)，`STDBY#`(6)→D2(绿)，各串 1kΩ（R4/R5）。开漏低有效 + LED 共阳接 VBUS → 亮时 (5−2.0−0.4)/1k ≈ **1.3mA**，偏暗但可见。
- **W-5（充电预算）**：USB-C 只挂 5.1k Rd（R11/R12），标准主机口按 "default USB power" 只保证 **500mA**。板上充电 500mA + 系统负载（MCU 96MHz ≈30mA、屏 20~80mA、LED 3×1mA、功放峰值 300~600mA 峰值）→ **插 USB 同时开背光/放音会拉爆 500mA 预算**，表现为 VBUS 掉压、充电断续、屏闪。
  **建议**：R3 改 3kΩ（400mA）或 4kΩ（300mA）；或固件检测到 VBUS（PA9）时把背光限到 50% 并禁止功放满功率。改电阻不用改板（0402 同封装）。

### 4.3 保护 IC U6（LM66100 理想二极管）+ U5/Q1（DW01A + FS8205A）

- **U6** 是 **LM66100**（不是二极管）：VIN=BAT_RAW、VOUT=VSYS、`CE#`(3) 由 VBUS 经 R15/R19 各 100k 分压得 **2.5V**。LM66100 是"理想二极管 + 输入优先级"器件，CE# 高电平关断、低电平使能。插 USB 时 CE#=2.5V，若 VIH<2.5V 则 U6 关断，VSYS 由 D6 供给；即便 VIH>2.5V（U6 仍导通），D6 也会被 4.6V>4.2V 反偏 → **两条路都安全，不会出现电池与 USB 对打**（N-2/N-3）。
  - **无法确认**：LM66100 数据手册的 `CE#` VIH 具体数值（本会话没抓到 datasheet 表）。但这不影响结论：两种判定下都没有直流通路冲突。
- **U5 DW01A + Q1 FS8205A**：负端保护。`PROT_VDD`=R13(100Ω)+C26(100nF) 取自 BAT_RAW ✓；`PROT_VM`=R14(2k) 到 GND ✓（DW01A 标准接法）；`PROT_DOUT`→Q1.G1（放电管）、`PROT_COUT`→Q1.G2（充电管），Q1 共漏 `PROT_D` ✓。过放 2.4V / 过充 4.3V / 过流由 DW01A 内部定值。
- **N-8**：电池入口无防反接。J2 是 WT125AL 1.25mm 2P（有方向但线序可能接反）。反接时 `BAT_RAW=−3.7V`、`B_MINUS=+3.7V` → TP4056 的 BAT 脚、DW01A 全部反偏，大概率损坏。**建议**：装配规范里写明"红线=1、黑线=2"，或在 BAT_RAW 串一颗 P-MOS 防反（改版再加）。

### 4.4 LDO U3（AP2112K-3.3，SOT-25，C51118）

- `VIN`=SYS、`EN`=SYS、`VOUT`=3V3、`NC`(4) 悬空 —— **N-1：SYS 把 VIN 与 EN 并在一个网是合理的**，AP2112K 的 EN 高使能（VIH≈1.5V），接 VIN 等于"上电即开"，不需要软启动控制；若要"软关机"就得把 EN 单独拉到 MCU（本设计不需要，SW1 已做机械总开关）。
- 压差：SYS 最低 3.5V（电池 3.5V 时）− 3.3V = 0.2V < AP2112K 的 250mV@600mA dropout → **电池低于 ~3.55V 时 3V3 会跌出稳压**，但那时 DW01A 也快到 2.4V 截止了；实际负载 ~100mA 时 dropout 仅 ~60mV，够用。Note 级，不单列。
- 输出电容 C4=10µF（≥1µF 要求 ✓）+ 8×100nF + 3×1µF，输入 C19=1µF/C20=100nF ✓。

### 4.5 电源开关 Q2（AO3401A）+ SW1

- `GATE`(Q2.G/R20.1/SW1.2)，R20=100k 上拉到 VSYS；SW1 1/4=GND。合上 SW1 → Vgs=−VSYS → 导通；断开 → R20 拉回 VSYS → 关断 ✓。
- Vgs 最坏 −4.6V（插 USB），AO3401A 的 Vgs 额定 ±12V ✓；Rds(on)@4.5V ≈ 60mΩ，1A 时压降 60mV ✓。
- SW1 是 MSK12C02（C431540），额定 1A —— 系统峰值（功放 600mA + 屏 80mA + MCU 30mA）接近但未超；N 级。
- 软启动：合闸瞬间只给 C19/C20（1.1µF）充电，C3(100µF) 在开关之前的 VSYS 侧已充电 → **无浪涌问题** ✓。

### 4.6 BAT_SENSE 与 VBUS_DET 分压

- `BAT_SENSE`：R1=100k/R2=100k + C6=100nF → 4.2V 时 2.10V，落在 PA3(ADC1_IN3) 量程内 ✓；分压电流 21µA ✓；C6 与 200k 源阻抗构成 τ=20ms，对电池电压这种慢变量足够 ✓。
- `VBUS_DET`：R17/R18 100k/100k + C27 100nF → 2.5V ✓；PA9 不是 5V 容忍脚，2.5V 安全 ✓。**注意**：PA9 被占用，所以 pinmap 的"UART1 PA9 测试点"不成立（W-8 #4）。

---

## 五、检查 4：音频通路（U4 = MAX98357AETE+T，TQFN-16-EP，C910544）

**现象**：音频链路完整、极性正确、无 BTL 短路风险；两个可改点（GAIN 跳线空挂、SD_MODE 无预留）。

**证据**（附录 A + `pins.txt`）：
- `I2S_BCLK`：U1.26(PB13) — U4.16(BCLK) ✓；`I2S_LRCK`：U1.25(PB12) — U4.14(LRCLK) ✓；`I2S_DIN`：U1.28(PB15) — U4.1(DIN) ✓ —— 三根与 `docs\pinmap.md:69-71`、`docs\fw-i2s-bringup.md` 完全一致。
- `SPK_P`：U4.9(OUTP) — J4.1；`SPK_N`：U4.10(OUTN) — J4.2 ✓ 差分直出，**两端都没有接地**（BTL 合规）；J4.3/4 = 机械脚悬空 ✓。
- 电源：U4.7/U4.8(VDD) → `VSYS`，去耦 C21(1µF)+C22(100nF) 就在 VSYS 网上，另有 C28(10µF)/C3(100µF) 共享 ✓。**MAX98357A 的 VDD 上限 5.5V，VSYS 最坏 4.6V ✓**；3.7V 电池时输出约 1.4W/8Ω，够 Ø15 喇叭。
- `U4.4 = SD_MODE#` → `3V3`（高=左声道使能）。`fw-i2s-bringup.md` 的判据"3.3V 直连=左声道（本固件 L/R 同值仍响）" ✓ —— 功能上没问题。
- `U4.2 = GAIN_SLOT` → `GAIN` → JP2.1；**JP2.2 悬空**（附录 B）。`fw-i2s-bringup.md` 写"GAIN 悬空 = 9dB（上电锁存）" → **现在实际就是 9dB 固定**，跳线毫无作用。
- `U4.17 = EP` → GND ✓（Lead 已核实，网表一致）。

**W-2（GAIN 跳线无效）**：
- 现象：JP2 两个焊盘只有一端接网络，短接/断开对电路没有任何影响。
- 影响：`pinmap.md:73` 承诺"3/6/9/12/15dB 可跳线"，实际无法选择；若后续想把增益降到 6dB（pinmap 建议 6~9dB）只能割线飞线。
- 建议：JP2.2 接到 **3V3**（或 GND，取决于 MAX98357A 的 GAIN 真值表——**无法确认**：本会话未抓到该表，只知道"悬空=9dB"）。
- 无 J 级风险：现在 9dB 本身可用。

**N-9（SD_MODE# 无预留）**：`pinmap.md:71` 说"预留 0Ω/焊盘可改 GPIO 控制"，实际是 3V3 直连。想改成 MCU 控制的静音/声道切换就得改版。

**其他**：无 MCLK（MAX98357A 内部 PLL，不需要）；无输出磁珠/RC（BTL 不需要）；无喇叭保护（可接受）。

## 六、检查 5：MCU 最小系统（U1 = STM32F411CEU6，UFQFPN-48-EP，C60420）

**现象**：最小系统六件套（NRST / BOOT0 / HSE / VCAP / 电源脚 / SWD）全部到位，符号引脚序与官方 LQFP48 定义逐脚一致；只有晶振负载电容配错（W-3）。

**证据**：

| 项 | 网表 | 判定 |
|---|---|---|
| NRST | `NRST`：U1.7 — C7 100nF — R6 10k→3V3 — J5.4 | ✓ 标准（上拉 + 100nF + 外部复位） |
| BOOT0 | `BOOT0`：U1.44 — R7 10k→GND，JP1.1→3V3；JP1.2 是 BOOT0 | ✓ 默认 flash 启动；短 JP1 进 DFU |
| HSE | `OSC_IN`：U1.5 — Y1.1 — C15 20pF；`OSC_OUT`：U1.6 — Y1.2 — C16 20pF | 频率 25MHz 与固件一致；**负载电容错 → W-3** |
| LSE | PC14(3)/PC15(4) 悬空，无 32.768k 晶振 | ✓ 与固件一致（不用 RTC 外部晶振） |
| VCAP | `VCAP`(U1.22) — C8 4.7µF | ✓ 在 ST 要求 2.2~4.7µF 内 |
| VDD/VBAT/VDDA | U1.24/36/48(VDD)、U1.1(VBAT)、U1.9(VDDA) 全接 `3V3` | ✓ 3.3V 单电源 |
| VSS/EP | U1.8(VSSA)/23/35/47(VSS)/49(EP) 全接 `GND` | ✓ |
| SWD | `SWDIO`(U1.34,PA13)—J5.2；`SWCLK`(U1.37,PA14)—J5.3 | ✓ 与 pinmap §6 五针定义一致 |
| 时钟树 | `main.c:140` HSE 25MHz → PLLM 25 / PLLN 192 / PLLP 2 → **96MHz**，PLLQ 4 → USB 48MHz；`stm32f4xx_hal_conf.h:99` HSE_VALUE=25000000 | ✓ 与 Y1=25MHz 匹配 |

**去耦核对（按引脚号）**：`3V3` 网上有 **12 颗**储能/去耦 —— C4 10µF、C5 1µF、C9 100nF、C10 100nF、C11 100nF、C12 100nF、C13 100nF、C14 100nF、C17 1µF、C18 100nF、C29 1µF、C30 100nF（8×100nF + 3×1µF + 1×10µF）。
- 需要去耦的电源脚共 5 个：**U1.1(VBAT)、U1.9(VDDA)、U1.24(VDD)、U1.36(VDD)、U1.48(VDD)**。100nF 数量 8 ≥ 5 ✓ 数量够。
- **无法确认**：哪颗 100nF 具体贴在哪个脚旁 —— 网表不编码物理位置，这一项只能在 PCB 层核对（本审计只到原理图）。**结论按"数量满足、就近性待 PCB 复核"记录**。

**W-3（Y1 负载电容）**：
- 现象：C15/C16 = **20pF**，晶振 NX5032GA-25.000M-STD-CSK-4 的规格是 **CL = 8pF**。
- 证据：立创商品页 item.szlcsc.com/116337、Marutsu 1533971、Avaq、Kynix 四家均写 `Load Capacitance 8pF`（±20ppm、±30ppm、ESR 50Ω、基频 25MHz）；BOM 行 `Y1,NX5032GA-25MHZ-STD-CSK-4,C495349`。
- 计算：正确值 C = 2×(CL − Cstray) ≈ 2×(8 − 3) = **10pF**；现值 20pF/20pF → 实际负载 ≈ 20·20/(20+20) + 3 = **13pF**，比规格多 5pF。
- 影响：频偏约 +50~100ppm（对 USB FS 的 ±2500ppm 和 UART 都无害，I2S 由 MCU 分频也不敏感），真正的风险是**起振负阻裕量下降**（低温/批次差异时可能不起振 → 板子死在 HSE 上，`main.c` 若用 HSE 就会卡在 `Error_Handler`）。
- 建议：C15/C16 换 **10pF C0G 0402**（只改 BOM，不必改板）；或干脆换 CL=12pF 的晶振再配 18pF。**这是下一版 BOM 必改项，不阻塞打样。**

---

## 七、检查 6：人机接口（编码器 / 按键 / LED）

### 7.1 W-1（编码器无外部上拉）

- 现象：`ENC_A`(SW8.A — U1.16)、`ENC_B`(SW8.B — U1.17)、`ENC_SW`(SW8.S — U1.18) 三个网各只有 **2 个引脚**，没有任何上拉电阻、没有 RC。
- 证据：附录 A 中 `ENC_A`/`ENC_B`/`ENC_SW` 三行（各仅 2 个成员：`SW8.A,U1.16` / `SW8.B,U1.17` / `SW8.S,U1.18`）；`SW8.C → GND` ✓（公共端接地，A/B/S 靠上拉出高）；`pins.txt` 里 SW8 引脚名 A/B/C/S/EH。
- 固件侧：`Src\encoder.c:37-41` 明确 `GPIO_MODE_AF_PP` + **`GPIO_PULLUP`**（内部上拉，F4 典型 30~50kΩ，规格 40k 级）。
- 文档侧：`docs\pinmap.md:38-39` 两处都写 **"10k 上拉"**。
- 影响：内部 40k + 面板排线电容（几十~上百 pF）→ 边沿 τ 可达数 µs，机械编码器触点抖动（典型 1~5ms）+ 高阻节点 → **可能多计/漏计/反向误判**；ENC_SW（PB0）同样只有内部上拉，与 PB10/PB14 那三个有 100nF 的键相比明显单薄。
- 建议（下一版）：ENC_A/ENC_B 各加 **10k 上拉到 3V3 + 100nF 到 GND**（RC ≈ 1ms，配固件 20ms 消抖绰绰有余）；ENC_SW 同样加 10k + 100nF（与 C23/C24/C25 对齐）。
- 不改板也能跑：内部上拉可用，属"能用但脆"。

### 7.2 按键 SW6 / SW7 / SW9 / SW10

| 位号 | 器件 | 接法 | 消抖电容 | 判定 |
|---|---|---|---|---|
| SW6 | TS-1187A-B-A-B（C318884） | 1=A→`BTN_START`(U1.2/PC13)、3=C→GND、2=B/4=D 悬空 | **C25 100nF** | ✓（B/D 悬空见 N-6） |
| SW7 | 同上 | 1=A→`BTN_MODE`(U1.29/PA8)、3=C→GND、2/4 悬空 | **无** | ⚠ **N-15：唯独模式键没有 100nF** |
| SW9 | HX DM1-3P（C25168851） | 1=GND、2=信号→`BTN_THROTTLE`(U1.21/PB10)、3=NC 悬空 | **C23 100nF** | ✓ |
| SW10 | 同上 | 1=GND、2=信号→`BTN_BRAKE`(U1.27/PB14)、3=NC 悬空 | **C24 100nF** | ✓ |

- 上拉全部依赖 MCU 内部（`input_buttons.c` 的 `BOARD_BTN_PULL = GPIO_PULLUP`）→ 与 pinmap 一致（pinmap 没承诺外部上拉），可用。
- **N-15（新发现）**：`BTN_MODE` 网只有 SW7.1 + U1.29 两个引脚，**缺 100nF**（其余三个键都有）。固件有软件消抖（`InputButtons` 稳定态判定），功能不受影响，但四个键不一致，下一版顺手补一颗 C 位。
- **N-6**：4 脚轻触的 B/D 悬空。TS-1187A 内部 1-2、3-4 短接，只用 A/C 也能导通；建议 B 并 A、D 并 C（抗振、防单点虚焊）。
- SW1（MSK12C02）已在 §4.5；`SW1.3` 悬空是空 throw，正常。

### 7.3 LED（D3/D4/D5 + R8/R9/R10）

- 接法：**共阳** —— D3.1(A)→`3V3`、D3.2(K)→`LEDR_K`→R8 330Ω→`LED_R`(U1.10/PA0)；D4 同构到 PA1；D5 同构到 PA2。极性 4 颗全对（D1/D2 双色灯同样 A→信号、K→信号，方向正确）。
- 固件 `gpio.c:25` 初始化时写 SET（高=灭），即**低有效** ✓ 与共阳一致。
- 电流（按 Vf 估算，(3.3−Vf)/330）：红 Vf≈2.0V → **3.9mA**（可见）；绿/蓝 Vf≈2.9~3.2V → **0.3~1.2mA**。
  - **无法确认**：KT-0805G / KT-0603B 的实际 Vf（本会话未取到这两颗的 datasheet）。若确为 3.0V 以上，绿/蓝会明显偏暗甚至白天看不见。
  - **建议**：绿/蓝的限流电阻改 100Ω（Vf=3.0V 时 3mA），红保持 330Ω；下一版一并改。→ **N-17**（能亮，只是暗）。

---

## 八、检查 7：FPC1 定义与背光（R16 / Q3 / R21）

### 8.1 FPC1 引脚定义 —— 与 HDK 规范 1:1

| FPC1 脚 | 网络 | 落点 | hw-rev6 §1 规范 | 判定 |
|---|---|---|---|---|
| 1 | `LCD_LEDP` | R21 10Ω ← Q3.C | 1=LEDA | ✓ |
| 2 | `GND` | 地 | 2=GND(LEDK) | ✓ |
| 3 | `LCD_RST` | U1.42(PB6) + C31 100nF | 3=RST | ✓ |
| 4 | `LCD_DC` | U1.40(PB4) | 4=DC | ✓ |
| 5 | `LCD_MOSI` | U1.41(PB5) | 5=SDA(MOSI) | ✓ |
| 6 | `LCD_SCK` | U1.39(PB3) | 6=SCL(SCK) | ✓ |
| 7 | `3V3` | 3V3 | 7=3V3 | ✓ |
| 8 | `LCD_CS` | U1.38(PA15) | 8=CS | ✓ |
| 9 / 10 | `GND` | 地 | 9/10=机械 GND | ✓ |

PCB 上 FPC1 也是 **10 pad**（8 信号 + 2 机械），与符号 1:1（§十一）。座子型号 HC-FPC-0.5-8P-FH20（0.5mm/8P/卧式）与"8P + 2 机械脚"一致 ✓。
**N-12**：FPC 座旁没有局部储能电容（屏的 3V3 只靠远处 12 颗电容），下一版建议在 FPC1.7 旁加 1µF + 100nF。

### 8.2 背光电路与 R16 = 1kΩ（回答"R16 阻值"疑点）

- 拓扑：`3V3 — Q3.E(PNP,SS8550H,C388536) — Q3.C — LCD_LEDA — R21 10Ω — LCD_LEDP — FPC1.1(LEDA)`；`Q3.B — LCD_BSW — R16 1kΩ — LCD_PWR(U1.43/PB7)`。
- **R16 = 1kΩ（BOM 实证，不是 100Ω）**：基极电流 = (3.3 − 0.7)/1k = **2.6mA**。
  - **若按早期 BOM 的 100Ω**：(3.3−0.7)/100 = 26mA，**超过 STM32 单脚 25mA 绝对最大额定**，还会让 PB7 长期贴着极限跑。
  - **结论：R16=1k 是正确的，不要改成 100Ω。** 2.6mA × hFE(≥100) → 可驱动 100mA 级负载，SS8550 在 20~40mA 下 Vce(sat) ≈ 0.1~0.2V，饱和充分。
- **背光极性正确（回答"背光极性"疑点）**：PNP 高边 + PB7 低 = 开灯。固件 `lcd_core.c:81-82` 的 `lcd_io_bl(io, 0)` 与 `invert=0` 正是"低=亮" ✓ 一致，**不会出现"开机黑屏"**。
  - 文档错在 `docs\pinmap.md`（`项目分析-20261130.md:144` 记录 pinmap 写"默认高=亮"）→ 归入 W-8。
- **N-16（新发现，文档错）**：`hw-rev6 §1` 写"PB7 拉低=开灯（上电默认 OFF）"，但 `Src\gpio.c:27` 在配置成输出**之前**就把 `LCD_PWR` 写成 `GPIO_PIN_RESET`，随后配成推挽输出 → **上电复位后几百 µs 内背光就亮了**，只有固件主动关才灭。实际表现是"上电瞬间亮屏"，不影响功能，但文档描述与实际相反。

### 8.3 W-4（背光无恒流，R21=10Ω 的电流不可控）

- 现象：背光 LED 串只有一颗 **10Ω 0603**（QR0603J10R0P05Z，0.1W）限流，没有任何恒流源/反馈。
- 证据：网表 `LCD_LEDA`(Q3.3, R21.1) — R21 — `LCD_LEDP`(FPC1.1, R21.2)；BOM 行 `R21,10Ω,QR0603J10R0P05Z,C176153`。hw-rev6 §1 **没有**给出面板 LED 的串并数与正向压降。
- 电流算式：I = (3.3 − Vf_串 − Vce − I·10Ω) / 10Ω。取 Vce≈0.15V：
  - Vf_串=3.0V → **15mA**（正常亮度）；
  - Vf_串=2.9V → **25mA**（偏高）；
  - Vf_串=3.2V → **<0**（根本不亮）；
  - 若面板是 2 串（Vf≈6V）→ **完全不亮**。
- 影响：亮度完全由 LED 批次 Vf 决定，且温度升高 Vf 下降 → 电流上升（正反馈），长期有光衰/过流风险；也无法做 PWM 调光之外的电流校准。
- **无法确认**：面板 LED 的串并数与 Vf（无规格书、无实物测量）。**R21 是否合适必须实测**：给 PB7 拉低、串万用表量背光电流（目标 15~20mA）。
- 建议：实测若电流 >25mA 或 <10mA，下一版改 R21（10Ω→22Ω/4.7Ω）；若要稳定亮度，改用 SOT-23 恒流（如 BCR402U 类，20mA 定值），占位与 R21 同区。

---

## 九、检查 8：`sch check` / `sch drc` / `sch bridge-check` 逐条

### 9.1 `easyeda sch check --page P13`（39 findings，passed=false）

| 类别 | 条数 | 明细 | 处理 |
|---|---|---|---|
| `floating-pin` | **37** | 附录 B 全表（15 组：J1×2、JP2×1、U1×9、U3×1、U5×1、U6×2、U4×4、SW8×6、SW9×1、SW10×1、SW1×1、SW6×2、SW7×2、J2×2、J4×2） | 仅 JP2.2 是真缺陷（W-2）；PB1/PB2 归 B-1；其余正常 |
| `titleblock-overlap` | **12** | 器件 **C1、C2、C3、C4、U6** 压图签（U6 重叠 61×3.5，其余 21×3 / 11×3）；导线 `e7878af9352caa21`(975,189→975,205)、`55cbbe675af65f9c`(945,189→945,205) 穿图签；C1/C2/C3/C4/U6 的 Name 文字压 y=190 表格线 | W-7，挪器件即可 |
| `out-of-sheet` | **1（level=error，全局唯一 error）** | 导线 **`edafd24f8beb1c81`** 线段 (1145,225)→(1161,225) 超出图纸可用区。这根线挂的就是 **U6 旁边的 `VSYS` 网络旗** | W-7 |
| `missing-deliverable` | 2 | 图签缺 `Name`(图纸标题)/`Drawed`(设计者)/`Description`(图纸说明) 3 项；缺分块框（hw-rev6 §3 要求 8 块） | W-7 |

同时 `geomNetMismatches=0`、`multiNetWires=0`、`wireCrossings=0`、`wireOverPins=0`、`danglingWires=0`、`duplicateNetMarkers=0`、`polarityConventionOutliers=0` —— **几何与网络标号层面完全干净**，39 条里没有一条电气错误。

### 9.2 `easyeda sch drc --json`（ok=true，325 findings，**0 error / 325 warn**）

| code | 条数 | 含义 | 定位 |
|---|---|---|---|
| `NETOBJECTONGRID` | 320 | 网络标号/旗子不在 0.1" 栅格 | 纯出图规范，不改电气 |
| `CHECKFLOATPIN` | 2 | 把 37 个悬空脚分两组报 | = §9.1 的 37 条 |
| `ONENETNAME` | 1 | 同一网络有两个名字：net `VCAP/VCAP`，primitive `$5N24` | N-14，无害 |
| `OBJECTOUTSIDESHEET` | 1 | primitive **`edafd24f8beb1c81`**（VSYS 旗）在图纸外 | = §9.1 的 out-of-sheet |
| `ATTRMATCHCODE` | 1 | Q2 `$5I65`、D6 `$5I100`、R13 `$5I114` 的立创料号属性与库不一致 | 与 W-6/N-14 同源 |

`sch drc --help` 明确：drc 只给聚合计数，逐项定位要用 `sch check`；exit code 仅在 fatal>0 时非零（本次 0，故为 0）。

### 9.3 `easyeda sch bridge-check`（0 problem）

`0 problem tree / 0 bridge / 0 orphan / 0 orphan-flag`，260 根 wire tree 全部干净 —— **没有共线短路、没有孤儿桩、没有跨页桥接冲突**。这解释了为什么"37 条 issue 全是 unconnected-pin"：连接关系本身是干净的，问题都是"引脚没接/装饰性违规"。

### 9.4 IR 里那 37 条 issues 的本质

`sch-now.json` 的 `issues` 数组只有一种 code：`unconnected-pin` / severity `warning`，共 37 条，与 `sch check` 的 37 条 `floating-pin` **逐条对应**（同一份数据源）。**它们不是 ERC 错误，只是"这个脚没接任何东西"的提示**；判定表见附录 B：真缺陷 1 条（JP2.2），功能空缺 2 条（PB1/PB2 → B-1），其余 34 条是机械脚/器件 NC/本版不用脚。

### 9.5 W-7（出图规范，下一版必须清掉）

- 现象：图纸右侧图签区被 5 个器件 + 2 根导线压住，1 根挂 VSYS 旗的导线跑到图纸外，图签三项空白，没有 8 个分块框。
- 影响：① 出 PDF/PNG 归档时，U6 的 `VSYS` 网络旗会被裁掉 → 评审者会误判"LM66100 的 VOUT 没接电源"；② 器件压图签 → 打印/评审时器件被标题栏遮挡；③ 图签空白 → 图纸无法认领版本；④ 无分块框 → 违背项目自己的 `hw-rev6 §3` 规范。
- 建议：把 C1/C2/C3/C4/U6 左移 ≥10 单位；把 `edafd24f8beb1c81` 那根线和 VSYS 旗移进图纸；填图签 3 项；按 §3 画 8 个块框。**纯图纸动作，不动电气，不改板。**

---

## 十、检查 9：BOM 抽查（`easyeda bom export`，39 行）

导出命令：`easyeda bom export --type csv --enrich=false --project car-edc-hw-v1` → `E:\6_harness\car-edc\hw\_pilot\.easyeda\artifacts\20261201-092204-schematic_bom-c755bc0c.csv`（TAB 分隔）。

| 位号 | BOM 型号/值 | 封装 | 立创编号 | 用途匹配性判定 |
|---|---|---|---|---|
| U1 | STM32F411CEU6 | UFQFPN-48-EP | C60420 | ✓ 与固件 `f4_vcp_dash`（F411CEU6）一致；96MHz/USB FS/48 脚够用 |
| U2 | TP4056 | ESOP-8-EP | C382139 | ✓ 1.5A 线性充电，本板用 500mA（`PROG` 2.4k）；EP 已接 GND |
| U4 | MAX98357AETE+T | TQFN-16-EP | C910544 | ✓ 3.2W@4Ω/5V，VDD≤5.5V，VSYS 4.6V 安全；EP→GND |
| U6 | LM66100DCKR | SC-70-6 | C717054 | ✓ 理想二极管/输入优先级，1.5A 级，够 |
| U5 | DW01A | SOT-23-6 | C18164398 | ✓ 单节锂电保护 |
| Q1 | FS8205A | TSSOP-8 | C2830320 | ✓ 双 NMOS 共漏，25mΩ 级，1A 系统够 |
| **Q2** | AO3401A_P | SOT-23 | **Manufacturer Part 列写 `C15127`，Supplier Part 空** | ⚠ **W-6**：SOT-23 P-MOS −30V/4A 够用，但**没有供应商料号，BOM 不能直接下单** |
| Q3 | SS8550H | SOT-23 | C388536 | ✓ PNP −25V/1.5A，背光 20~40mA 富余 |
| FPC1 | HC-FPC-0.5-8P-FH20 | 0.5mm 8P 卧式 | C19273926 | ✓ 与 HDK 8P+2 机械脚一致 |
| J1 | TYPE-C16PIN 母座 | 板上四脚三次 molding | C9900000202 | ✓ 16pin 全功能（VBUS×4/GND×4/CC×2/DP×2/DM×2/SBU×2），USB2.0 够 |
| J5 | 5P-2.54 pogo | 1×5 | C9900295955 | ✓ 3V3/SWDIO/SWCLK/NRST/GND |
| J2/J4 | WT125AL 1.25mm 2P | 卧式 | C9900020374 | ✓ 电池/喇叭 |
| JP1/JP2 | XH2.54-2P | 直插 | C9900000097 | ✓ BOOT0 / GAIN 跳线（JP2 见 W-2） |
| **Y1** | NX5032GA-25MHZ-STD-CSK-4 | 5032 4 脚 | C495349 | 频率 ✓；**CL=8pF 与 20pF 电容不匹配 → W-3** |
| R16 | **1kΩ** | 0402 | C11702 | ✓ 正确（若 100Ω 会超 MCU 25mA 绝对最大值，见 §8.2） |
| R21 | 10Ω | 0603 (0.1W) | C176153 | 功耗余量够（40mA² ×10Ω = 16mW），但**无恒流 → W-4** |
| R8/R9/R10 | 330Ω | 0402 | C25104 | 红 LED 合适；绿/蓝可能偏暗（§7.3） |
| R11/R12 | 5.1kΩ | 0402 | C25905 | ✓ USB-C sink 标准 Rd |
| R1/R2/R15/R17/R18/R19/R20 | 100kΩ | 0402 | C25741 | ✓ 分压/上拉，电流 µA 级 |
| R3 | 2.4kΩ | 0402 | C325545 | ✓ → 500mA（但见 W-5 预算） |
| R13 | Comment 写料号 `0402WGF1000TCE`（=100Ω） | 0402 | C25076 | 值对（100Ω），但 **Comment 填的是料号** → N-14 |
| R14 | 2kΩ | 0402 | C4109 | ✓ DW01A VM 电阻 |
| R6/R7 | 10kΩ | 0402 | C25744 | ✓ |
| R4/R5 | 1kΩ | 0402 | C11702 | ✓ 指示灯限流 |
| C15/C16 | 20pF | 0402 C0G | C513751 | ✗ 见 W-3 |
| D6 | Comment 写 `SS14_C53058726` | SMA | C53058726 | 1A/40V 够（峰值 ~0.7A），压降 0.35V@0.5A；Comment 混了料号 → N-14 |
| D1/D3、D2/D4、D5 | KT-0603R / KT-0805G / KT-0603B | 0603/0805 | C2286/C2297/C2288 | ✓ 双色指示灯 + RGB（Vf 待实测） |
| SW8 | SIQ-02FVS3 | 拨轮编码器 | C2925423 | ✓ 15 detent/圈（24°/格），与 pinmap 一致 |
| SW1 | MSK12C02 | 拨动 3P | C431540 | 1A 额定，峰值 ~0.7A，边缘但可用（N 级） |
| SW6/SW7 | TS-1187A-B-A-B | 4 脚轻触 | C318884 | ✓ |
| SW9/SW10 | HX DM1-3P 1A | 3 脚行程 | C25168851 | ✓ 长柄微动，1A |

**结论**：39 行 BOM 的型号/封装与用途全部匹配（阻值/耐压/电流都有 ≥2 倍余量），**没有一颗“型号错到不能用”的料**。问题只在三处：Q2 缺供应商料号（W-6）、Y1 负载电容（W-3，改电容不改料）、R13/D6/Y1 的 Comment 混料号或空白（N-14）。
另外：`项目分析-20261130.md:193` 记录的历史不一致（R16 1k vs 100Ω、SW6/SW7 料号 C2885114 vs C318884、"11 行有效料无立创编号"）**在当前 BOM 里都已消解** —— 现在 R16 统一 1kΩ、SW6/SW7 统一 C318884、所有有效料都有编号（唯 Q2 的编号放错列）。

---

## 十一、检查 10：与 PCB 的同步性

### 11.1 重算结果（`E:\6_harness\_tools\easyeda-build\pilot-board.json`）

| 指标 | sch 侧 | pcb 侧 | 判定 |
|---|---|---|---|
| 器件 | 81 | 81 | ✓ |
| 网络 | 60 | 60 | ✓ 网名集合全等 |
| 有网络的连接 | 260 | 260 | ✓ |
| 逐网 pin 集合差异 | — | — | **0 处**（无任一侧独有网、无任一网成员不同） |
| 无网络 pad | 37（= unconnected 引脚） | 37 | ✓ 一一对应：J1:2 J2:2 J4:2 JP2:1 SW1:1 SW6:2 SW7:2 SW8:6 SW9:1 SW10:1 U1:9 U3:1 U4:4 U5:1 U6:2 |
| pad 总数 | 297 个信号脚 | **305 pad** | 差值 8 = J5 10 pad/5 号 + SW8 10 pad/4 号+6 机械（同 padNumber 重复焊盘） |
| 布线 | — | routedLines **0**、2 层 | 布局问题，不在本报告范围 |

### 11.2 对任务描述"260 pin vs 297 pad / 37 个 PCB 空焊盘为机械脚"的更正

- "260 pin" 其实是 **260 个有网络的连接**；footprint 信号脚是 **297** 个（81 器件）。
- "37 个空焊盘都是机械脚"**不成立**：37 个无网络 pad 里只有约 20 个是机械脚（J2/J4 各 2、SW8 6、SW9/SW10 各 1、SW1 1、J1 的 SBU 2 也算连接器脚），其余是**器件 NC 脚（U3 1 个、U4 4 个、U5 1 个、U6 2 个）和 MCU 未用脚（U1 9 个）**，其中 **PB1/PB2 属功能空缺（B-1）**，不是机械脚。

### 11.3 与 Lead 基线的交叉核对（可审计性）

`E:\6_harness\car-edc\hw\_pilot\chk11.py` 把我从 IR 重建的 net→pins 与 `PM-BASELINE-SCH.json` 逐网比对：**60 网 / 260 连接完全一致，网名集合相同，逐网 pin 集合相同**（脚本输出里 60 条 "DIFF" 是键前缀差异——我的脚本用 `componentId` 生成 `cmp-C10.1`，基线用位号 `C10.1`，去掉前缀后完全相等）。基线里的 `single_pin_nets: []`（0 个单 pin 网）与 `unconnected: 37` 也与本报告一致。

**结论：P13 与 PCB1 完全同步，无需重新导入网表/ECO。** 本报告所有"改板"建议都属**下一版**范围，不影响当前这一版继续 layout/打样。

---

## 十二、需要用户决策（这 6 条我不替你定）

### D-1　转向输入怎么办（B-1 的处置，**唯一 blocker**）
三个方案互斥，影响下一版是否动板：
- **A. 加 DNP 焊盘**（改版才做）：PB1/PB2 各加 1 个 TS-1187A + 100nF，兑现 `pinmap.md:42` 的 SW2/SW3 承诺。成本 2 个器件位、约 8×8mm²。
- **B. 只改固件**（不动板，今天就能用）：FORMAL 打开 `BOARD_HAS_ENCODER 1`，转向由编码器产生；需确认 `ENC_DIR_SIGN (-1)`、20ms 消抖、以及"编码器同时承担音量/转向"的产品语义是否可接受。
- **C. 改产品定义**：转向只由编码器，删掉 pinmap 的 SW2/SW3 承诺（同时 W-1 的外部上拉就必须补，因为编码器成了唯一转向输入）。
> 我倾向 **B + 下一版顺手做 A**：B 让这一版立刻可用，A 让下一版有独立转向键。

### D-2　FPC1 金手指实物定义（背光/地脚）
hw-rev6 §4 自己列的待确认项：1 脚到底是 LEDA 还是 LEDK、9/10 是否确为 GND、出线边方向。
板上已按 HDK 规范 1:1 复刻（§8.1），**只要屏和 HDK 同款就没问题**；若换屏，必须拿屏厂规格书逐脚核对，否则可能"背光反接/地脚错位"。
→ 请提供屏的规格书或实物 FPC 照片。

### D-3　背光限流方式（W-4）
需先**实测**：PB7 拉低、串万用表量 R21 上的电流。
- 若 15~20mA → 维持 10Ω，只记录实测值；
- 若 >25mA 或 <10mA → 下一版改 R21 阻值；
- 若要恒亮 → 下一版改 SOT-23 恒流（20mA 定值），占位与 R21 同区。

### D-4　充电电流（W-5）
500mA 充电 + 系统负载会超标准 USB-C 主机口 500mA 预算。选一个：
- 保持 500mA（接受"边充边用会掉压/充得慢"，靠 5V/1.5A 充电头）；
- R3 改 3kΩ（400mA）/4kΩ（300mA）；
- 固件在 PA9 检测到 VBUS 时把背光降到 50%、限制功放满功率。

### D-5　P13 图纸整理（W-7）
是否要求在**本版**就把图签三项填好、挪开 C1/C2/C3/C4/U6、把 VSYS 旗移进图纸、画 8 个分块框？这些是纯图纸动作（不动电气、不改板），但会改动工程文件，需你点头我才能做（本审计全程只读，未改任何文件）。

### D-6　编码器外部上拉是否随下一版加（W-1）
加 3×10k + 3×100nF（约 6 个 0402 位）。不加也能跑，加了抗干扰明显更好。

---

## 十三、无法确认的项（附原因，不猜）

| # | 项 | 为什么无法确认 | 对结论的影响 |
|---|---|---|---|
| 1 | LM66100 `CE#` 的 VIH 具体数值 | 本会话未抓取 TI datasheet 的电气表 | **无影响**：CE# 无论判定为高还是低，两条供电路径都有二极管/理想二极管阻断，不会对打（§4.3） |
| 2 | MAX98357A 的 GAIN 真值表（哪个电平=哪个 dB） | 同上，只从 `fw-i2s-bringup.md` 拿到"悬空=9dB"一条 | 影响 W-2 的改法：JP2.2 该接 3V3 还是 GND 需先查表 |
| 3 | 面板背光 LED 的串并数与 Vf | hw-rev6 §1 未给；无屏规格书；未实测 | 影响 W-4 的定量：R21=10Ω 对应 0~25mA 都说得通，**必须实测** |
| 4 | 去耦电容"每脚就近" | 网表不编码物理位置 | 影响 §6 的结论口径：数量满足，就近性只能在 PCB 层复核 |
| 5 | KT-0805G / KT-0603B 的实际 Vf | 未取这两颗的 datasheet | 影响 §7.3：绿/蓝可能偏暗，建议改 100Ω |
| 6 | 屏的 3V3 工作电流与瞬时峰值 | 无规格书 | 影响 N-12（FPC 旁是否需要 1µF）与 W-5 的负载估算 |
| 7 | TP4056 1.5A 上限、AP2112K 600mA/250mV dropout、AO3401A −30V/4A、SS14 1A/40V、MAX98357A 3.2W@4Ω/5V、USB-C 默认 500mA | 来自公开规格书与型号常识，**本会话未逐份抓取原始 PDF** | 都是"余量判断"，方向上不影响任何一条 Blocker/Warning 的定性；若要做极限测试请复核原始 PDF |
| 8 | `Netlist` 里 `VCAP` 网络为何有两个名字 | 只能看到 primitive `$5N24` 带了第二个名，看不到画图者的意图 | 无影响（N-14） |

---

## 十四、复跑与文件清单

```powershell
# 1) 连通性
easyeda health
# 2) 39 条 check（含坐标）
easyeda sch check --page P13 --project car-edc-hw-v1
# 3) 325 条 drc 聚合
easyeda sch drc --json
# 4) 连线树自检
easyeda sch bridge-check
# 5) BOM
easyeda bom export --type csv --enrich=false --project car-edc-hw-v1
# 6) 引脚名表（258KB，重定向到文件）
easyeda sch list --include-pins --page P13 --project car-edc-hw-v1 > pins-raw.txt
# 7) 与 Lead 基线交叉核对（只读旧快照，不连 daemon）
python E:\6_harness\car-edc\hw\_pilot\chk11.py
# 8) 重新生成附录表
python E:\6_harness\car-edc\hw\_pilot\gen2.py
```

| 文件 | 说明 |
|---|---|
| `E:\6_harness\car-edc\hw\_pilot\HW-AUDIT-SCH-20261201.md` | 本报告 |
| `E:\6_harness\car-edc\hw\_pilot\HW-AUDIT-SCH-20261201.json` | 机读版（blockers/warnings/notes/decisions） |
| `E:\6_harness\car-edc\hw\_pilot\netlist.txt` | 60 网 → 引脚全表（原始） |
| `E:\6_harness\car-edc\hw\_pilot\pins.txt` / `pins-raw.txt` | 82 器件 / 297 引脚名表（解析版 / 原始 258KB） |
| `E:\6_harness\car-edc\hw\_pilot\.easyeda\artifacts\20261201-092204-schematic_bom-c755bc0c.csv` | 本次 BOM 导出 |
| `E:\6_harness\car-edc\hw\_pilot\chk11.py` / `gen2.py` | 交叉核对脚本 / 附录表生成脚本 |
| `E:\6_harness\car-edc\hw\_pilot\PM-BASELINE-SCH.json` | Lead 的网表基线（本报告已逐网对齐） |

---

## 十五、总体判断

1. **电气设计本身是过关的**：电源域（充电/保护/理想二极管/LDO/开关）拓扑正确、音频链路正确、MCU 最小系统齐全、网表 0 分裂 0 单 pin 0 短路、与 PCB 完全同步。
2. **真正会咬人的只有一条 blocker**：转向输入在 FORMAL 固件下没有任何硬件来源（B-1）。它可以用固件规避，所以**不必为它停版**。
3. **下一版 BOM 必改 2 项**：C15/C16 20pF→10pF（W-3）、Q2 补供应商料号（W-6）。
4. **下一版建议改 6 项**：ENC 三线加 10k+100nF（W-1）、JP2.2 接地/接 3V3（W-2）、背光限流（W-4）、充电电流预算（W-5）、绿/蓝 LED 限流 330Ω→100Ω（N-17）、SW7 补 100nF（N-15）。
5. **本版就能清的图纸问题**：W-7（VSYS 旗出图外是唯一 error 级 finding）+ 图签 + 分块框。
6. **最该改的文档**：`docs\pinmap.md` v0.3（W-8 五处不符），它是后续改版的事实源，错一处就会带偏一个人。

---

*本报告全部结论可复跑复核；未做任何写操作，工程文件未被修改。*

## 附录（可复核数据表）

### 附录 A：从 IR 重建的 60 个网络（`sch connectivity --all-pages` 快照，逐条可与 `PM-BASELINE-SCH.json` 对齐）

完整原始表另存 `E:\6_harness\car-edc\hw\_pilot\netlist.txt`；下表按引脚数排序。

| # | 网络 | 引脚数 | 成员（位号.引脚） |
|---|---|---|---|
| 1 | **GND** | 72 | （68 脚，全部为器件地/连接器 GND/屏蔽脚，全表见 netlist.txt） |
| 2 | **3V3** | 27 | C10.1, C11.1, C12.1, C13.1, C14.1, C17.1, C18.1, C29.1, C30.1, C4.1, C5.1, C9.1, D3.1, D4.1, D5.2, FPC1.7, J5.1, JP1.1, Q3.2, R6.1, U1.1, U1.24, U1.36, U1.48, U1.9, U3.5, U4.4 |
| 3 | **VBUS_5V** | 12 | C1.1, D6.2, J1.A4, J1.A9, J1.B4, J1.B9, R15.1, R17.1, R4.1, R5.1, U2.4, U2.8 |
| 4 | **VSYS** | 10 | C21.1, C22.1, C28.1, C3.1, D6.1, Q2.2, R20.2, U4.7, U4.8, U6.6 |
| 5 | **BAT_RAW** | 6 | C2.1, J2.1, R1.1, R13.1, U2.5, U6.1 |
| 6 | **SYS** | 5 | C19.1, C20.1, Q2.3, U3.1, U3.3 |
| 7 | **BAT_SENSE** | 4 | C6.1, R1.2, R2.1, U1.13 |
| 8 | **B_MINUS** | 4 | C26.2, J2.2, Q1.1, U5.6 |
| 9 | **NRST** | 4 | C7.1, J5.4, R6.2, U1.7 |
| 10 | **VBUS_DET** | 4 | C27.1, R17.2, R18.1, U1.30 |
| 11 | **BOOT0** | 3 | JP1.2, R7.1, U1.44 |
| 12 | **BTN_BRAKE** | 3 | C24.1, SW10.2, U1.27 |
| 13 | **BTN_START** | 3 | C25.1, SW6.1, U1.2 |
| 14 | **BTN_THROTTLE** | 3 | C23.1, SW9.2, U1.21 |
| 15 | **CE_N** | 3 | R15.2, R19.1, U6.3 |
| 16 | **GATE** | 3 | Q2.1, R20.1, SW1.2 |
| 17 | **LCD_RST** | 3 | C31.1, FPC1.3, U1.42 |
| 18 | **OSC_IN** | 3 | C15.1, U1.5, Y1.1 |
| 19 | **OSC_OUT** | 3 | C16.1, U1.6, Y1.2 |
| 20 | **PROT_VDD** | 3 | C26.1, R13.2, U5.5 |
| 21 | **USB_DM** | 3 | J1.A7, J1.B7, U1.32 |
| 22 | **USB_DP** | 3 | J1.A6, J1.B6, U1.33 |
| 23 | **BTN_MODE** | 2 | SW7.1, U1.29 |
| 24 | **CC1** | 2 | J1.A5, R11.1 |
| 25 | **CC2** | 2 | J1.B5, R12.1 |
| 26 | **CHRG_A** | 2 | D1.1, R4.2 |
| 27 | **CHRG_N** | 2 | D1.2, U2.7 |
| 28 | **ENC_A** | 2 | SW8.A, U1.16 |
| 29 | **ENC_B** | 2 | SW8.B, U1.17 |
| 30 | **ENC_SW** | 2 | SW8.S, U1.18 |
| 31 | **GAIN** | 2 | JP2.1, U4.2 |
| 32 | **I2S_BCLK** | 2 | U1.26, U4.16 |
| 33 | **I2S_DIN** | 2 | U1.28, U4.1 |
| 34 | **I2S_LRCK** | 2 | U1.25, U4.14 |
| 35 | **LCD_BSW** | 2 | Q3.1, R16.2 |
| 36 | **LCD_CS** | 2 | FPC1.8, U1.38 |
| 37 | **LCD_DC** | 2 | FPC1.4, U1.40 |
| 38 | **LCD_LEDA** | 2 | Q3.3, R21.1 |
| 39 | **LCD_LEDP** | 2 | FPC1.1, R21.2 |
| 40 | **LCD_MOSI** | 2 | FPC1.5, U1.41 |
| 41 | **LCD_PWR** | 2 | R16.1, U1.43 |
| 42 | **LCD_SCK** | 2 | FPC1.6, U1.39 |
| 43 | **LEDB_K** | 2 | D5.1, R10.1 |
| 44 | **LEDG_K** | 2 | D4.2, R9.1 |
| 45 | **LEDR_K** | 2 | D3.2, R8.1 |
| 46 | **LED_B** | 2 | R10.2, U1.12 |
| 47 | **LED_G** | 2 | R9.2, U1.11 |
| 48 | **LED_R** | 2 | R8.2, U1.10 |
| 49 | **PROG_2K4** | 2 | R3.1, U2.2 |
| 50 | **PROT_COUT** | 2 | Q1.4, U5.3 |
| 51 | **PROT_D** | 2 | Q1.2, Q1.5 |
| 52 | **PROT_DOUT** | 2 | Q1.6, U5.1 |
| 53 | **PROT_VM** | 2 | R14.1, U5.2 |
| 54 | **SPK_N** | 2 | J4.2, U4.10 |
| 55 | **SPK_P** | 2 | J4.1, U4.9 |
| 56 | **STDBY_A** | 2 | D2.1, R5.2 |
| 57 | **STDBY_N** | 2 | D2.2, U2.6 |
| 58 | **SWCLK** | 2 | J5.3, U1.37 |
| 59 | **SWDIO** | 2 | J5.2, U1.34 |
| 60 | **VCAP** | 2 | C8.1, U1.22 |

### 附录 B：37 条 unconnected-pin 逐条判定（`sch check` 的 37 条 floating-pin = `sch drc` 的 CHECKFLOATPIN）

| 位号.引脚 | 该脚功能 | 判定 | 依据 / 报告条目 |
|---|---|---|---|
| J1.A8 (SBU1) | USB-C SBU1，USB2.0 不用 | 正常 |
| J1.B8 (SBU2) | USB-C SBU2，USB2.0 不用 | 正常 |
| J2.3 (3) | 1.25mm 2P 座定位脚 | 正常 |
| J2.4 (4) | 1.25mm 2P 座定位脚 | 正常 |
| J4.3 (3) | 1.25mm 2P 座定位脚 | 正常 |
| J4.4 (4) | 1.25mm 2P 座定位脚 | 正常 |
| JP2.2 (2) | GAIN 跳线另一端悬空，跳线形同虚设，增益无法选择 | **缺陷** → W-2 |
| SW1.3 (3) | 3P 拨动开关的空 throw（只用了 1=GND / 2=GATE） | 正常 |
| SW10.3 (3) | 同 SW9 | 正常 |
| SW6.2 (B) | 4 脚轻触 B 脚（内部与 A 同极），建议 B 并 A、D 并 C 提升可靠性 | 可选改进 → N-6 |
| SW6.4 (D) | 同上（D 脚） | 可选改进 → N-6 |
| SW7.2 (B) | 同上（B 脚） | 可选改进 → N-6 |
| SW7.4 (D) | 同上（D 脚） | 可选改进 → N-6 |
| SW8.1 (EH) | 编码器 EH 机械固定脚 | 正常 |
| SW8.2 (EH) | 编码器 EH 机械固定脚 | 正常 |
| SW8.3 (EH) | 编码器 EH 机械固定脚 | 正常 |
| SW8.4 (EH) | 编码器 EH 机械固定脚 | 正常 |
| SW8.5 (EH) | 编码器 EH 机械固定脚 | 正常 |
| SW8.6 (EH) | 编码器 EH 机械固定脚 | 正常 |
| SW9.3 (3) | 3P 行程开关常闭脚（用 1=GND/2=信号） | 正常 |
| U1.14 (PA4) | PA4 未用（hw-rev6 §3 曾计划作 I2C1 预留，无焊盘） | 正常 → N-7 |
| U1.15 (PA5) | PA5 未用（同上） | 正常 → N-7 |
| U1.19 (PB1) | PB1，FORMAL 固件 BTN_TURN_R，原理图/PCB 均无焊盘 | **Blocker 关联** → B-1 |
| U1.20 (PB2) | PB2，FORMAL 固件 BTN_TURN_L，原理图/PCB 均无焊盘 | **Blocker 关联** → B-1 |
| U1.3 (PC14/OSC32IN) | PC14，LSE 未装（Y2 不存在） | 正常 |
| U1.31 (PA10) | PA10 未用（pinmap 称 UART1 测试点，实际无测试点） | 正常 → W-8 |
| U1.4 (PC15/OSC32OUT) | PC15，LSE 未装 | 正常 |
| U1.45 (PB8) | PB8 未用（pinmap 称 I2C1 预留，无焊盘） | 正常 → N-7 |
| U1.46 (PB9) | PB9 未用（同上） | 正常 → N-7 |
| U3.4 (NC) | AP2112K 的 NC 脚 | 正常 |
| U4.12 (N.C.) | MAX98357A N.C. | 正常 |
| U4.13 (N.C.) | MAX98357A N.C. | 正常 |
| U4.5 (N.C.) | MAX98357A N.C. | 正常 |
| U4.6 (N.C.) | MAX98357A N.C. | 正常 |
| U5.4 (NC) | DW01A NC | 正常 |
| U6.4 (NC) | LM66100 NC | 正常 |
| U6.5 (ST) | LM66100 ST（状态输出，不用可悬空） | 正常 → N-2 |

> 只有 **JP2.2** 属真缺陷；PB1/PB2 属 B-1 的硬件侧空缺；其余 34 条为机械脚、器件 NC 脚或本版不用的功能脚。**单 pin 网络 = 0**，没有悬空命名网络。

### 附录 C：固件引脚映射逐条核对（证据：`f4_vcp_dash\Inc\board_config.h`、`Src\encoder.c`、`Src\gpio.c`、`Src\main.c`、`docs\pinmap.md` v0.3）

| 功能 | 固件证据 | 原理图 net / 物理脚 | 判定 |
|---|---|---|---|
| LCD SCK | main.h / LCD 初始化（SPI3 24Mbit/s） | LCD_SCK：FPC1.6 — U1.39 (PB3/SPI3_SCK) | 一致 |
| LCD MOSI(SDA) | 同上 | LCD_MOSI：FPC1.5 — U1.41 (PB5/SPI3_MOSI) | 一致 |
| LCD CS | 同上 | LCD_CS：FPC1.8 — U1.38 (PA15) | 一致 |
| LCD DC | gpio.c:27 初值 RESET | LCD_DC：FPC1.4 — U1.40 (PB4) | 一致 |
| LCD RST | lcd 初始化 | LCD_RST：FPC1.3 — U1.42 (PB6) + C31 100nF | 一致 |
| 背光 | lcd_core.c:81-82 lcd_io_bl(io,0) → 低=亮 | LCD_PWR：U1.43 (PB7) — R16 1k — Q3.B；Q3.E=3V3，C→LCD_LEDA | 一致（低有效，PNP 高边） |
| 编码器 A | encoder.c:37-41 PA6 = AF_PP+TIM3_CH1(AF2)+内部上拉 | ENC_A：SW8.A — U1.16 (PA6) | 一致，但 FORMAL 未启用（B-1） |
| 编码器 B | encoder.c PA7 = TIM3_CH2 | ENC_B：SW8.B — U1.17 (PA7) | 一致，同上 |
| 编码器按下 | encoder.c:124 读 GPIOB PIN_0 | ENC_SW：SW8.S — U1.18 (PB0) | 一致 |
| 油门 | board_config.h:141 FORMAL KM_THR_* = PB10 | BTN_THROTTLE：U1.21 (PB10) — SW9.2 + C23 100nF | 一致 |
| 刹车 | board_config.h:144 FORMAL KM_BRK_* = PB14 | BTN_BRAKE：U1.27 (PB14) — SW10.2 + C24 100nF | 一致 |
| 点火/START | board_config.h:69 BTN_START = PC13 | BTN_START：U1.2 (PC13) — SW6.1 + C25 100nF | 一致（输入 + 内部上拉，备份域脚可用） |
| 模式 | board_config.h:71 BTN_MODE = PA8 | BTN_MODE：U1.29 (PA8) — SW7.1 | 一致 |
| **转向** | board_config.h:42 BOARD_HAS_ENCODER 0；:66-69 TURN_L=PB2 / TURN_R=PB1 | **PB1/PB2 无网络、无焊盘** | **✗ 不一致 → B-1（Blocker）** |
| LED R/G/B | gpio.c:25 写 SET=灭（低=亮） | LED_R：U1.10 (PA0)—R8 330Ω—D3；LED_G：PA1—R9—D4；LED_B：PA2—R10—D5 | 一致（共阳、低有效） |
| USB DP/DM | USB FS Device | USB_DP：U1.33 (PA12) — J1.A6/B6；USB_DM：U1.32 (PA11) — J1.A7/B7 | 一致 |
| VBUS 检测 | board_config.h:161 VBUS_DET = PA9 | VBUS_DET：U1.30 (PA9) — R17 100k/R18 100k — C27 0.1µF | 一致 |
| SWD | — | SWDIO：U1.34 (PA13) — J5.2；SWCLK：U1.37 (PA14) — J5.3；NRST：U1.7 — J5.4 — C7 100nF — R6 10k→3V3 | 一致 |
| BOOT0 | — | BOOT0：U1.44 — R7 10k→GND，JP1.1→3V3 | 一致 |
| HSE 晶振 | main.c:140 HSE 25MHz ×25/192/2 → 96MHz；hal_conf HSE_VALUE 25000000 | OSC_IN：U1.5 — Y1.1 — C15 20pF；OSC_OUT：U1.6 — Y1.2 — C16 20pF | 频率一致；**负载电容需改 → W-3** |
| I2S | docs\pinmap.md L69-71 PB13/PB12/PB15 | I2S_BCLK：U1.26 (PB13) — U4.16；I2S_LRCK：U1.25 (PB12) — U4.14；I2S_DIN：U1.28 (PB15) — U4.1 | 一致 |
| VCAP | — | VCAP/VCAP：U1.22 — C8 4.7µF（网络被起了两个名字，见 5.1） | 电气正确 |

---

## 十六、与 hw-edit 改动的交接（回归对比清单）

> 本节写于收到"用户要求直接改图、`hw-edit` 已在同一工程动手"的通知之后（09:34）。`hw-edit` 的三个动作：**新增 3 只 10k 上拉、JP2.2 接 GND、U6.5 打 NC**。**本报告 §一~§十五 全部基于改动前的快照（09:22 的 `sch-now.json`）**，改动后请按本节回归。

### 16.1 会被改动直接影响的条目

| 条目 | 改动前结论 | 改动后预期 | 回归要点 |
|---|---|---|---|
| **W-1** | `ENC_A`/`ENC_B`/`ENC_SW` 各只有 2 个引脚、无外部上拉 | **预计闭环**（3 只 10k 上拉） | ① 3 只 10k 的另一端必须接 **3V3**（不是 VSYS/GND）；② 本报告建议的 100nF RC 若没加，抗干扰只改善一半（可接受，记为下一版补） |
| **W-2** | `JP2.2` 悬空，GAIN 固定 9dB | **预计闭环**（JP2.2→GND） | **必须实测音量**：MAX98357A 的 GAIN 接 GND 是几 dB 本审计无法确认（§十三 #2）；若落到 15dB 会削顶/破音，建议按 `docs\fw-i2s-bringup.md` 用 1kHz 正弦实测 |
| **N-2** | `U6.5`(ST) 悬空，可用 | **状态变化**（打 NC） | NC 标记不影响电气；但要确认 U6.5 **没有连到一个新网络**，否则会多出一个 1 pin 网，破坏 N-4 的"0 单 pin 网"结论 |
| **N-4** | 60 网 / 260 连接 / 0 单 pin 网 / GND 72 脚 | **会变** | 见 §16.2 的预期值，逐项对 |
| **§十一 PCB 同步** | sch 60 网 260 连接 == pcb，逐网 0 差异 | **会变**（sch 多 3 个 0402 位 + GAIN 接 GND） | **PCB 必须重新导入/ECO**，否则这 4 处改动只留在原理图里，下次 layout 会丢 |
| W-3 / W-4 / W-5 / W-6 / W-7 / W-8 | 与本次改动无关 | 不变 | 仍待处理（Y1 电容、背光限流、充电预算、Q2 料号、图纸、pinmap） |

### 16.2 期望的量化变化（两种可能，任选其一核对）

| 指标 | 改动前 | 期望 A（NC 只是标记） | 期望 B（U6.5 接到新 NC 网络） |
|---|---|---|---|
| 网络数 | 60 | **60** | **61** |
| 连接数 | 260 | **264**（+3 上拉脚 +1 GAIN→GND） | **265** |
| 器件数 | 81 | **84**（+3 只 10k） | **84** |
| unconnected 引脚 | 37 | **36**（U6.5 消掉） | **36** |
| 单 pin 网 | 0 | **0**（若变成 1，说明 NC 处理引入了悬空网） | 1（NC 网，可接受但要注明） |
| `3V3` 网成员 | 27 | **30** | **30** |
| `GAIN` 网成员 | 2（JP2.1, U4.2） | **3**（+GND） | **3** |
| PCB pad | 305 | 305 + 3 个 0402（≈311，视封装） | 同左 |

> 若实测与上表任一列都不符，说明 hw-edit 落点与预期不同（例如把上拉接到了 VSYS、或 JP2.2 接到了 3V3），按实际值回到 §16.1 重判。

### 16.3 回归命令（只读，按序跑）

```powershell
easyeda sch connectivity --page P13 --all-pages --project car-edc-hw-v1   # 新快照另存 sch-after.json
easyeda sch check --page P13 --project car-edc-hw-v1
easyeda sch drc --json
easyeda sch bridge-check
easyeda bom export --type csv --enrich=false --project car-edc-hw-v1
# 把 chk11.py 里的 sch-now.json 换成 sch-after.json 后重跑，即可逐网 diff
python E:\6_harness\car-edc\hw\_pilot\chk11.py
```

判读三条硬线：
1. `sch check` 的 `floating-pin` 应从 **37 → 36**（若 37 不变，说明 3 只上拉没真正落到 ENC 网络上）；
2. `sch bridge-check` **必须仍是 0**；
3. `sch drc` 的 error 数**必须仍是 0** —— 注意别在挪 VSYS 旗时把那根 out-of-sheet 导线（`edafd24f8beb1c81`）顺带改掉，否则 W-7 的定位会失效。

### 16.4 未完成 / 无法确认（不因改图而消失）

- 本报告 §十三 的 **8 项"无法确认"全部仍然有效**，其中 2 项与本次改动直接相关：#2 GAIN 真值表（决定 JP2.2 接 GND 后的档位，**改完必须实测**）、#5 绿/蓝 LED 的 Vf（与本文无关）。
- **10 项必做检查（§二~§十一）已全部完成**，没有"未完成"条目；唯一未做的是 PCB 层核对（去耦就近性、走线），按任务约定不在本次范围。
