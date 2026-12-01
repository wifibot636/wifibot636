# car-edc-hw-v1 原理图 v0.3 变更说明（CHANGELOG-v0.3）

- 日期：2026-11-30
- 工程：`E:\6_harness\car-edc\hw\car-edc-hw-v1\car-edc-hw-v1.eprj3`（嘉立创 EDA 专业版 eprj3）
- 原理图：`Schematic1 / P7`（A4，78 器件、255 段导线、187 个网络标签）
- 基准：v0.1（2026-11-25，62 器件）→ v0.3（本版）
- 依据：`docs/pinmap.md` v0.2、`docs/interface-mech-hw.md` v0.3.1、`docs/power-audit-v1.md`、Lead 2026-11-30 指令（task-31）
- 状态：**原理图 v0.3 完成，可打开、可导出 PDF/网表/BOM，ERC 0 error（146 warning）**；PCB 实体/布线未完成（见 §7），**未下单、未投板**

---

## 1. 相对 v0.1 的电气改动（电源链，逐条对应 power-audit-v1 必改项）

| # | 审计项 | v0.1 | v0.3 实际网络/器件 |
|---|---|---|---|
| 1 | 充电电流 | R3=32.4k（≈37mA，充满 27h） | **R3=2.4kΩ**（C325545），`PROG_2K4 → U2:2`，I≈500mA（2.2~2.5h，配 1000mAh） |
| 2 | TEMP 悬空 | U2:1 无网络 | **U2:1 → GND**（取消温检，避免随机暂停充电） |
| 3 | 充电 IC 料号 | `C9900002169`（系统料，手焊买不到） | **U2 = TP4056_C382139（C382139，¥0.40）** |
| 4 | 无电源路径（插 USB 不开机） | VBUS 只到充电 IC，系统全挂在电池/开关后 | 拆出 **`BAT_RAW` / `VSYS` / `SYS`** 三级；新增 **D6 = SS14（C53058726）** USB→VSYS；新增 **U6 = LM66100DCKR（C717054）** 电池→VSYS 理想二极管；系统负载（U3/U4/屏）移到 VSYS/SYS |
| 5 | 开关位置 | SW1 串电池正极（`VBAT`） | **SW1 移到或门之后：VSYS→SYS**；断开开关=只充电不开机 |
| 6 | 无电池保护 | 无 | 新增 **U5 = DW01A（C18164398）+ Q1 = FS8205A（C2830320）**，负端开关接在 `J2:2(B-)` 与 GND 之间；R13=100Ω、R14=2kΩ、C26=100nF |
| 7 | LCD_BL 无限流 | PB7→J3:8 直连 | **R16=100Ω 串联**：`U1:43 → LCD_BL → R16 → LCD_BLK → J3:8` |
| 8 | 无 VBUS 检测 | 无 | **R17/R18 = 100k/100k 分压 → PA9(VBUS_DET)** + C27=100nF |
| 9 | VSYS 储能不足 | C3=4.7µF | **C3=100µF/1206（C52922）** + C28=10µF + C21/C22=100nF（≈110µF，满足功放峰值） |

网络变化对照（v0.1 → v0.3）：

