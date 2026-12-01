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
