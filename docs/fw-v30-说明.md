# f4_vcp_dash 固件 v3.0 —— 双板配置（验证板/正式版）+ USB-DFU 升级入口

- 日期：2026-11-25
- 状态：**已构建、未烧录**（ST-Link 不在本机；烧录需 lead 确认后再做）
- 产物：
  - 验证板（默认）：`f4-preview\f4_vcp_dash_v30_val.hex` / `.bin`（ROM 62380 B / RAM 80808 B）
  - 正式版：`f4-preview\f4_vcp_dash_v30_formal.hex` / `.bin`（ROM 61412 B / RAM 80776 B）
- 契约：`docs\pinmap.md` v0.2、`docs\interface-mech-hw.md` v0.2
- 上一版：`docs\fw-v29-说明.md`（v2.9 已上板验证通过）

## 1. 目标

同一份固件代码支持两种硬件（用户拍板做两个版本）：

| 版本 | 硬件 | 输入方式 | 板型宏 |
|---|---|---|---|
| 验证版 | 现成 F411 开发板 + 杜邦线 | EC11 编码器（转=转向灯、按=油门）+ PC13（刹车/双击开关机/长按切皮肤），行为与 v2.9 **完全一致** | `BOARD_VALIDATION`（默认） |
| 正式版 | 96×58 定制 PCB（v0.2） | 5 个按钮：左转/油门/刹车/右转/点火（+可选模式键）；EC11 焊盘保留但 **DNP** 不贴 | `BOARD_FORMAL` |

另加：USB-C 侧面，支持 **USB-DFU 升级固件**，并保留 SWD pogo 调试（PA13/PA14/NRST）。

## 2. 板级配置表

| 项目 | 验证板 VALIDATION | 正式版 FORMAL |
|---|---|---|
| 构建宏 | `-DBOARD_SELECT=1`（默认） | `-DBOARD_SELECT=2`（`make BOARD=formal`） |
| 编码器 | 启用：PA6/PA7（TIM3）+ PB0 按键 | 不读（`InputButtons` 不初始化） |
| 转向灯 | 编码器旋转（正转右/反转左，互斥） | 左/右转按钮单击（互斥） |
| 油门 | 编码器按键按住 = 线性加深/回落 | 油门按钮按住 = 线性加深/回落（同一套斜坡参数） |
| 刹车 | PC13 按住 | 刹车按钮 PB14 按住 |
| 开关机 | 待机双击刹车=点火；行车双击刹车=熄火 | START 单击=点火/熄火 |
| 切皮肤 | 待机长按 PC13 ≥1s | 待机长按 START ≥1s 或 MODE 单击（PA8） |
| 转向灯自动灭 | 5 下 ≈4.5s（`TURN_AUTO_OFF_MS`） | 同左 |
| 日志前缀 | `[KEY] PC13 ...` | `[KEY] BRAKE ...`、`[KEY] START click ...` |
| 启动横幅 | `[SYS] board=VALIDATION build=v3.0` | `[SYS] board=FORMAL build=v3.0` |
| DFU 入口 | CDC 收 `DFU\r\n` | CDC 收 `DFU\r\n` 或 START 长按 2s |

## 3. 正式版引脚（与 pinmap.md v0.2 一致）

全部按钮**上拉输入、按下=低**（`board_config.h` 中 `BOARD_BTN_ACTIVE_LEVEL`）：

| 功能 | 引脚 | 备注 |
|---|---|---|
| BTN_TURN_L 左转 | PB2 | 单击切换，和右转互斥 |
| BTN_TURN_R 右转 | PB1 | 单击切换 |
| BTN_THROTTLE 油门 | PB10 | 按住线性加深（VC 0.8/s、RS 1.1/s；回落 2.0/2.4） |
| BTN_BRAKE 刹车 | PB14 | 按住=刹车（电平量） |
| BTN_START 点火 | PC13 | 单击点火/熄火；待机长按 1s 切皮肤；长按 2s DFU |
| BTN_MODE 模式 | PA8 | 单击切 VC/RS；结构可选，未贴时上拉恒高，无副作用 |
| RGB | PA0/PA1/PA2 | 共阳，低电平点亮（`BOARD_LED_ON_LEVEL=GPIO_PIN_RESET`） |
| USB | PA12 DP / PA11 DM | OTG_FS，USB-C 侧面 |
| SWD | PA13 SWDIO / PA14 SWCLK / NRST | 5pin pogo 调试 |
| 音频预留 | PB13/PB12/PB15 | I2S2（后续，v3.0 不启用） |