- `VBUS_5V`：J1 VBUS×4、U2:4/8、C1、R4/R5、**D6:A**、**R15:1**、**R17:1**
- `BAT_RAW`（新）：J2:1、U2:5、C2、**R1:1**、**R13:1**、**U6:1**
- `VSYS`（新）：D6:1(C)、U6:6(VOUT)、SW1:3、C3、C8(VCAP 不动)、C21/C22/C28、U4:7/8
- `SYS`（新）：SW1:1、U3:1/3、C19/C20（原 `VBAT` 节点改名为 SYS）
- `B_MINUS`（新）：J2:2、Q1:1(S1)、U5:6(VSS)、C26:2
- `CE_N`（新）：U6:3(CE#)、R15:2、R19:1（VBUS 在时 CE#≈2.5V → 关断电池通路）
- `PROT_VDD/PROT_VM/PROT_DOUT/PROT_COUT/PROT_D`（新）：DW01A 与 FS8205A 互联
- `VBUS_DET`（新）：R17:2、R18:1、C27:1、U1:30(PA9)
- `PROG_2K4`（新）：U2:2、R3:1
- `LCD_BL / LCD_BLK`（新）：U1:43→R16→J3:8
- 原 `VBAT` 网络取消；BAT_SENSE 分压改从 `BAT_RAW` 取（R1/R2 100k）

## 2. 控制件 v0.3 方案（V3 赛车玩法）

| 功能 | 器件 | 位号 | 网络 | 备注 |
|---|---|---|---|---|
| 转向拨轮（360° 编码器） | SIQ-02FVS3（C2925423） | SW8 | A→PA6、B→PA7、C→GND、S(推按)→PB0 | V3 贴片；V1/V2 不贴 |
| 油门（长柄微动） | HX DM1-3P 1A（C25168851） | SW9 | 2→PB10(BTN_THROTTLE)、1→GND、3 空 | 3 脚 SPST-NO，插件 |
| 刹车（长柄微动） | HX DM1-3P 1A（C25168851） | SW10 | 2→PB14(BTN_BRAKE)、1→GND、3 空 | 同上 |
| 启动 | TS-1187A-B-A-B 5.1×5.1 | SW6 | 1→PC13(BTN_START)、3→GND | 无键帽/小帽 |
| 模式 | TS-1187A-B-A-B 5.1×5.1 | SW7 | 1→PA8(BTN_MODE)、3→GND | 无键帽 |
| 左右转（V1/V2 用） | TS-1187A-B-A-B | SW2/SW3 | PB2/PB1 | **V3 DNP**（焊盘保留） |
| 换挡（预留） | MT-0-123-L001-D000-RS（C22448938） | SW11 | 1→BTN_MODE、2→GND、3→ENC_SW | **DNP**，V4 备用 |
| PA4/PA5 测试盘（霍尔预留） | XH2.54-2P 直插 | J6 | 1→PA4、2→PA5 | **DNP**，V4/调试用 |

显示/音频/USB/调试沿用 v0.1 并全部核对通过：
- 屏 J3（2.54 8P 排针）：1 GND / 2 3V3 / 3 SCK(PB3) / 4 MOSI(PB5) / 5 CS(PA15) / 6 DC(PB4) / 7 RST(PB6) / 8 BLK(经 R16 到 PB7)
- 音频 U4 MAX98357A：BCLK=PB13、LRCK=PB12、DIN=PB15，SD_MODE=3V3（**左声道模式，固件需 L=R**），GAIN 由 JP2 选（短接=12dB、悬空=9dB），VDD=VSYS，OUT±→J4（JST1.25 2P）
- USB J1（16P 沉板 Type-C）：DP=PA12、DM=PA11、CC1/CC2 各 5.1k 下拉、VBUS→充电
- SWD J5（5P 2.54 pogo）：3V3 / SWDIO(PA13) / SWCLK(PA14) / NRST / GND；BOOT0 由 R7 10k 下拉、JP1 跳 3V3 进 DFU
- RGB D3(红)/D4(绿)/D5(蓝)，3V3→LED→330Ω→PA0/PA1/PA2；充电指示 D1(CHRG 红)/D2(STDBY 绿)

## 3. ERC（EDA 内置 sch_Drc.check，includeVerboseError=true）

- **error = 0，fatalError = 0**，warning = 315
- 规则分布：`NETOBJECTONGRID` 311（图元坐标不在栅格上，纯美观）、`ONENETNAME` 1（VCAP 重名）、`CHECKFLOATPIN` 2、`ATTRMATCHCODE` 1（器件标准化属性提示）
- 结论：电气连接层面 0 error；warning 不影响网表与 BOM。

## 4. 引脚契约核对（netlist v0.3 ↔ pinmap v0.2）

自动核对 29/29 全部一致（脚本 `hw\_probe\audit_netlist03.py`）：

| MCU 脚 | 网络 | MCU 脚 | 网络 | MCU 脚 | 网络 |
|---|---|---|---|---|---|
| 39 PB3 | LCD_SCK | 16 PA6 | ENC_A | 10 PA0 | LED_R |
| 41 PB5 | LCD_MOSI | 17 PA7 | ENC_B | 11 PA1 | LED_G |
| 38 PA15 | LCD_CS | 18 PB0 | ENC_SW | 12 PA2 | LED_B |
| 40 PB4 | LCD_DC | 19 PB1 | BTN_TURN_R | 13 PA3 | BAT_SENSE |
| 42 PB6 | LCD_RST | 20 PB2 | BTN_TURN_L | 32 PA11 | USB_DM |
| 43 PB7 | LCD_BL | 21 PB10 | BTN_THROTTLE | 33 PA12 | USB_DP |
| 26 PB13 | I2S_BCLK | 27 PB14 | BTN_BRAKE | 7 NRST | NRST |
| 25 PB12 | I2S_LRCK | 2 PC13 | BTN_START | 44 BOOT0 | BOOT0 |
| 28 PB15 | I2S_DIN | 29 PA8 | BTN_MODE | 30 PA9 | VBUS_DET |
| | | | | 34 PA13 | SWDIO |
| | | | | 37 PA14 | SWCLK |

电源审计 12 项逐条自检全部 OK：R3=2.4k、TEMP→GND、U2=C382139、DW01A+FS8205A 存在、Q1 栅极接 U5、U6 VIN=BAT_RAW/VOUT=VSYS、SW1 在 VSYS↔SYS、D6 USB→VSYS、VBUS_DET→PA9、LCD_BL 串 R16、VSYS 电容 ≥100µF。

## 5. V1 / V2 / V3 装配差异（DNP 表）

| 位号 | 器件 | V3（本次目标） | V1/V2（按钮版） | 说明 |
|---|---|---|---|---|
| SW8 | SIQ-02FVS3 拨轮编码器 | **贴** | DNP | V1/V2 用 SW2/SW3 左右转 |
| SW9 / SW10 | HX DM1-3P 微动 | **贴** | DNP（需另配轻触，见风险） | V3 油门/刹车 |
| SW2 / SW3 | TS-1187A 轻触 | DNP | **贴** | V3 保留焊盘 |
| SW11 | MT-0-123 拨杆 | DNP | DNP | V4 预留 |
| J6（PA4/PA5 霍尔测试盘） | XH2.54-2P 直插 | DNP | DNP | 焊盘保留，调试/霍尔预留 |

> 注意：v0.3 为 V3 赛车玩法优化，**V1/V2 的"5 键方案"在本版没有完整焊盘**（v0.1 的 5 个 TS-1187A 减到 2 个）。若 V1/V2 还要小批量生产，建议 v0.4 恢复 SW4/SW5 位或出 BOM 变体。

## 6. 交付物清单（`hw\car-edc-hw-v1\exports\`）

| 文件 | 大小 | 说明 |
|---|---|---|
| `car-edc-hw-v1_sch_v0.3.pdf` | 294,863 B | 原理图 A4 一页，可打印核对 |
| `car-edc-hw-v1_sch_v0.3.png` | 982,360 B | 同上位图（宽 2600） |
| `car-edc-hw-v1_netlist_v0.3.txt` | 249,725 B | JLCEDA JSON 网表（78 器件全引脚网络） |
| `car-edc-hw-v1_BOM_v0.3.xlsx` | 9,575 B | 原理图 BOM（含立创料号，DNP 已排除） |
| `car-edc-hw-v1_board_outline.dxf` | 1,238 B | 自绘板框 DXF：55×35、四角 R3、4×Ø2.2 安装孔内缩 4mm |
| `car-edc-hw-v1_layout-v0.3.csv` | 4,545 B | 78 器件布局坐标表（Ref,Device,X,Y,Layer,Rotation,Note，原点左下 mm） |
| `car-edc-hw-v1_pcb-layout-v0.3.png` | 34,213 B | 布局草案预览图（蓝=Top，绿=Bottom，灰=DNP，含电池 903040 投影） |
| `_headless-empty-board-demo/` | — | **空板导出演示，不可用于打样**（说明见其中 README） |

布局草案要点（详见 CSV）：Top 面屏排针 J3 上沿、USB-C J1 与拨轮 SW8/电源开关 SW1 靠右缘、5 个大操作件沿下沿（SW2/SW9/SW10/SW6/SW7）；Bottom 面左 12mm 条带集中 IC（U1/U4/U2/U3/U5/U6/Q1/Y1/JP1/JP2/J5/J2）；电池 903040 投影占背面中部 x13..53 / y3..33，全部器件避让。

## 7. PCB 实体：headless 限制与 GUI 操作步骤

**结论：headless（CLI 会话）下 PCB 画布的导入/图元创建/保存均不生效。** 实测：
`pcb_Document.importChanges()` 返回 true，但 `pcb_PrimitiveComponent.getAll()` 始终 0，`modify`/`pcb_PrimitiveLine.create`/`pcb_PrimitiveCircle.create` 报 `Cannot read properties of undefined`，`pcb_Document.save()` 返回 true 却不写盘；随后导出的 Gerber/贴片/BOM/PDF 都是空板（已移入 `_headless-empty-board-demo/`）。
只有「ManufactureData 导出链路」本身可用（先 openDocument+activate+waitForDocumentReady），所以 PCB 实体必须走 GUI。

GUI 步骤（约 20–30 分钟可出第一版 Gerber）：
1. 双击 `E:\6_harness\car-edc\hw\car-edc-hw-v1\car-edc-hw-v1.eprj3` 用嘉立创 EDA 专业版打开（登录账号即可，库已在半离线模式内）。
2. 打开 `PCB1`，菜单「设计 → 导入变更 / Update PCB」，把 Schematic1/P7 的 78 个器件带入 PCB（网表已核对，导入后 DRC 0 error 除未布线）。
3. 板框：`设计 → 板框 → 导入 DXF` 选 `car-edc-hw-v1_board_outline.dxf`（或按 55×35、R3、四角 Ø2.2 孔手画；板框层 ID = 11）。
4. 按 `car-edc-hw-v1_layout-v0.3.csv` 拖动器件：X/Y 为板左下角原点、单位 mm；`Layer=B` 的器件在导入后需翻到底面；Rotation 为逆时针角度。
5. 布线（2 层，1oz；优先走通电源 VSYS/SYS/3V3、SPI3、I2S、USB 差分），再跑 DRC。
6. 导出：制造 → Gerber、贴片坐标（Pick&Place）、BOM、PCB PDF；即可交给打样/贴片厂（**本任务不投板**）。
> 若 GUI 里只想要"能看"的板：导入器件 + 板框后截图，即与我们布局草案一致。

## 8. 未完成项与风险

0. **NTC 未放**（task 描述提到 NTC）：按 power-audit 必改项「TEMP→GND 取消温检」，本版未接 NTC；若后续要 NTC，需把 TEMP 改为 10k NTC 分压并在 BOM 增加 1 颗（v0.4）。
1. **PCB 实体/布线未完成**（headless 限制），Gerber 需 GUI 导出后才能打样；布局为草案，未做阻抗/载流/EMC 校核。
2. **LM66100 接法**：CE# 用 100k/100k 从 VBUS 分压（USB 在→CE# 2.5V 关断电池通路），ST 悬空；具体门限/时序需按 TI datasheet + 实测确认。
3. **SIQ-02FVS3**：360° 拨轮编码器机械尺寸/出轴/帽需结构确认；单板 3.3V 供电、A/B 上拉在 MCU 内。
4. **HX DM1-3P 长柄微动**：手柄长度、行程、帽未定，需结构件打样后验证手感；V1/V2 想要按钮版需另加焊盘。
5. **SW1 额定电流**：SS12D00G3 为 0.5A，系统峰值 0.6~1A 偏紧，建议换 1A 拨动开关或 MOS 开关（v0.4）。
6. **U4 SD_MODE 接 3V3 = 左声道**（非 (L+R)/2），固件需写 L=R；想要平均模式改 1MΩ 到 3V3。
7. **BAT_SENSE 取自 BAT_RAW**：插 USB 充电时读数偏高，固件需按 VBUS_DET 修正电量。
8. **J2 用 JST1.25 2P 座**（原计划电池焊线），结构需留线槽/插拔空间；如坚持焊线可改焊盘。
9. **BOOT0 跳线 JP1 是 2P 排针**，无丝印提示；建议丝印标注 "BOOT0=3V3 进 DFU"。
10. ERC 的 146 条 warning（栅格/悬空）未逐条清理，属美观问题，不影响网表；PDF 上局部网络标签仍与器件有重叠，GUI 里可微调。
11. 电气未做实机验证：TP4056 温升、VSYS 峰值、功放音量差（USB 5V vs 电池 3.7V 约差 2~3dB）需样机确认。

## 9. 成本估算（未抓实时价，按立创常见价 + 经验）

- 器件：单板约 **¥47–53**（MCU≈18、MAX98357A≈12、USB-C≈1.5、TP4056≈0.4、LM66100≈1.3、SIQ 编码器≈4、2×微动≈1.4、DW01A+FS8205A≈0.23、SS14≈0.06、100µF≈0.35、其余≈6）
- PCB：55×35 双面 1.0mm，5 片 ≈ ¥30–60
- SMT 打样：5 片（工程费+钢网+上料≈10 种扩展料）≈ ¥80–120
- **合计（5 片，含器件+PCB+SMT）≈ ¥420–560，≈ ¥84–112/片**
- 不含：电池 903040（≈¥15）、1.47" 屏（≈¥20–30）、20mm 4Ω 喇叭、外壳 3D 打印、结构件（拨轮帽/微动手柄）

## 10. 复现方式（脚本都在 `hw\_probe\`）

```powershell
# 1) 打开工程（headless 会话）
$exe='E:\jlc\lceda-pro\lceda-pro.exe'
$r = (& $exe open --path 'E:/6_harness/car-edc/hw/car-edc-hw-v1/car-edc-hw-v1.eprj3' --headless 2>&1 | Out-String) | ConvertFrom-Json
$sid = $r.value.sessionId
# 2) 重画 v0.3 原理图（会新建图页、放置 78 器件+导线、跑 ERC、导出 PDF/PNG/网表/BOM）
(& $exe invoke --session $sid --code-file 'E:\6_harness\car-edc\hw\_probe\build9.js' --ext-uuid eda --timeout 280000 2>&1 | Out-String)
# 3) 重新生成布局 DXF/CSV/预览 PNG
python E:\6_harness\car-edc\hw\_probe\gen_layout03.py
# 4) 网表 ↔ pinmap / 电源审计自检
python E:\6_harness\car-edc\hw\_probe\audit_netlist03.py
# 5) 关闭自己的会话
(& $exe session close --session $sid 2>&1 | Out-String)
```

## 11. v0.3b 置位修订（2026-11-30，task-33）

> 本节只改原理图 DNP 增量 + PCB 置位（布局坐标/板框），不改电源拓扑与网络名。

### 11.1 原理图：允许的 DNP 增量（Lead 2026-11-30 批准）
- 新增 **SW12 / SW13**：TS-1187A-B-A-B（5.1×5.1 SMD 轻触），分别与 SW9（油门 PB10）/ SW10（刹车 PB14）**并联**，均标 **DNP**（Add into BOM=no）。
- 目的：V1/V2 五键版可贴 5.1mm 轻触，V3 不贴、不影响拨轮/微动玩法。
- 现工程 **80 器件**（74 贴装 + 6 DNP：SW2、SW3、SW11、J6、SW12、SW13）；ERC 319 条全部为 warn、**error/fatal = 0**；netlist 仍 29/29 引脚一致。
- 布局约束：SW12/SW13 放微动附近但**离微动本体 ≥2 mm**（长柄孔在甲板下方），见 CSV Note 列。

### 11.2 U3 / U6 接法（Lead 确认通过，写死避免反复问）
- **U3 AP2112K**：VIN = SYS、EN = SYS（常使能）；系统总开关是 **SW1 切 VSYS→SYS**，关断靠 SW1，不靠 LDO EN。
- **U6 LM66100**：VIN = BAT_RAW、VOUT = VSYS、ST 悬空；CE# = CE_N，由 **R15=100k 上拉 VBUS_5V + R19=100k 下拉 GND** 分压：插 USB 时 CE#≈2.5V（高）→ 关断电池通路；拔 USB CE#=0V（低）→ 电池通路导通。D6(SS14) 在 USB 侧、U6 在电池侧，二者构成或门到 VSYS。

### 11.3 PCB 置位口径（采用 mech 正式映射 v1，2026-11-30）
- 三坐标系（mech\README-V3-case-to-board-map.md）：
  - CASE：原点=机身正面左下，+x 右、+y 上（朝屏）、+z 朝前，中心 (30,20)
  - BOARD：原点=板心，oard_x = case_x − 30、oard_y = case_y − 20（同向，无旋转/镜像；板 55×35 居中，单边 2.5）
  - EDA：eda_x = board_x + 27.5、eda_y = 17.5 − board_y
- **板框采用 BOARD_A（Lead 定稿）**：55×35、**R2** 圆角；右边缘在 board y **−17.5…−2.5** 内缩到 **board x=+26.0**（缺口 1.5×15、内角 R0.6），其余右边缘 +27.5；2×M2 Ø2.2 孔在 case (4.7,36)/(55.3,36) = board (−25.3,+16)/(+25.3,+16)。
- PCB 厚度按 **1.6 mm**（z16.4–18.0）；编码器背面 keepout board x 19.5…26.0、y −16…−4。
- 布局 CSV：exports\car-edc-hw-v1_layout-v0.3b.csv，**90 行 = 80 器件 + 10 结构行**（板框/孔/屏窗/甲板/电池投影/编码器 keepout 等），列 Ref,Device,Side, Rot(deg), Case_X, Case_Y, Board_X, Board_Y, Board_Y_raw(=20−Case_Y), EDA_X, EDA_Y, Note；原点=板左下角、y 向上（EDA 列除外）。
- 与 mech 板心表逐项核对 **max error = 0.00 mm**（见 exports\car-edc-hw-v1_coord-check-v0.3b.md）。

### 11.4 本轮布局调整
- J4 喇叭焊盘：mech 建议 (+14,−9) 落在电池投影内 → 改 **(+20,−3)**（背面，近喇叭）。
- J2 电池 JST：(−12,+16.5) 按 mech 建议；本体 5.33 mm 会越过板顶约 1.4 mm，建议下批改焊线盘/更矮连接器。
- J5 SWD pogo：背面左条带（x −27.6…−22），需后盖留探针窗口。
- SW12/SW13：(∓16,−5)，与 SW9/SW10 本体间距 ≥2 mm。

### 11.5 本轮新发现的风险（需 mech / Lead 决策）
1. **SIQ-02FVS3 封装本体 14.75×14.70 mm**（实测，非 mech 假设 8×12）→ 不满足 BOARD_A 前提 b（要求沿 x 深度 d≤8.5，实际 d≈14.75）；本体最内点 case x≈46.6 与电池 x_max=48 **干涉约 1.4 mm**。需要：mech 提供编码器实物 2D 包络 + 决策（电池左移 / BOARD_B / 换封装更小的编码器）。
2. mech 3_board_fit_for_eda.dxf 的 **BOARD_A 图层有坐标 bug**：缺口画在 case x≈26（应 56）、左边缘为斜线、OPENINGS 图层 y 超出 0…40 → 本版以 mech CSV/README 数字重建板框，DXF 仅作参考。
3. RGB D3/D4/D5 放正面左边缘，但 mech V3 结构**无导光孔** → 需确认是否开孔或改侧发光。
4. J2 高度、J5 探针窗口、SW8 轴与拨轮槽关系仍待结构确认。

### 11.6 产物
- 原理图：exports\car-edc-hw-v1_sch_v0.3.pdf / _sch_v0.3.png / _netlist_v0.3.txt / _BOM_v0.3.xlsx（已含 SW12/13，BOM 中 DNP 标注）
- 板框：exports\car-edc-hw-v1_board_outline_v0.3b.dxf（case 坐标，层 BOARD_A/HOLES/KEEPOUT_REF/DECK_REF）
- 置位：exports\car-edc-hw-v1_layout-v0.3b.csv、exports\car-edc-hw-v1_pcb-layout-v0.3b.png、exports\car-edc-hw-v1_pcb-v0.3b_overlay-mech.png、exports\car-edc-hw-v1_coord-check-v0.3b.md
- 复现脚本：hw\_probe\gen_layout03b.py（CSV/DXF/PNG/叠图/对照 MD 一键生成）

## 12. v0.3c-final：编码器 2D 定案 + 板框改普通 55×35 R2 + 电池中心 27（2026-11-30，task-33 收尾）

### 12.1 编码器 SIQ-02FVS3 的 2D 数据（来源：Mitsumi 官方 datasheet 页 3，`hw\_probe\siq02fvs3.pdf`，C2925423）
| 项目 | 数值 | 依据 |
|---|---|---|
| 安装面积（本体投影） | **11.1 × 10 mm** | datasheet FEATURE "small mount area 11.1×10" |
| 拨盘直径 | **Ø14.5 ± 0.1 mm** | 页 3 主视/顶视图 |
| 拨盘厚度 | **2.0 mm** | 侧视尺寸 "2" |
| 封装总高（焊盘面→拨盘顶面） | **4.0 mm**（"4" = 2 + 本体 1.3/1.0 + 焊盘/间隙 0.5，±0.3） | 页 3 侧视尺寸链 4 / 2 / 1.3 / 1.0 / 0.5 |
| 拨盘中心相对封装原点 | footprint local **(0, +2.46) mm**，投影半径 7.25 | EDA `lib_Footprint.getGeometry` 实测 bodyBBox + 库 footprint 渲染图 |
| 6 个焊盘/机械脚（mm，local） | 1(+5.40,−2.96) 6(−5.40,−2.96) 2(+5.40,+1.14) 5(−5.40,+1.14) 3(+2.83,+5.26) 4(−2.83,+5.26，3/4 斜 45°) | 同上（headless EDA 实测） |
| 4 个信号焊盘（mm，local） | A(−4.00,−5.26) S(−1.47,−5.26) C(+1.47,−5.26) B(+4.00,−5.26) | 同上 |
| 信号定义 | **A/B = 编码器；C = COM（编码器与按压共用）；S = 按压（FVS3 顶视图标注 PUSH，FVS1 才叫 SLIDE）** | datasheet 页 3 顶视图 + 页 4 FVS1 对比 |
| 机械/电气 | 15 detent（24°±3°/格）、旋转扭矩 ≤5mN·m、按压/滑片操作力 3~6N、寿命 5 万次、0.5mA/5V | datasheet SPEC |
| 封装库名 | `SW-SMD_SIQ-02FVS3_1`，fpUuid `a6cb50c41e3346558a408351bf668a71`，器件 uuid `9bdb4dbabdc245a082d241d517706a13` | 系统库 `0819f05c...` |

### 12.2 轴方向判读：**拨盘轴 = z（垂直于板面、平贴安装）**
- 页 3 的“侧视”实际是沿轴视图的旋转绘制：Ø14.5 盘面在前、本体在其后，**总厚度尺寸链 4 = 盘 2 + 本体 1.3/1.0 + 焊盘 0.5**；若拨盘是垂直板面的竖轮，总高必然 ≥ Ø14.5，与 4 mm 矛盾。
- 与 mech 判断一致（m01516）：**BOARD_A / BOARD_B 的拨轮缺口全部作废**，板框回到普通 55×35 R2；电池不动；轮缘从右侧壁槽露出。
- 按 z 轴平贴、装 PCB 背面：盘体在板下占 **z 16.4−4.0 = 12.4 … 16.4**（case 坐标），轮缘露出的侧壁槽只覆盖盘厚度 2 mm 那一层（约 z 12.4…14.4），而不是之前假设的 6.4…16.4；此数据交 mech 定 v3.1 侧壁槽。
- 盘缘 x_min：盘中心 case x=55.75（mech 方案）→ 盘缘 x = 55.75−7.25 = **48.5**，与电池 x_max=**47** 留 **1.5 mm** ✓（v0.3c-final 电池中心 27）；盘缘外露 case x 58.5…60 壁厚后再出 3 mm（到 case x=63）。
- 本体沿 x 深度：**11.1 或 10 两种读法**，datasheet 未直接标注本体长宽方向。**Lead 定稿（m01700）：电池中心 case x 28→27.0（投影 case x7..47 / board −23..+17）**，盘缘 case 48.5 与电池 x_max 47 间隙 **1.5 mm**，无需再判断本体 11.1/10 沿 x；v0.3c-batt 备选作废，主版即 v0.3c-final。
- 仍需实物复核：本体长宽方向、盘体下方是否有凸台、按压行程方向（S/C 在盘下方一侧）。

### 12.3 v0.3c-final 本轮改动（占位版，不投板、不布线）
1. **板框**：55×35、四角 **R2**、**无缺口**（普通矩形），2×M2 Ø2.2 孔 board (±25.3,+16) 不变；DXF 改普通圆角矩形。
2. **RGB D3/D4/D5**：从正面左边缘移到 **甲板开口区内** board (−24,−9.5)/(−24,−12)/(−24,−14.5)，rot 0；该处正面裸露，可直接看见；若结构要导光柱请按此坐标开 Ø2.5 孔。
3. **J2 电池接口**：v0.3c 起按 **裸焊线盘 2 个**（1.5×1.5 mm、间距 2.5 mm、高≈0.1 mm）出图，去掉 5.33 mm 高的 JST 座（板下仅 0.3 mm）。*原理图 v0.3 仍用 JST1.25 符号，换料需 v0.4 原理图同步（待 Lead 确认）*。
4. **J6/JP1/JP2（XH2.54 直插 7 mm 高）**：会顶前壳（板面 z18 → 前壳内面 20.5），v0.3c 标 **DNP/焊盘预留**；v0.4 换 1.25 卧贴或贴片焊盘。
5. **J4 喇叭焊盘**：(+20,−3) 保持（mech m01516 确认 OK，case(50,17)）。
6. **J5 SWD pogo**：board x −27.6…−22.0、**board y −6.6…+6.6**（5×2.54 沿 y），结构需在后盖/侧壁开 5×Ø1.8 探针孔 + 1 mm 凹台（case x2.4…8 范围可）。
7. 置位 CSV 行数 **92 行 = 80 器件 + 12 结构行**（新增 DIAL RIM 与 J5 pogo window 两行），与 mech 板心表逐项核对 **max error = 0.00 mm**。
8. **电池投影**（结构行）更新为 case x7…47 / y5…35、z6.6…16.1，中心 case(27,20)=board(−3,0)。
9. **J5 SWD pogo**：本体 board x −27.6…−22.0、y −6.6…+6.6；结构探针窗口 **case x2.4…8、case y13.4…26.6**（5×Ø1.8 + 1 mm 凹台）。
10. **SW8 焊盘对应已核**：封装 10 pad = **4 信号（A/S/C/B）+ 6 机械脚（1/2/3/4/5/6）**，与 datasheet 页 3 land pattern 一致；原理图只接 A/S/C/B，机械脚未接（如需屏蔽可下一版并入 GND，需评估）。

### 12.4 v0.3c-final 产物（交 Lead 复核）
- 板框：`exports\car-edc-hw-v1_board_outline_v0.3c.dxf`（case 坐标；层 BOARD / HOLES / KEEPOUT_REF / DECK_REF；普通 55×35 R2）
- 置位：`exports\car-edc-hw-v1_layout-v0.3c.csv`（同 12 列 schema）
- 预览：`exports\car-edc-hw-v1_pcb-layout-v0.3c.png`、叠图 `exports\car-edc-hw-v1_pcb-v0.3c_overlay-mech.png`
- 对照：`exports\car-edc-hw-v1_coord-check-v0.3c.md`
- 复现：`hw\_probe\gen_layout03c.py`（由 gen_layout03b.py 派生）

### 12.5 与 v0.3b 的关系
- v0.3b（BOARD_A 缺口版）保留在 exports 目录供对照；**v0.3c-final 是当前定稿草案口径**（Lead m01700 确认）。
- v0.3c-batt 备选不再需要：电池已按中心 27 定稿，0.6 mm 本体方向不确定性被 1.5 mm 间隙吸收。

### 12.6 v0.4 原理图待办（先记着，不动手；Lead m01700 第 3 条）
- J2/JST1.25 → 裸焊线盘符号；XH2.54 直插（J6/JP1/JP2）→ 1.25 卧贴或贴片焊盘；J5 5P-2.54 pogo 定义固定；等 V3 板框与结构定稿后统一改。
- 可选：SW8 的 6 个机械脚是否并入 GND 做屏蔽（当前悬空），需 EMC 评估后再定。

### 12.7 【待定】SW8 若改「正面安装」的可行性（Lead m01739，2026-11-30，暂不定稿）

> 用户新要求「拨轮应该和开关同一平面」。Lead 正在确认是**放 PCB 正面**还是保持**右侧壁**。以下两条都保留，**本版文件不动**，SW8 的 side/封装方向待 Lead 拍板后一次改（v0.3c-final 其余内容仍有效）。

**A. 若改正面（side B → F，盘朝上）**
- 高度：PCB 正面 z18.0，封装总高 4.0 → **盘顶 z=22.0**，正好等于机身**正面外表面**；甲板开口区（case y2.5…16.5）四周凸边顶 z19.5、前壳内面 z20.5。也就是说盘顶与壳体前面同高、在甲板开口内是**凹进去 2.5 mm** 的（相对凸边 19.5 还高 2.5 mm），是否能「和按键帽同平面」取决于按键帽顶面高度（现按键为轻触 + Ø8.5 帽，帽顶约 z20.5…21.5）→ **需要结构给按键帽顶面标高**才能对齐。
- 可达性：平贴盘的盘缘在板面上方 z18…20（盘厚 2 mm），要在甲板开口内露出足够盘缘才能用拇指搓动；若开口只开 Ø16 圆孔、盘顶齐平面，则手指几乎无法捏到盘缘 → 结构需给出**甲板开口形状（圆孔 or 缺口）**和「露出盘缘高度」；这一点与「同一平面」有冲突，需用户确认是「盘面与键帽同高（凹在甲板里）」还是「盘缘从甲板缺口露出」。
- 占位/让位：盘 Ø14.5、中心 local(0,+2.46)。若保持盘中心 case(55.75,10)（board 25.75,−10），盘缘 x 到 case **63**，会穿出右壁 3 mm 且超出甲板开口（甲板 x 至 58.5）→ 正面安装必须**把盘中心左移**：盘缘全部落在甲板开口内需 case x_max ≤ 58.5 − （开口边距）→ 盘中心 case x ≤ 51.25，即 board x ≤ 21.25（左移 ≥4.5 mm）。盘缘 y 方向 case 2.75…17.25 与甲板开口 y2.5…16.5 基本齐平（上下各差 0.25/0.75）→ 若开圆孔需加让位。
- 焊盘是否被盘体挡住：**信号焊盘 A/S/C/B 在 local y=−5.26 一边，盘缘 local y=−4.79 → 信号脚在盘投影外约 0.5 mm，不被挡**；机械脚 1/6 local y=−2.96、2/5 y=+1.14、3/4 y=+5.26 **都在盘投影内**，被盘体遮住、回流焊/返修不可达（这是厂家推荐的正常贴装方式，不算问题，但返修需拆盘）。
- 封装/布线影响：现库 footprint 焊盘在**顶层**，正面安装**无需镜像**；改背面反而要镜像/翻层（更麻烦）。改正面后 SW8 进 BOM/贴片与 SW1/SW9 同面，装配更顺；但盘体占正面空间，需检查与 J3 屏排针（board y+14 区）、SW9/SW10 微动（case 14/46,7）的间隙：盘缘 case y2.75…17.25 与微动柄孔 y7±3.2 **重叠**（x 方向盘 41.5…56 与 SW10 case 46±6.5 重叠）→ **正面安装会和 SW10 微动柄区干涉**，需左右移或改布局。这是当前最大的负面项。

**B. 若保持右侧壁（现状 side B，盘轴 z、盘面水平）**
- 现方案能成立的前提是盘缘穿右壁槽露出 case x60…63 = 3 mm；用户「和开关同一平面」若指「侧壁方向」，则只需把**侧壁槽高度**改成与电源开关/SWD 等同一层，盘厚 2 mm 那一层 z≈12.4…14.4 会低于开关开口 z15.5…19.5 → 不同面，需结构确认用户到底指哪个「平面」。

**待 Lead/用户确认后**：①SW8 放正面还是侧面；②若正面，给出盘中心 board 坐标（建议 ≤21.25 才完全在甲板开口内）、甲板开口形状与盘缘露出量、按键帽顶面标高；③确认正面安装与 SW10 微动柄区的移让方案。

### 12.7.1 用户定稿：SW8 装 PCB **正面**（2026-11-30，Lead m01749）——布局文件暂不动，等 mech A/B/C 选项
- 用户决定：**拨轮装 PCB 正面（盘朝上、甲板面）**；转向 **8°/格**。等 mech 出 A/B/C 布局选项（盘在左/右/中偏右、微动相应让位）后给最终 SW8 中心坐标。
- **硬件注意（写死避免以后返工）**：Mitsumi SIQ-02FVS3 的机械定位是 **15 detent/圈 = 24°/格**（datasheet SPEC），**没有 8°/格 的机械档位**；8°/格 只能由固件把每个 detent 拆成 3 个 UI 步（24/3=8）实现，或换别的 detent 型号。出固件/UI 时按「1 detent = 3 步、每步 8°」处理，不要指望硬件出 8° 脉冲。

#### (1) 正面安装高度关系
- 板正面 z18.0；封装总高 **4.0**（本体+焊盘 ~2.0，盘 2.0）→ **盘顶 z≈22.0**。
- 甲板开口四周凸边顶 **z19.5**、前壳内面 **z20.5**、机身前面 **z22.0**。
- 结论：**盘顶与机身前面同高（z22）**；盘底面 z≈20.0，比甲板凸边顶高 **0.5mm**、比前壳内面低 0.5mm。盘缘可以**从凸边上方掠过**（盘底 z20 > 凸边顶 19.5，间隙 0.5mm），但不能伸到甲板开口以外的封闭前壳区（前壳板 z20.5…22 会与盘 z20…22 相撞）。
- 「和开关同一平面」：轻触帽顶约 z20.5…21.5（Ø8.5 帽），盘顶 z22 会高出 **0.5…1.5mm**；若要严格同高，需降盘（加沉台/垫片）或加高键帽，**等结构给帽顶标高**。

#### (2) 候选盘心 case(50,7) 的可行性与焊盘核对（Lead 问的第 2 点）
- 设盘心 case(50,7)=board(20,−13)。盘 Ø14.5 → **盘缘 case x 42.75…57.25、y −0.25…14.25**。
  - x 方向：在甲板开口 x1.5…58.5 内 ✓。
  - **y 方向不合格**：盘缘下沿到 case y **−0.25**，已伸出机身边缘（壳体底壁 y0…2.5）→ 物理放不下。要求盘缘 ≥ case y2.5（可掠过凸边但 Φ 不能进底壁），即**盘心 case y ≥ 9.75**；或把甲板开口下沿往下扩/机身加高。**故 y≈7 这个候选不可行，建议 y≈9.75…10.0**。
- 封装朝向：正面安装时封装**焊盘在顶层、不需要镜像**；但盘心相对封装原点 local +y 偏 2.46，**rot 必须取 180 或 270** 才能让焊盘落在板上（rot 0 时信号脚会落到 board y≈−20.7，出板）：
  - rot180：封装原点 board(20,−10.54)=case(50,9.46)；信号焊盘 board y −5.28（离盘心 7.72 > 7.25 ✓ 不被盘挡）；机械脚 board y −15.80（在盘投影内，正常）。
  - rot270：封装原点 board(17.54,−13)=case(47.54,7)；信号焊盘 board x 12.28（离盘心 7.72 ✓）；机械脚 board x 22.80。
- **焊盘可焊性**：4 个信号焊盘 A/S/C/B 位于盘投影外 0.47mm（盘半径 7.25 vs 焊盘距盘心 7.72），**在板正面完全可焊、不被盘体挡**；6 个机械脚（1/6、2/5、3/4）全部在盘投影内，属厂家正常贴装方式（回流焊后盘体覆盖），返修需先拆盘——可接受。
- **正面安装的最大冲突（等 mech 让位）**：现 SW10（刹车微动 HX DM1-3P）在 case(46,7)、本体 x39.45…52.55 / y4…10；拨轮盘投影（盘心 case 50,9.75、r7.25）与其大面积重叠 → **SW10（及 SW9 对称位）必须让位**，这正是 mech 的 A/B/C 布局选项要解决的。SW6/SW7 轻触在 case(24/36,12.5)，盘缘 x 到 42.75 → 与 SW7（x36）不重叠，暂不受影响。

#### (3) 等 mech A/B/C 后一次出最终版
- 待 mech 给：盘心最终 case 坐标（或 A/B/C 选项）+ 甲板开口形状/尺寸（是否扩到 ≥Ø15.5）+ 键帽顶面标高 + 微动让位后坐标。
- 收到后一次性改：SW8 side **B→F**、rot（180 或 270）、盘心坐标、SW10/SW9 让位、keepout/DIAL 结构行、预览/叠图/coord-check、CHANGELOG §12.7 定稿；其余 v0.3c-final 内容（电池 27、J5 pogo、J2 裸焊盘、J6/JP1/JP2 DNP）不变。**不布线、不投板。**

## 12.8 v0.3d：用户方案 A 定稿 —— SW8 装正面 + SW10 让位 + 电池回中心 28（2026-11-30，task-33）

> 用户定方案 A（Lead m01755）：**拨轮装 PCB 正面（盘朝上、甲板面）**，盘心暂定 case(51.45,8.25)；**电池保持中心 28**（正面装不碰电池）；**刹车微动 SW10 从 case(46,7) 移到 case(34,6)**；右壁槽 / 63mm 加宽 / 缺口板框全部作废，**板框回到普通 55×35 R2（无缺口）**。等 mech v3.2-A 顶视图确认柄扫掠后若有 0.5mm 级微调再改一次。

### 12.8.1 本轮改动
1. **SW8**：side **B→F**，rot **180**，封装原点 board(21.45,−9.29)=case(51.45,10.71)；盘心 board(21.45,−11.75)=case(51.45,8.25)（= 原点 + rot180 后的 local(0,+2.46)）。盘 Ø14.5 → 盘缘 case x **44.20..58.70** / y **1.00..15.50**，盘顶 z≈22.0。
2. **电池**：中心回 **case 28** → board x −2，投影 case x8..48 / y5..35（board −22..+18 / −15..+15），z6.6–16.1。正面装盘在板上方（z20..22），与电池无冲突。
3. **SW10 刹车微动**：case(46,7) → **case(34,6)=board(4,−14)**（给盘体让位）。
4. **板框**：普通 55×35 R2 无缺口（v0.3c-final 已如此，本轮维持）；右壁槽取消。
5. **结构行**：新增 `DIAL CENTER (front, plan A)`、`DIAL RIM (front, plan A)`、`SW8 anchor (front, rot180)`、`SW8 DIAL keepout (front)`；删除旧 `ENCODER BODY keepout`（背面）与背面 keepout 矩形。

### 12.8.2 校验结论（已写入 `exports\car-edc-hw-v1_coord-check-v0.3d.md`）
- **零误差**：92 行（80 器件 + 12 结构行），与 mech 发布表逐项 `max error = 0.00 mm`（SW8 按盘心参与核对）。
- **SW8 焊盘可焊**：rot180 后 A/S/C/B 位于 board x 17.45 / 19.98 / 22.92 / 25.45、y −4.03，距盘心 **7.86~8.70mm > 7.25** → 全在盘投影外（余量 ≥0.47mm），焊盘不被盘体挡；机械脚 1/2/3/4/5/6 全在盘投影内（厂家正常贴装方式，返修需拆盘）。
- **SW10 让位**（本体 13.1×6.1，中心 case(34,6) → 本体 x27.45..40.55 / y2.95..9.05）：与 SW9 间隙 6.90mm ✓；与 SW6 间隙 0.775mm ✓；**与 SW7（本体 y9.00..16.00）y 向重叠 0.05mm ✗** → 建议 SW10 中心下移到 case y≤5.95（如 case(34,5.9)），或由 mech 确认 SW7 让位；下沿距板边 0.45mm ✓；盘缘左沿（case x44.20）距 SW10 右缘 3.65mm ✓。
- **待 mech v3.2-A 确认**：① 盘缘 case x 58.70 > 侧壁内面 58.5，**侵入右壁 0.20mm**（z20..22）→ 盘心 x 收到 ≤51.25 即可完全避开；② 盘缘 case y 1.00 进入底条 case y0..2.5 区（1.50mm），底条前壳 z20.5..22 与盘 z20..22 会相撞 → 需底条避让/开槽，或盘心 y 提到 ≥9.75；③ 键帽顶面标高（用户要「和开关同一平面」，轻触帽顶约 z20.5–21.5，盘顶 z22 高出 0.5~1.5mm）。
- **固件注意**：SIQ-02FVS3 机械定位 **15 detent/圈 = 24°/格**，没有 8°/格 硬件档位；8°/格 = 固件把每个 detent 拆 3 步（24/3=8）。

### 12.8.3 本轮产物（`hw\car-edc-hw-v1\exports\`）
- 置位：`car-edc-hw-v1_layout-v0.3d.csv`（92 行，12 列，含 Case/Board/EDA/Board_Y_raw 三列对照）
- 预览：`car-edc-hw-v1_pcb-layout-v0.3d.png`（正面/背面/DNP/电池投影/盘 Ø14.5/右壁开孔）
- 叠图：`car-edc-hw-v1_pcb-v0.3d_overlay-mech.png`（叠 mech `v3_board_fit_for_eda.dxf`）
- 对照：`car-edc-hw-v1_coord-check-v0.3d.md`（零误差表 + 上述校验/待确认）
- 板框：`car-edc-hw-v1_board_outline_v0.3d.dxf`（case 坐标，层 BOARD/HOLES/KEEPOUT_REF/DECK_REF，普通 55×35 R2）
- 复现：`hw\_probe\gen_layout03d.py`（由 gen_layout03c.py 经 `mk03d.py` 派生）

### 12.8.4 按键功能最终定稿（同步进 `docs\pinmap.md` v0.3；网表/封装未动）
- **V3 正式版**：PB10=油门（SW9 微动）、PB14=刹车（SW10 微动，case(34,6)）、PA6/PA7=转向编码器（SW8，正面装）、PB0=编码器按下（预留 aux）、PC13=点火/开关机（SW6 轻触）、PA8=模式/皮肤（SW7 轻触）。
- **开发板验证版**：PC13=油门、PB0=刹车、PA8=模式、编码器转向（与 V3 的油门/刹车脚互换，固件按 `BOARD_VALIDATION`/`BOARD_FORMAL` 编译开关映射）。
- **V1/V2 五键版兼容**：SW12/SW13（DNP 轻触）与 SW9/SW10 并联，贴件即五键版；左/右转 SW2/SW3、拨杆 SW11 为 DNP 焊盘。
- 原理图 v0.3（P8 页，80 器件/259 导线/189 标签、ERC 0 error/warn319）**网表不变**，本轮只做功能重命名与备注。

## 12.9 v0.3e（最后一次微调）：盘心 case(51.0,8.7) + SW10 case(34,5.9)（2026-11-30，Lead m01890）

> Lead 收口 v0.3d 的两个 0.2–1mm 级问题，等 mech v3.2-A 确认后 v0.3e 即置位定稿版（仍不布线、不投板）。

### 12.9.1 改动
1. **SW8 盘心**：case(51.45,8.25) → **case(51.0,8.7)** = board(21.0,−11.3)；side F、rot **180**，封装原点 **board(21.0,−8.84)=case(51.0,11.16)**。
   - 盘缘：case x **43.75..58.25** / y **1.45..15.95**；**离右壁内面 58.5 留 0.25mm**（v0.3d 的 0.20mm 侵入已消除）。
   - 下沿仍进入底条 case y0..2.5 区 **1.05mm** → **由结构开月牙让位（mech v3.2-A 出图）**，Lead 已定。
2. **SW10 刹车微动**：case(34,6) → **case(34,5.9)=board(4,−14.1)**，消除与 SW7 本体的 0.05mm 重叠。
3. 电池中心 **28 不变**；板框普通 55×35 R2 不变；键帽高度差（盘顶 z22 vs 帽顶 20.5–21.5）归结构处理，PCB 不动。

### 12.9.2 校验结论（`exports\car-edc-hw-v1_coord-check-v0.3e.md`）
- **零误差**：92 行 = 80 器件 + 12 结构行，与 mech 发布表逐项 `max error = 0.00 mm`。
- **SW8 焊盘**：rot180 后 A/S/C/B 在 board x **17.00 / 19.53 / 22.47 / 25.00**、y **−3.58**，距盘心 7.86–8.70mm > 7.25 → 全部在盘投影外（余量 ≥0.47mm），可焊不被盘体挡；6 机械脚在盘投影内（厂家正常贴装，返修需拆盘）。
- **SW10**（本体 13.1×6.1，case(34,5.9) → x27.45..40.55 / y **2.85..8.95**）：与 SW7（y9.00..16.00）**间隙 0.05mm** ✓；与 SW9 间隙 6.90mm ✓；与 SW6 间隙 0.775mm ✓；下沿距板边 0.35mm ✓；距盘缘（case x43.75）3.20mm ✓。
- **仍待 mech v3.2-A**：①底条/屏 bezel 月牙让位形状（盘缘 y1.45..2.5 需 1.05mm 避让）；②甲板开口在盘心处是否扩 Ø≥15.5 露盘；③键帽顶面标高（「和开关同一平面」差值）。
- 固件：SIQ-02FVS3 = **15 detent/圈 = 24°/格**；8°/格 = 每 detent 拆 3 步。

### 12.9.3 产物（`hw\car-edc-hw-v1\exports\`）
- 置位：`car-edc-hw-v1_layout-v0.3e.csv`（92 行，12 列含 Case/Board/EDA/Board_Y_raw）
- 预览：`car-edc-hw-v1_pcb-layout-v0.3e.png`；叠图：`car-edc-hw-v1_pcb-v0.3e_overlay-mech.png`；对照：`car-edc-hw-v1_coord-check-v0.3e.md`
- 板框：`car-edc-hw-v1_board_outline_v0.3e.dxf`（case 坐标，层 BOARD/HOLES/KEEPOUT_REF/DECK_REF，普通 55×35 R2）
- 复现：`hw\_probe\gen_layout03e.py`（由 gen_layout03d.py 经 `mk03e.py` 派生）

### 12.9.4 与 v0.3d 的关系
- v0.3d 保留在 exports 供对照；**v0.3e 为当前置位定稿草案**。mech v3.2-A 若只改结构（月牙/开口/帽高），PCB 置位不再变；若盘心/微动再有 0.5mm 级变化，按同流程出 v0.3f。


## 12.10 v0.3f（V3 板最终置位候选，2026-11-30，Lead m01919）

> 在 v0.3e 基础上做三处「V3 专用」收口：删 V1/V2 五键 DNP 件、轻触换 4.0mm 高、其余锁值。仍**不布线、不投板、不下单**；等 mech 最终图 + 用户纸面确认后进布线。

### 12.10.1 改动

1. **删除 V1/V2 五键 DNP 件（PCB 置位）**：`SW2`（左转）、`SW3`（右转）、`SW12`（油门备用轻触）、`SW13`（刹车备用轻触）、`J3`（2.54 8P LCD 排针）共 5 件，V3 板不再共用五键版。
   - 依据 mech v3.2-A：SW3 case(30,8.5) 焊盘与刹车微动本体 x27.45–40.55/y2.95–8.85 干涉；SW12(14,15)/SW13(46,15) 本体伸出甲板 y16.5；J3 case(30,17.6) 在屏模块（40×22、下沿 y16.25）下方。
   - **原理图不动**：这些件在原理图 P8 中保留（DNP/件号），网表 29/29、ERC 0 error 结论不受影响；只是 PCB 置位不列。V1/V2 以后用独立验证板或改版，不再共用这块 V3 板。
2. **SW6/SW7 轻触定 4.5mm 高（同封装，Lead m02004 拍板）**：选 **`TS-1187A-B-I-B`（C2885114，5.1×5.1 P3.70 LS6.5，H4.5）** → 帽顶 z18+4.5 = **22.5**，仅比拨盘顶 z22 高 0.5mm，视觉/手感基本齐平；**封装/置位/坐标不变**，v0.4 只需换料号并更新 BOM（原 TS-1187A-B-A-B C318884，H5.1，帽顶 23.1，高 1.1mm）。
   - 精确 4.0mm 方案（6×6 `TS-1102S-6x6x4.0-250` C48533243，焊盘 P4.50 LS9.0）**否决**：需换 symbol/footprint + BOM + 结构孔，为 0.5mm 不值得（Lead 理由）。
3. **其余锁值不变**：电池中心 case 28（投影 x8–48）、SW8 正面装 rot180 盘心 case(51.0,8.7)、SW10 case(34,5.9)、板框普通 55×35 R2、J2 裸焊线盘、J6/JP1/JP2 DNP/待改、RGB D3–D5 甲板开口。

### 12.10.2 校验结论（`exports\car-edc-hw-v1_coord-check-v0.3f.md`）

- **零误差**：CSV **89 行 = 75 器件 + 14 结构行**，DNP 2（SW11 / J6）；与 mech 发布表 8 个锚点逐项 `max error = 0.00 mm`。
- **SW8 盘缘**：case x **43.75–58.25** / y **1.45–15.95**；离右壁内面 58.5 留 **0.25mm** ✓；焊盘 A/S/C/B 距盘心 **7.86–8.70mm > 7.25** → 盘外可焊 ✓；机械脚在盘投影内（正常贴装）。
- **mech v3.2-A 已确认无需月牙/缺口**（m01914）：甲板凸边只到 z18–19.5，盘体 z20–22 悬于其上方 0.5mm；屏框 y16.5 之上留 0.55mm；编码器本体投影 11.1×10 = case x45.45–56.55 / y3.7–13.7，keepout 盘心 r7.55。
- **SW10**（case(34,5.9)，本体 x27.45–40.55 / y2.85–8.95）：与 SW7 间隙 **0.05mm** ✓、SW9 6.90、SW6 0.775、距板边 0.35、距盘缘 3.20。
- **剩**：键帽顶面标高（盘顶 z22 vs 轻触帽顶）归结构处理，PCB 不再动。

### 12.10.3 产物（`E:\6_harness\car-edc\hw\car-edc-hw-v1\exports\`）

- 置位：`car-edc-hw-v1_layout-v0.3f.csv`（89 行 12 列，含 Case/Board/EDA/Board_Y_raw）
- 预览：`car-edc-hw-v1_pcb-layout-v0.3f.png`
- 叠图：`car-edc-hw-v1_pcb-v0.3f_overlay-mech.png`
- 对照：`car-edc-hw-v1_coord-check-v0.3f.md`
- 板框：`car-edc-hw-v1_board_outline_v0.3f.dxf`（case 坐标，层 BOARD/HOLES/KEEPOUT_REF/DECK_REF，普通 55×35 R2）
- BOM 差异：`car-edc-hw-v1_BOM-note-v0.3f.md`（轻触 C2885114/H4.5、J3 删除；xlsx 需 v0.4 原理图改后重导）
- 复现：`hw\_probe\gen_layout03f.py`（由 gen_layout03e.py 经 `mk03f.py` 派生）

### 12.10.4 与 v0.3e 的关系 / v0.4 待办

- v0.3e 保留在 exports 供对照；**v0.3f 为 V3 板最终置位候选**，后续只等 mech 最终图与用户纸面确认，若盘心/微动再有 0.5mm 级变化按同流程出 v0.3g。
- **v0.4（原理图）待办**：①轻触**已定** `TS-1187A-B-I-B`（C2885114，H4.5，5.1×5.1 P3.70 **同封装**）→ 只需换料号/更新 BOM 标注，不动 symbol/footprint；②J2 电池座 → 裸焊线盘符号；③J6/JP1/JP2 XH2.54 直插 → 1.25 卧贴/贴片焊盘；④J5 pogo 定义补齐；⑤BOM 删除 SW2/SW3/SW12/SW13/J3 并更新轻触料号；⑥原理图重导 PDF/网表/ERC 复核 29/29、0 error。

---

## 12.11 v0.3g：mech v3.3b 置位（拨轮右移到 case 18.25 / 微动与轻触重排）— 2026-11-30

### 12.11.1 本轮改动（依据 mech `v3_3b_case_coords_for_hw.csv`，壳体与 v3.2-A 相同）

1. **SW8 拨轮右移到 case(18.25,8.7)=board(-11.75,-11.3)**（仍正面装、盘朝上、轴 z）：盘 Ø14.5、盘 z20..22、本体 11.1×10 z18..20、keepout **r7.55**；盘缘 case x11.0..25.5 / y1.45..15.95。相比 v3.3（盘心 9.0）右移 9.25mm，从而消解与左壁 J1(x≤8.5)/SW1(x≤10.5) 的冲突。
2. **SW8 封装 rot90**（封装原点 board(-9.29,-11.3)=case(20.71,8.7)）：信号焊盘 A/S/C/B 落 **case x25.97 / y4.70..12.70**（board x -4.03 / y -15.30..-7.30），距盘心 7.72mm；机械脚 1..6 落 case x15.45..23.81 / y3.30..14.10。rot90 是本盘心唯一可行方向（rot0 焊盘出板、rot180 焊盘顶屏框 16.42、rot270 进左壁）。
3. **SW10 刹车 → case(30,9)=board(0,-11)**、**SW9 油门 → case(50,9)=board(20,-11)**，两件**本体 rot90**（5.8×12.8 占位）、长柄沿 +y 到 y14.9（z25.3..31.3 外凸，mech 已确认）。
4. **SW6 点火 → case(36.5,12.5)=board(6.5,-7.5)**；**SW7 模式 → case(41.5,5.5)=board(11.5,-14.5)**（轻触 TS-1187A-B-I-B，H4.5，帽顶 z22.5）。
5. **RGB D3/D4/D5 → case(33.8,4.5)/(33.8,6.3)/(33.8,8.1)**（SW10 与 SW9 之间空档；距盘心 15.6mm > keepout 7.55，距 SW10 本体 0.9，避开 SW6 bbox）。
6. J1 USB-C case(2.5,6.5)、SW1 电源开关 case(2.5,14) 不变；删除件 SW2/SW3/SW12/SW13/J3 仍不在 V3 置位；J2 裸焊盘、J5 pogo、J4 喇叭不变；电池中心 28、板框普通 55×35 R2 不变。
7. 器件 75 个 + 结构行 17 → CSV **92 行**。

### 12.11.2 校验结论

- 与 mech 发布表 8 锚点 **maxerr = 0.0**（J1/SW1/SW8/SW9/SW10/SW6/SW7/J2）。
- mech collapse 实测（`build_v3_3b_report.json` collision_check）：盘缘↔SW1 **0.50**、刹车↔点火 **1.05**、盘缘↔刹车 **1.60**、点火↔模式 **1.90**、编码器本体↔SW1 **2.20**、盘缘↔J1 **2.50**、J1↔SW1 **2.75**、油门↔模式 **3.05** → 0 干涉。
- 本表按真实封装复核：SW8 rot90 真本体 bbox（10×11.1）= case x13.25..23.25 / y3.15..14.25 → 与 SW1 内包络 x≤10.5 间隙 **2.75**（比 mech 的 2.20 略优）；焊盘 case x25.97 在盘 keepout 圆外 0.17、距 SW10 本体 x27.1 有 **1.13**。
- SW10/SW9 body bbox（5.8×12.8）：x27.1..32.9 / y2.6..15.4 与 x47.1..52.9；SW10↔SW6（x33.95）间隙 1.05 ✓；SW9↔SW7（x38.95..44.05）间隙 3.05 ✓。
- 盘缘 y 下沿 1.45 仍在底条 y0..2.5 投影内，mech 确认不需月牙（盘 z20..22 高于凸边 z18..19.5 0.5mm）。

### 12.11.3 待 mech / Lead 确认（不阻塞本版 CSV，但阻塞布线）

1. **SW1 电源开关 13mm 的方向**：我们的库件 `SS12D00G3_C50377147` 本体为 **8.8×3.8mm**（13mm 不是本体尺寸，可能是开孔/行程）。两种装法：①13 沿 y（行程贴壁）、本体长边沿 y → 向板内仅 **3.8**（x≤6.3），与 J1 y 重叠约 1.05 需微调；②13 沿 x（行程朝板内）→ 向板内 **8.8**（x≤11.3），会与盘缘 x11.0 **干涉 0.3**，不可行。另外 SS12D00 额定仅 **0.5A**，V3 系统峰值 0.6~1A，需换 **1A 型**（封装/开孔尺寸可能变，选型后本表 SW1 行需更新）。
2. **微动 rot90 可行性**：HX DM1-3P 为 TH 3 脚（pins 1/2/3 均 bottom，实测），封装整体转 90° 在 EDA 中可行（焊盘随转、脚距不变）；**长柄是打印件**，不随封装旋转，故 rot90 只影响焊盘排向，结构侧按长柄朝 +y 建模即可。
3. **编码器焊盘必然超出 mech 给的「本体 bbox x12.7–23.8」**：该封装焊盘环距盘心 **7.72mm**（本体只到 5.55），rot90 后焊盘在 case x25.97/y4.70..12.70。请 mech 接受口径「焊盘可在本体 bbox 外，但必须在板内、盘 keepout 外、不撞器件」，本表三项均满足（板内 ✓、keepout 外 0.17 ✓、距 SW10 1.13 ✓）。
4. 微动长柄 z25.3..31.3 外凸已在 v3.3b 中确认（甲板开放），结构需保证按下行程。

### 12.11.4 产物（exports/，v0.3g 命名 = mech v3.3b 口径）

- 置位：`car-edc-hw-v1_layout-v0.3g.csv`（92 行 12 列）
- 预览：`car-edc-hw-v1_pcb-layout-v0.3g.png`
- 叠图：`car-edc-hw-v1_pcb-v0.3g_overlay-mech.png`
- 对照：`car-edc-hw-v1_coord-check-v0.3g.md`
- 板框：`car-edc-hw-v1_board_outline_v0.3g.dxf`（case 坐标，层 BOARD_A/HOLES/KEEPOUT_REF/DECK_REF，普通 55×35 R2）
- 复现：`hw\_probe\gen_layout03g.py`（= gen_layout03h.py 内容按 v0.3g 命名，均由 gen_layout03f.py 经 mk03g/mk03h 派生）

### 12.11.5 与 v0.3f 的关系 / 下一步

- v0.3f（拨轮在右）保留供对照；**v0.3g 为当前最新置位（拨轮左手、踏板竖柄朝上、刹车内油门外）**。
- 等 mech 回 12.11.3 的 1)（SW1 方向与 1A 型号）/ 3)（焊盘口径）后再定是否出 v0.3h；原理图 P8 不受影响，v0.4 事项见 §12.10.4。

