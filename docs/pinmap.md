# 接口契约 v0.3 — 引脚映射（pinmap）

> 状态：**v0.3（2026-11-30）**，Lead 维护，固件/硬件唯一事实源。改一行必须两边同步。
> 本版（v0.3）变化：**V3 正式版按键功能定稿**——转向 = 正面装 **SIQ-02FVS3 拨轮编码器**（PA6/PA7，PB0 = 编码器按下/预留 aux），油门/刹车 = **2 个长柄微动**（PB10/PB14），点火/开关机 PC13、模式/皮肤 PA8；网表与封装**不变**，只是功能命名/备注。
> v0.2 变化：正式版改为按钮为主、USB-C 移侧面、新增 USB-DFU 升级与 SWD 调试焊盘；验证板（F411 开发板 + 杜邦）保留编码器路径。
> MCU：STM32F411CEU6（UFQFPN48，512KB Flash / 128KB RAM，96MHz）。

## 0. 两个版本

| | 验证板（现在手上） | 正式版（定制 PCB，V3） |
|---|---|---|
| 平台 | 现有 F411CEU6 开发板 + 杜邦线 | 60×40mm 机身 / 55×35mm 2 层板 |
| 输入 | EC11 编码器（转向）+ PC13 油门 + PB0 刹车 + PA8 模式 | **转向 = SIQ-02FVS3 拨轮编码器（正面装）**；油门/刹车 = 2 个长柄微动；点火 PC13、模式 PA8 |
| 固件 | `BOARD_VALIDATION` 配置 | `BOARD_FORMAL` 配置（同一份代码，编译开关） |

## 1. 显示（ST7789 1.47" 320×172，SPI3）

| 信号 | MCU 引脚 | 复用/说明 |
|---|---|---|
| LCD_SCK | PB3 | SPI3_SCK（AF6） |
| LCD_MOSI | PB5 | SPI3_MOSI（AF6） |
| LCD_CS | PA15 | GPIO 输出，低有效 |
| LCD_DC | PB4 | GPIO 输出 |
| LCD_RST | PB6 | GPIO 输出，低复位 |
| LCD_BL | PB7 | GPIO 输出（默认高=亮）；可用 TIM4_CH2 PWM 调光 |
| 电源 | 3V3 / GND | 模块 VCC=3.3V |

SPI 目标：96MHz 主机、SPI3 分频 2 → 24Mbit/s（当前 12Mbit/s 已验证）。

## 2. V3 正式版输入（全部输入上拉，按下=低）

| 功能 | MCU 引脚 | 器件 / 位置（case 坐标） | 行为（固件） |
|---|---|---|---|
| BTN_THROTTLE 油门 | PB10 | 微动 **SW9**，case(14,7)（甲板方孔 6.4×5.8，长柄） | 按住=线性加油（VC 0.8/s、RS 1.1/s），松开回落（2.0/2.4） |
| BTN_BRAKE 刹车 | PB14 | 微动 **SW10**，case(34,6)（v0.3d 让位，原 46,7） | 单击/按住 = 刹车 |
| BTN_START 点火/开关机 | PC13 | 轻触 **SW6**，case(24,12.5)（Ø8.5 键帽） | 单击 = 点火/熄火；待机时**长按 1s** 切 VC/RS 皮肤 |
| BTN_MODE 模式/皮肤 | PA8 | 轻触 **SW7**，case(36,12.5)（Ø8.5 键帽） | 单击切 VC/RS |
| ENC_A | PA6 | 编码器 **SW8**（SIQ-02FVS3，正面装，盘心 case(51.45,8.25)） | TIM3_CH1（AF2），10k 上拉；转向输入 |
| ENC_B | PA7 | 同上 | TIM3_CH2（AF2），10k 上拉；A/B 正交解码 |
| ENC_SW | PB0 | 同上（S 脚 = 按动开关） | 输入上拉；**预留 aux**（V3 不定义功能） |

> **V1/V2 五键版兼容**：SW12（PB10）/SW13（PB14）为 DNP 轻触，与微动 SW9/SW10 并联——五键版可贴这两颗，V3 不贴。左/右转轻触 SW2（PB2）/SW3（PB1）保留焊盘但 **V3 DNP**；MT-0-123 拨杆 SW11 也 DNP。原理图网表（v0.3/P8 页 80 器件/259 导线）与以上功能命名一一对应，未改动。
> SIQ-02FVS3 机械定位为 **15 detent/圈 = 24°/格**；固件要的"8°/格"= 每个 detent 拆 3 步（24/3）。

## 3. 验证板输入（F411 开发板 + 杜邦，保留）