## 4. 构建方法

```powershell
# build-gcc 目录下，CubeIDE 的 make/gcc 在 Makefile 里写死绝对路径，直接：
& "$make\make.exe" -C "E:\6_harness\car-edc\f4_vcp_dash\build-gcc" -f Makefile all            # 验证板 → build\
& "$make\make.exe" -C "E:\6_harness\car-edc\f4_vcp_dash\build-gcc" -f Makefile BOARD=formal all # 正式版 → build_formal\
# 或一次两个：make both
```

- 两个配置输出目录分开（`build/`、`build_formal/`），互不污染；默认命令与 v2.9 完全一致（仍是验证板）。
- 链接时 stderr 的 `_close/_lseek/_read/_write is not implemented` 是 nosys 正常告警；PowerShell 会误报 exit 1，以输出里的 `build OK` 为准。
- 本次构建数据（arm-none-eabi-size）：
  - VAL：text 61804 / data 568 / bss 80240 → RAM 80808 B（61.65%），ROM 62380 B（11.90%）
  - FORMAL：text 60844 / data 560 / bss 80216 → RAM 80776 B（61.63%），ROM 61412 B（11.71%）

## 5. 代码改动点（v3.0）

| 文件 | 改动 |
|---|---|
| `Inc\board_config.h`（新） | 唯一事实源：板型选择、能力开关、引脚映射、LED 极性、`DFU_ENABLE`；`#error` 校验非法板型 |
| `Src\input_buttons.c`（新） | FORMAL 5 键输入：15ms 消抖、按下沿、START 单击/长按 1s/2s 分级、油门/刹车电平；VALIDATION 编译为空 TU |
| `Inc\input_buttons.h`（新） | `btn_events_t` 事件结构 + API |
| `Src\dfu.c`（新） | `DFU_Request()` / `DFU_Tick()`：CDC 命令行解析、向量表校验、关中断/停 USB/复位时钟、跳 `0x1FFF0000` |
| `Inc\dfu.h`（新） | `DFU_BOOTLOADER_ADDR 0x1FFF0000UL`（RM0383 §3.4）+ API |
| `Src\dashboard.c` | includes 加 board_config/dfu；验证板按键状态与 `key_scan` 包进 VALIDATION；新增 `dash_power_on/off()`、`dash_toggle_skin()` 收口；`Dashboard_Init` 按板型初始化 EC11 或 5 键；`Dashboard_Tick` 按板型分流事件/刹车/转向/油门；LED 宏改用 `BOARD_LED_ON/OFF_LEVEL` |
| `Src\main.c` | 加 `board_config.h`/`dfu.h`；主循环 `DFU_Tick()`；USB 枚举后打印 `[SYS] board=... build=v3.0` |
| `build-gcc\Makefile` | `BOARD ?= val`；`BOARD=formal` → `-DBOARD_SELECT=2` + `BUILD_DIR=build_formal`；新增 `both` 目标 |

**验证板零回归设计**：v2.9 的输入代码原样保留在 `#if (BOARD_SELECT == BOARD_VALIDATION)` 内，只是把开关机/切皮肤/熄火的内联代码提成共用 helper（日志与动作不变）；默认构建仍是验证板。

## 6. USB-DFU 升级

### 6.1 两种入口

1. **软跳（固件内）**：CDC 虚拟串口收到整行 `DFU`（不区分大小写，`\r\n` 结尾）→ 主循环 `DFU_Tick()` 跳系统 bootloader；
2. **按键软跳（仅正式版）**：待机/行车状态长按 START 2s → `[KEY] START long 2s` → 请求 DFU。
   验证版没有独立 START 键，用 CDC 命令即可（长按 PC13 2s 在验证板上是刹车，不会触发 DFU）。

跳转前固件会：打印 `[SYS] DFU: ... -> system bootloader @0x1FFF0000` → 校验 bootloader 向量表
（MSP 在 SRAM、PC 在 0x1FFF0000~0x1FFF8000）→ 停 USB/关中断/复位时钟 → 设 MSP 跳转。
随后 PC 重新枚举为 **DFU 设备（VID:PID 0483:DF11）**，应用固件不再运行。
**注意：本版本只写了入口，联调时不要随意发 `DFU` 命令**（跳过去后要重新上电/重烧才能回应用）。