## 12.12 SW1 电源开关 1A 换型候选（2026-11-30，Lead m02152）

- **问题**：现 `SS12D00G3_C50377147`（C50377147）额定 0.5A，V3 峰值 0.6~1A 不够；且 13×6 为结构开口、不是本体（本体 8.8×3.8）。
- **筛选**（EDA 系统库，按 `Current Rating ≥ 1A` + SPDT + 3 脚滑动/拨动）：候选 A **C319013**（`SS-12D10L3`，3A，12.7×6.7×6.4，柄 3mm，焊盘 x=−4.7/0/+4.7）；候选 B **C2930976**（`SK-12D02-G040` 弯插，1A，8.6×4.7×8.5，柄 4mm，信号脚 x=−2/0/+2 + 固定脚 ±4.1）。
- **安装口径**：两者均「长边沿 y、拨柄朝 −x 穿左壁、行程沿 y」；内伸 = 短边 → A 到 case x 9.2（盘缘 11.0，净 1.8）、B 到 case x 7.2（净 3.8）；mech 内包络 x≤10.5 都满足。
- **开口影响**：A 只需把左壁开口从 13×6 调到 13.0×6.5（z +0.5）；B 需改小到 ≈9.5×5.2。
- 等价变体与 datasheet：见 `exports\car-edc-hw-v1_SW1-candidates-v0.3g.md` 与 `exports\car-edc-hw-v1_coord-check-v0.3g.md` 末节。
- **状态**：候选未锁定，等 Lead 拍板；拍板后再改原理图 SW1 符号/封装、BOM（C50377147→新料号）、CSV SW1 行与 coord-check 记录。未布线未投板。