| 信号 | MCU 引脚 | 说明 |
|---|---|---|
| ENC_A | PA6 | TIM3_CH1（AF2），10k 上拉；旋转=转向灯（正转右/反转左，5 下自动灭） |
| ENC_B | PA7 | TIM3_CH2（AF2），10k 上拉 |
| ENC_SW | PB0 | 输入上拉；**刹车**（验证版定义） |
| KEY_PC13 | PC13 | **油门**（按住=线性加油）；双击=点火/熄火；待机长按=切皮肤 |
| KEY_PA8 | PA8 | 模式/皮肤（可选键，无则用 PC13 长按） |

> V3 正式版与验证版的油门/刹车引脚互换（PB10/PB14 ↔ PC13/PB0）：`BOARD_VALIDATION` 与 `BOARD_FORMAL` 用编译开关映射，固件侧不要写死。

## 4. RGB 状态灯（共阳，低电平点亮）

| 信号 | MCU 引脚 | 说明 |
|---|---|---|
| LED_R | PA0 | 串 330Ω~1k（3V3→LED→电阻→引脚），低=亮 |
| LED_G | PA1 | 同上 |
| LED_B | PA2 | 同上 |

行为：待机蓝慢闪、行车绿心跳、刹车红常亮、高转红快闪、转向蓝同步。

## 5. 音频（MAX98357A，I2S2）

| 信号 | MCU 引脚 | 说明 |
|---|---|---|
| I2S_BCLK | PB13 | I2S2_CK（AF5）→ BCLK |
| I2S_LRCK | PB12 | I2S2_WS（AF5）→ LRCK |
| I2S_DIN | PB15 | I2S2_SD（AF5）→ DIN |
| MAX_SD | 3V3 | 使能；预留 0Ω/焊盘可改 GPIO 控制 |
| MAX_GAIN | 跳线 | 3/6/9/12/15dB；Ø15 后盖喇叭建议 6~9dB（灵敏度低可试 9~12dB） |
| 电源 | VBAT | VIN 2.5~5.5V，直接接电池（3.0~4.2V） |

采样 32kHz / 16bit / 单声道；I2S2 DMA 双缓冲 128~256 帧。

## 6. USB / 充电 / 电池

| 信号 | MCU 引脚 | 说明 |
|---|---|---|
| USB_DP | PA12 | USB_OTG_FS（AF10） |
| USB_DM | PA11 | USB_OTG_FS（AF10） |
| USB_CC1/CC2 | — | 各 5.1k 下拉（sink） |
| VBUS | — | 5V → 充电 IC（TP4056/ETA4056，500mA PROG） |
| BAT_SENSE | PA3 | ADC1_IN3，100k/100k 分压 + 100nF（4.2V→2.1V） |
| 电源开关 SW1 | — | 侧边拨动开关，**串在 VSYS→SYS**（或门之后，v0.3 拓扑）；断开 = 插 USB 只充电、不开机 |

**固件升级 / 调试方案（正式版）**
- **升级**：USB-C 走 STM32 内置 **DFU bootloader**。两种进法：① BOOT0 焊盘/跳线拉高上电；② 固件里收串口/CDC 命令 `DFU` 或"START 长按 2s"→ 软跳系统存储器。升级用 `STM32_Programmer_CLI -c port=USB1 -w app.bin` 或 CubeProgrammer 图形界面。
- **调试**：F411 的 USB 不能做 SWD 调试；板上留 **5 pin SWD pogo/排针**（3V3 / SWDIO PA13 / SWCLK PA14 / NRST / GND），用外部 ST-Link 调试；日常看 log 走 USB-CDC。
- 量产可选：板载 ST-Link（F103C8T6，成本 +¥15~25）实现"一根 USB 既升级又调试"，v1 不做。

## 7. 电源树（v0.3 定稿）

USB-C VBUS →(D6 SS14 肖特基)→ **VSYS**；锂电 903040 → **DW01A+FS8205A 保护（负端开关）** → BAT_RAW →(U6 LM66100 理想二极管，CE# 由 VBUS 100k/100k 分压控制)→ **VSYS**；VSYS →(**SW1 电源开关，1A 额定**)→ **SYS** → AP2112K-3.3（≥600mA）→ MCU/LCD/按键/RGB/编码器。MAX98357A 直接接 VSYS。充电：TP4056（C382139，PROG=2.4k ≈500mA，TEMP→GND）。电池：**903040 1000mAh 3.7V 软包（9×30×40mm，贴背面，续航约 3~4h）**；VBUS 检测 100k/100k+0.1µF 到 PA9。

## 8. 调试 / 预留

- SWD：PA13/PA14 + NRST（5 pin）
- UART1：PA9/PA10（测试点，可看 boot 日志）
- I2C1：PB8/PB9 预留（未用）
- 备用 GPIO：PC14/PC15（32.768k 晶振脚，可做 GPIO）、PA4/PA5、PB9 等
- 电池温度/ADC 内部温度传感器：未用