### 6.2 系统 bootloader 地址（依据 RM0383 + ST-Link 实读确认）

- STM32F411 系统存储器 bootloader 基址：**0x1FFF0000**（RM0383 §3.4 memory map）。
  前 4 字节 = 初始 MSP，+4 = Reset_Handler；bootloader 自带 USB OTG FS DFU 支持。
- 代码在 `Inc\dfu.h`：`#define DFU_BOOTLOADER_ADDR 0x1FFF0000UL`。

**实读确认（2026-11-25，ST-Link 只读取、未烧录）**

命令（CubeProgrammer CLI 绝对路径见 §6.3；`mode=UR` = under reset）：

```powershell
$cli = 'D:\7_cubeIDE\STM32CubeIDE_1.17.0\STM32CubeIDE\plugins\com.st.stm32cube.ide.mcu.externaltools.cubeprogrammer.win32_2.2.0.202409170845\tools\bin\STM32_Programmer_CLI.exe'
& $cli -c port=SWD mode=UR -r32 0x1FFF0000 8
```

读取条件：CubeProgrammer v2.18.0；ST-Link SN `00480063300000115630434B`（FW V2J45M31）；
目标电压 3.62V；SWD 4MHz；Device ID 0x431 Rev A → STM32F411xC/E（512KB）；bootloader 版本 0xD0。

原始读值：

| 地址 | 读值 | 判断 |
|---|---|---|
| 0x1FFF0000 | `0x20002E58` | 初始 MSP：落在 SRAM（0x20000000~0x20020000）内、8 字节对齐 → **合法** |
| 0x1FFF0004 | `0x1FFF4253` | Reset_Handler：bit0=1（Thumb），入口 `0x1FFF4252` 落在系统存储器 0x1FFF0000~0x1FFF7FFF → **合法** |

**结论**：0x1FFF0000 处是有效的 Cortex-M 向量表（MSP / PC 均合法），`DFU_BOOTLOADER_ADDR = 0x1FFF0000`
可信；`dfu.c` 的 `dfu_vector_ok()` 校验条件（MSP∈SRAM、PC∈0x1FFF0000~0x1FFF8000）与实读值一致。
**仍需上板实测**的是软跳后半段：关中断/停 USB/设 MSP 跳转 → PC 重新枚举为 DFU 设备（0483:DF11）。

> 对齐说明：`0x20002E58` 满足 Cortex-M（ARMv7-M）要求的 **8 字节对齐**（bit[2:0]=0），但不是 16 字节对齐——
> 向量表初始 MSP 只要求 8 字节对齐，这是 ST 出厂 bootloader 的正常栈顶值，不构成异常。


### 6.3 BOOT0 硬件法（推荐给产线/救砖）

验证板 = KIT 开发板 `E:\6_harness\car-edc\STM32F401&411CxU6 KIT`，原理图
`2. HDK\原理图\原理图v7.pdf`（v7）中 BOOT0 相关电路：

| 器件 | 连接 | 默认状态 |
|---|---|---|
| BOOT0 | MCU pin 44（UFQFPN48），网络名 `BOOT0` | — |
| R5 10K | BOOT0 → GND（下拉） | 贴装 |
| K_BOOT | 按键（丝印 4.2×3.2mm）：3V3 → BOOT0，按下=高 | 未按=低 |
| SB2 | 焊桥（3V3 侧）：可把 BOOT0 永久拉高 | **Open（断开）** |
| SB1 | 焊桥（MCU 旁）：BOOT0 网络就地接 GND | **Close（导通）** |

（位号/状态取自原理图 v7 文本；动手前先用万用表确认实物电平。）

**进 DFU 的实操（不用拆焊）**：

1. 断电（拔 USB；有电池则断开电池）；
2. **按住 K_BOOT 不放**（或临时用镊子短接 SB2 两脚，把 BOOT0 拉到 3V3）；
3. 保持按住，插 USB 上电（或按 NRST 复位）→ 芯片从系统存储器启动，
   PC 枚举 **STM32 BOOTLOADER（VID:PID 0483:DF11）**；
4. 用 STM32CubeProgrammer 下载 hex/bin（命令见 §6.3 后文）；
5. 松开 K_BOOT（/拆掉短接），断电重新上电 → 从 0x08000000 应用区启动。