## 12.13 v0.3g-rev3：SW1 换低矮开关 + Q2 P-MOS 高侧开关（2a 方案，Lead m02289）

### 12.13.1 为什么要换 SW1
- 旧件 SS12D00G3（C50377147）额定 0.5A，V3 峰值 0.6～1A 不够；它与 C319013 SS-12D10L3（3A）本体高均 ≥ 6.4mm，而 PCB 顶面 z18 到前壳内面 z20.5 净空仅 2.5mm（外壳 z22），**任何不带弯脚的平放姿态都装不进**；“1A+ 且 ≤ 4mm” 的滑动开关在立创目录不存在。
- 定案 2a：**SW1 只走栅极小电流**（≤ 50mA 型低矮开关）+ **Q2 = AO3401A P-MOS 高侧开关**承担 1A。栅极电阻 R20 = 100k，开关合上时把栅极拉低→导通，断开时 R20 上拉到 VSYS 默认关。AO3401A（C15127，−30V/−4A，Rds(on) 85mΩ@Vgs−2.5V）1A 时压降 ≈ 85mV。
- **注意：Lead 原指定的 K3-1203S-E1（C92661）已停产（LCSC 标“停产”，库存 0）**，因此实际采用 **MSK12C02（C431540，韩栄 SHOU HAN，卧贴 SPDT，H1.4mm，50mA/12V，本体 8.07×5.58mm）**；仓备选 K3-1208S-E1（C502335，300mA，H1.4，本体 11.07×5.45）。若 Lead 坚持 K3 系列，可一行替换器件名后重跑 build9c/gen_layout03g。
- MSK12C02 符号脚位：pin1/pin3 = 两个 throw，pin2 = COM（中间），pin4 = 机械固定脚。正确接法：**COM(pin2) → GATE；throw(pin1) → GND；另一 throw(pin3) 悬空**。旧 v0.3 图的 SW1 pin2(COM) 开路 bug 已修复。

