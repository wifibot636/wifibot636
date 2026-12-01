# rev6 LCD 接口（8P FPC）与 P13 原理图分块规范

> 状态：**暂停期资料整理，未改工程**（PCB 保持 rev5 clean；原理图仍 P12）。
> 来源：`E:\6_harness\car-edc\STM32F401&411CxU6 KIT\2. HDK\_hdk_sch_0.png`（HDK 原理图截图）、`2. HDK\原理图\原理图v7.pdf`。
> 用途：等用户最终屏幕引脚图后，按本表锁 FPC 座 1–8 与网络，再开 P13。

## 1. HDK 的 LCD 区块（FPC1 / FPC 8P）引脚表

HDK 原理图右上角「LCD」区块：模块符号名 **FPC1（FPC 8P）**，左侧 1–8，右侧 9/10。

| 脚 | HDK 位号/网络 | 说明 |
|---|---|---|
| 1 | `LEDA` | 背光 LED 阳极（外部 PNP 高边开关输出） |
| 2 | `GND` | 地；背光 LED 阴极（LEDK）模块内即接此脚 |
| 3 | `LCD_RST` | ST7789 RESET，HDK 接 PB6 |
| 4 | `LCD_DC` | 数据/命令，HDK 接 PB4 |
| 5 | `LCD_SDA` | SPI MOSI，HDK 接 PB5 |
| 6 | `LCD_SCL` | SPI SCK，HDK 接 PB3 |
| 7 | `3V3` | 模块逻辑电源 3.3V（我们加 1µF+100nF 去耦） |
| 8 | `LCD_CS` | 片选，接线 PA15 |
| 9 | `GND` | 机械/屏蔽脚（符号右侧下） |
| 10 | `GND` | 机械/屏蔽脚（符号右侧上） |

要点：
- **LEDA 只有 1 个脚（pin1）**，LEDK 不在 FPC 上单列，模块内部阴极接 GND（pin2 与 9/10 同为地）。因此**背光是 1 根线 + 高边 PNP 开关**，不是 LEDA/LEDK 双线。
- 9/10 是**机械/屏蔽地**，非信号脚；FPC 座选型需 8 信号 + 2 机械焊盘（我们推荐的 HC-FPC-0.5-8P-FH20 正是 8+2）。
- HDK 背光电路：`PB7(LCD_PWR) → R6 1K → Q3 SS8550(PNP) 基极；E=3V3；C→LEDA(pin1)；LEDK/GND`。SS8550 是 **PNP 高边开关，PB7 拉低=开灯**（上电默认 OFF）。

## 2. 与我们 v0.3/v0.5 的 J3（8P 2.54 THT）差异

我们旧 J3（build12.js 网表）：1=GND、2=3V3、3=LCD_SCK(PB3)、4=LCD_MOSI(PB5)、5=LCD_RST(PB6)、6=LCD_DC(PB4)、7=LCD_CS(PA15)、8=LCD_BLK（PB7 经 R16）。

| 脚 | 旧 J3（v0.3 P12） | HDK FPC1（rev6 拟用） | 变化 |
|---|---|---|---|
| 1 | GND | **LEDA** | 信号变，需背光高边开关 |
| 2 | 3V3 | **GND** | 电源/地交换 |
| 3 | LCD_SCK (PB3) | **LCD_RST (PB6)** | 顺序变 |
| 4 | LCD_MOSI (PB5) | **LCD_DC (PB4)** | 顺序变 |
| 5 | LCD_RST (PB6) | **LCD_SDA (PB5)** | 顺序变 |
| 6 | LCD_DC (PB4) | **LCD_SCL (PB3)** | 顺序变 |
| 7 | LCD_CS (PA15) | **3V3** | CS 从 7 脚移到 8 脚 |
| 8 | LCD_BLK (PB7, 经 R16) | **LCD_CS (PA15)** | BLK 删除，CS 落此脚 |
| 9/10 | 无（THT 8P 无屏蔽脚） | **GND 屏蔽/机械脚** | 新增 2 个地脚 |

网络影响（P13 需改）：
- 删除 `LCD_BLK`；新增 `LCD_LEDA`（Q3 集电极 → FPC pin1）。
- 背光控制改 `PB7 → R16(1K) → Q3(B)`；`Q3:E=3V3`、`Q3:C=LCD_LEDA`；`LCD_LEDK` 即 GND（pin2 + pin9 + pin10）。
- 其余 `LCD_SCK/MOSI/RST/DC/CS` 网络名不变，但**落到 FPC 的引脚号全部改变**（见上表）。
- **极性提醒**：旧设计 PB7 直驱 BLK（一般高有效）；新方案 PNP 高边是**低有效**。固件要么翻转极性，要么在 P13 里改用 NPN 低边（不推荐，用户要跟 HDK）。转固件确认。