> 若按住 K_BOOT 后 PC 仍不出现 DFU 设备：用万用表量 BOOT0（pin 44）对地电压，
> 确认按住时是否为高；SB1 出厂 Close 时若把 BOOT0 net 直接短路到地，则需先断开 SB1
> （或用 ST-Link 在 System memory 启动模式下读一下 0x1FFF0000 已确认存在）。
> **本版未实际执行 BOOT0 进 DFU 流程**（不烧录，避免影响 COM3 板上待验证的 v2.9 基线）。

> 注：§6.1 的"软跳"也会落到同一系统 bootloader，区别只是不需要动 BOOT0。


命令行（本机 CubeProgrammer CLI 绝对路径，PATH 里没有）：

```powershell
$cli = 'D:\7_cubeIDE\STM32CubeIDE_1.17.0\STM32CubeIDE\plugins\com.st.stm32cube.ide.mcu.externaltools.cubeprogrammer.win32_2.2.0.202409170845\tools\bin\STM32_Programmer_CLI.exe'
& $cli -c port=USB1                                     # 连接 DFU 设备（0483:DF11）
& $cli -c port=USB1 -w "E:\6_harness\car-edc\f4-preview\f4_vcp_dash_v30_formal.bin" 0x08000000 -v -rst
# 或直接写 hex（地址已含在 ihex 里）：
& $cli -c port=USB1 -w "E:\6_harness\car-edc\f4-preview\f4_vcp_dash_v30_formal.hex" -v -rst
```

GUI：CubeProgrammer → 右上角选 **USB** → 点 Connect（识别到 DFU）→ 打开 hex/bin → Download → 复位后从应用启动。
（DFU 地址与 BOOT0 路径已核对；DFU 下载流程本身仍未实测——本机 ST-Link 已在线但按计划不烧录，
COM3 板继续跑 v2.9 基线。首次实测步骤见 `docs\fw-上板验证清单.md` §5.3。）

## 7. 正式版按钮逻辑仿真（代码层自测）

- 脚本：`f4-preview\_sim_v30_buttons.py`（镜像 `input_buttons.c` 的消抖状态机 + `dashboard.c` 消费逻辑；
  输入 5ms 轮询、车辆/日志 40ms 帧节流，与真实固件一致）
- 输出：`f4-preview\serial_log_v30_buttons_sim.txt`
- 运行：`C:\Python314\python.exe _sim_v30_buttons.py`（需 `chcp 65001` + `PYTHONIOENCODING=utf-8` 看中文）

| # | 场景 | 结果 |
|---|---|---|
| S1 | START 短按 80ms：待机点火 / 行车熄火 | PASS |
| S2 | 待机长按 1s 切皮肤，不误点火、松开不补单击 | PASS |
| S3 | 长按 2s 触发 DFU 且不点火 | PASS |
| S4 | 左/右转互斥、再按关、4.5s 自动灭 | PASS |
| S5 | 油门按住 1s ≈80%（VC 0.8/s）、松开 0.6s 回 0 | PASS |
| S6 | 刹车电平 DOWN/UP | PASS |
| S7 | MODE 单击切皮肤（VC→RS）且不点火 | PASS |
| S8 | 5ms 毛刺被 15ms 消抖滤掉 | PASS |

## 8. 风险 / 未验证项

1. **未上板**：两块板都没实际烧录（ST-Link 不在线）；FORMAL 只是按 pinmap v0.2 对引脚，PCB 回板后需实测。
2. **DFU 地址已核对、流程未实测**：ST-Link 实读 0x1FFF0000 = `20002E58` / `1FFF4253`，
   向量表合法（详见 §6.2）；软跳后的 USB 重枚举、BOOT0 进 DFU 的实操流程仍需上板验证。
   `DFU_ENABLE=0` 可一键关掉入口（保险）。
3. **按键抖动边界**：输入扫描在每次 `Dashboard_Tick`（主循环 ~几 ms），15ms 消抖；恰好落在两个采样点之间的单点毛刺（≈5ms）不会误触发，但持续 ≥15ms 的干扰会。PCB 上加 RC/磁珠可进一步降风险。
4. **FORMAL 长按 1s 切皮肤只在待机生效**：行车中长按 START 1s 无动作（继续按到 2s 会进 DFU），与需求一致；如需行车中长按切皮肤需再评估（可能误触 DFU）。
5. **PB13/PB12/PB15（I2S2）本版未启用**，留给声浪模块；gpio.c 仍把未用脚配成 Analog，等音频 bring-up 时再改。
6. **validation 行为零回归**：默认构建仍是 v2.9 逻辑；若实板发现回归，用 `f4-preview\f4_vcp_dash_v29_shift4.hex` 回退。
7. **日志字段变化**：FORMAL 的刹车/点火日志前缀与验证板不同（`[KEY] BRAKE` / `[KEY] START click`），解析脚本需按板识别。