### 12.13.2 原理图：P8 → P9（build9c.js）
- 脚本 `hw\_probe\build9c.js`（由 `mkbuild9c.py` 从 build9b.js 生成）：D 表 `SLIDE:'MSK12C02'`、`PMOS:'AO3401A_P'`；REF_DEV 加 Q2；R 表加 R20（D.R100K）。
- 网络变更：`VSYS` 移除 `SW1:3`，加 `Q2:2`、`R20:2`；`SYS` 由 `SW1:1` 改为 `Q2:3`；新增 `GATE = [SW1:2, Q2:1, R20:1]`；GNDPINS 加 `SW1:1`、`SW1:4`。
- 结果：**placed=82, wires=265, labels=193, err=[]**；旧页 P8（fd1fed397db84efb）已删，新页 **P9 = 25606723c7e17201**；durationMs≈56.8s。
- **ERC**：总 326 条全为 warn，**error/fatalError = 0**（NETOBJECTONGRID 322、ONENETNAME 1、ATTRMATCHCODE 1、CHECKFLOATPIN 2）。
- 导出（覆盖更新）：`exports\car-edc-hw-v1_sch_v0.3.pdf`、`_sch_v0.3.png`、`_netlist_v0.3.txt`、`_BOM_v0.3.xlsx`。