## 3. P13 原理图分块规范（借鉴 HDK，但采用我们自己的网络命名）

画法约定（每块统一）：
- 每块用**粗线矩形框**（EDA 里建议 2pt、颜色深蓝/深绿）围起，框内左上角写**块标题**（14pt 加粗，中文+英文，如「电源与充电 POWER」）。
- 块与块之间**只通过网络标签（net label）连接**；进入/离开本块的网络统一挂在框边缘，标签放在框内 2–3mm 处，名称与 pinmap 一致（全部大写）。
- 每个器件的位号/参数显示清楚（Value/位号可见，Footprint 隐藏），关键网络加粗/加色：电源红、地黑、SPI 蓝、I2S 紫、USB 绿。
- 每块旁标注「本块输入 / 输出」两行文字（与出口标签一致），便于评审时核对。

| # | 区块标题 | 包含器件（P13 计划） | 进入网络 | 离开网络 |
|---|---|---|---|---|
| 1 | MCU（STM32F411CEU6） | U1A/U1B（MCU）、去耦 C、VCAP、VDDA 滤波、BOOT0/NRST、Y1 晶振+负载电容 | 3V3、GND | SPI3(LCD_*)、I2S2、USB_DP/DM、按键输入、ENC_A/B、BAT_SENSE、VBUS_DET、SWD |
| 2 | 电源与充电 POWER & CHARGE | U2 TP4056(C382139)、R3 2.4k PROG、TEMP→GND、D6 SS14、U6 LM66100、SW1 MSK12C02 + Q2 AO3401A + R20 100k、C1/C2/C3/C8/C19/C20/C21/C22/C28、U3 AP2112K、LED D1/D2 充电指示 | VBUS_5V、BAT_RAW | VSYS、SYS、3V3 |
| 3 | 电池保护 BATTERY PROTECT | U5 DW01A、Q1 FS8205A、R13/R14、C26、J2 电池焊线盘 | BAT_RAW（+）、B_MINUS（−） | BAT_RAW、B_MINUS、PROT_* |
| 4 | USB / TYPE-C | J1 C9900000202（USB-C 16P）、R11/R12 5.1k CC、可选的 USBLC6（暂不加）、USB 差分对 | — | VBUS_5V、USB_DP/DM、CC1/CC2 |
| 5 | 音频 AUDIO（MAX98357A） | U4 MAX98357A、C17/C21/C22、JP2 GAIN、喇叭座 J4 | I2S2(BCLK/LRCK/DIN)、VSYS | SPK_P/SPK_N |
| 6 | LCD + 背光 LCD & BACKLIGHT | FPC1（0.5mm 8P FPC 座，HC-FPC-0.5-8P-FH20）、Q3 SS8550H、R16 1k、C（LEDA 旁路 100nF 可选） | 3V3、LCD_SCK/MOSI/RST/DC/CS、PB7 | LCD_LEDA、GND（LEDK） |
| 7 | 按键 KEY / INPUT | SW6 点火、SW7 模式（TS-1187A 5.1）、SW9 油门、SW10 刹车（HX DM1-3P，rot90）、SW8 编码器 SIQ-02FVS3（A/B/COM + PUSH）、C23/C24/C25 去抖 | 3V3、GND | BTN_START、BTN_MODE、BTN_THROTTLE、BTN_BRAKE、ENC_A/B、ENC_SW |
| 8 | 调试 & 预留 DEBUG | J5 SWD 5P pogo、JP1 BOOT0、UART1 PA9/PA10 测试点、I2C1 PA4/PA5 预留（如保留） | 3V3、GND | SWDIO、SWCLK、NRST、UART1_TX/RX |

补充：
- **RTC/时钟**（32.768kHz）与 **SPI FLASH** 我们 V3 不用，不建块。
- 每个块周围留至少 5mm 走线通道；块顺序建议：左上 MCU → 右侧 LCD/音频 → 左侧电源/充电/电池保护 → 下方 USB/按键/SWD（与 HDK 类似但不照抄）。
- 框图完成后先自查：所有网络标签必须成对出现（每网络 ≥2 个端点）、GND 只用 GND 符号不写标签、无孤儿引脚。

## 4. 待用户/Lead 确认
1. 用户屏幕的 **FPC 实际金手指定义与出线边**（对照本文第 1 节，若不同以实物为准）；是否 9/10 屏蔽地确实为 GND。
2. 背光极性：接受 PB7 低有效（HDK 方案），还是要求固件保持高有效、改 NPN 低边。
3. FPC 座朝向/位置（暂停中，不动板）。