## 9. 回滚与开关

| 需求 | 做法 |
|---|---|
| 回到纯验证板固件 | 默认 `make all`（`BOARD_SELECT` 默认 1）或直接烧 v2.9 hex |
| 关闭 DFU 入口 | `-DDFU_ENABLE=0`（或改 `board_config.h` 默认值），`dfu.c` 变空实现 |
| 恢复 v2.9 验证板行为 | v3.0 的 VALIDATION 分支即 v2.9 行为，无参数可调；出问题烧 v2.9 hex |
| 正式版按钮阈值 | 消抖/长按时长在 `Inc\input_buttons.h`（`BTN_DEBOUNCE_MS`/`BTN_LONG_SKIN_MS`/`BTN_LONG_DFU_MS`） |

## 10. 文件清单

```
Inc\board_config.h          新增  板型/引脚/极性/DFU 开关
Inc\input_buttons.h         新增  按钮事件结构 + API
Inc\dfu.h                   新增  DFU 地址 + API
Src\input_buttons.c         新增  FORMAL 5 键消抖/事件状态机
Src\dfu.c                   新增  CDC 命令解析 + 软跳 bootloader
Src\dashboard.c             修改  双板输入分流 + 开关机/切皮肤 helper
Src\main.c                  修改  DFU_Tick + 板型横幅
build-gcc\Makefile          修改  BOARD=val/formal 双配置 + both 目标
f4-preview\f4_vcp_dash_v30_val.hex/.bin      验证板产物
f4-preview\f4_vcp_dash_v30_formal.hex/.bin   正式版产物
f4-preview\_sim_v30_buttons.py               按钮逻辑仿真脚本
f4-preview\serial_log_v30_buttons_sim.txt    仿真日志（8 场景 PASS）
```

## 附录：v3.2 输入预留开关（BOARD_HALL_THROTTLE）

> 2026-11-25 用户拍板：正式版**维持 5 键按钮**（左转/油门/刹车/右转/点火），拨杆和霍尔扳机列入后续升级，
> 暂不加 ADC 油门；v3.1 的按键逻辑（5 下自动灭、点火双击/长按切皮肤）不变。

预留实现（默认关、当前构建零影响）：

| 位置 | 内容 |
|---|---|
| `Inc\board_config.h` §8 | `#ifndef BOARD_HALL_THROTTLE / #define BOARD_HALL_THROTTLE 0 / #endif` |
| `Src\hall_throttle.c` | 开关=1 时初始化 PA4=ADC1_IN4 / PA5=ADC1_IN5（ADC1 单次软件触发 12bit）；=0 时只编空实现 |
| `Inc\hall_throttle.h` | `HallThrottle_Init()` / `HallThrottle_ReadRaw(ch)` / `HallThrottle_GetPercent(ch)` |
| `Src\main.c` | `#if (BOARD_HALL_THROTTLE != 0)` 才调用 `HallThrottle_Init()` |
| `Src\gpio.c` | 不改（PA4/PA5 本就初始化为 Analog，hall_throttle.c 打开时会再显式配置） |

- 默认 `BOARD_HALL_THROTTLE=0`：**VAL/FORMAL 构建尺寸与行为完全不变**（2026-11-25 重编核对：
  VAL/off RAM 80872/ROM 63064、FORMAL/off 80840/62060、VAL/engine 84504/78716、FORMAL/engine 84472/77712）。
- 后续打开方式：`make ... -DBOARD_HALL_THROTTLE=1`（或改 board_config.h 默认值），再按实际行程标定
  `hall_throttle.c` 的 `HALL_RAW_MIN/HALL_RAW_MAX`，最后把输出接到 FORMAL 油门输入（替换 `BOARD_HAS_HALL_THROTTLE` 分支，后续任务实现）。
- 未接线/未标定前保持 0；本版未上板验证 ADC。