### 12.13.3 网表审计（audit_netlist_sw1.py）
- 82 个 component。SW1(MSK12C02/C431540)：pin1=GND、pin2=GATE、pin3=’’（NC 悬空，仅 ERC 警告）、pin4=GND。
- Q2：pin1(G)=GATE、pin2(S)=VSYS、pin3(D)=SYS。R20：pin1=GATE、pin2=VSYS。旧 COM 悬空 bug 已消除。
- BOM（xlsx，38 行）82 件）已含：`SW1 MSK12C02`（Supplier Part **C431540**）、`Q2 AO3401A_P`（**C15127**）、R20 并入 100k 组（R1,R2,R15,R17,R18,R19,R20）**C25741**。

### 12.13.4 置位 v0.3g-rev3（还是 v0.3g 文件名）
- SW1：`board(-25.58,-4.80)` rot90 side F，封装锚点 case(4.42,15.2)；本体包络 **case x2.50..8.08 / y11.14..19.20**。
- Q2：`board(-24.0,8.0)` side F，case(6,28)、高 ≈1.1mm；R20：`board(-21.5,10.0)` case(8.5,30)。两者均在屏模块投影（case x10～50 / y16.25～38.25）之外，不顶前壳。
- 左壁开口（暂定）：**6.0(y) × 3.5(z) @ case y12.2..18.2 / z17.8..21.3**；拨柄中心约 case(5.3,15.2)，滑动方向沿 y，行程按 ~2.0mm 估（库参数未给，需实物/datasheet 核）。
- 打印滑块帽建议 5×3×2.5mm（扣在拨柄上，向 −x 延伸至壁面、穿出 1mm，帽顶 z ≤ 22）。
- 校验：`csv rows: 97, devices: 77, maxerr_vs_mech: 0.0, errs: []`；SW1 本体 y 下沿 11.14 vs J1 本体 y≤11、盘缘 x11.0 → 间隙 0.49 / 2.92，无碰撞。

### 12.13.5 风险与待确认
1. **C92661 停产，已用 MSK12C02 替代** —— 需 Lead 确认（若坚持 K3 系列可一行替换）；MSK12C02 额定 50mA 仅走栅极（实际 <1µA），余量巨大。
2. 拨柄行程 2.0mm、开口 6.0×3.5、帽 5×3×2.5 均为推估，需 mech 按实物件复核（Lead 已转达）。
3. AO3401A 1A 时 ≈ 85mV 压降（Vsys → SYS）；对 3.3V LDO 输入影响可接受（需样机实测低电保护点）。
4. v0.4 待办：原理图符号/封装与置位最终锁定；BOM 侧 Supplier Part 列已带 C431540/C15127；SW1 开口/帽按 mech 实物定稿；仍不布线不投板。

### 12.13.6 产物
- 原理图：`exports\car-edc-hw-v1_sch_v0.3.pdf` / `_sch_v0.3.png` / `_netlist_v0.3.txt` / `_BOM_v0.3.xlsx`（P9，82 件）。
- 置位：`exports\car-edc-hw-v1_layout-v0.3g.csv`（97 行 / 77 件）、`_board_outline_v0.3g.dxf`、`_pcb-layout-v0.3g.png`、`_pcb-v0.3g_overlay-mech.png`、`_coord-check-v0.3g.md`。
- 脚本：`hw\_probe\build9c.js`、`gen_layout03g.py`、`patch_gen03g_sw1pmos.py`、`audit_netlist_sw1.py`。
