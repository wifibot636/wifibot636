# v3.1 I2S2 声浪 bring-up（1kHz 正弦自检）

> 固件版本：**v3.1**（在 v3.0 双板基线之上加 I2S2 输出；`AUDIO_BRINGUP` 宏默认关，音频代码不进默认构建。**2026-11-25 22:58 日志修复版**：`usb_printf` 有边界重试 + CDC 行命令 `tone`/`i2s?`/`boot?`/`DFU`，默认与音频构建都含此修复）
> 目标：先打通 **STM32F411 I2S2 → MAX98357A → Ø20 4Ω 喇叭** 这条链（能出声、不破音、不断音），再用 task-12 的声浪主体算法（7 个并联二阶谐振器 + 点火发生器 + 混音）替换正弦。
> 状态：**已构建、未烧录、未实测**（本机只做编译级验证；烧录由 lead 统一安排，按约定先不烧）。MAX98357A 模块 + Ø20 4Ω 喇叭用户已购。
> 关联文档：`docs\audio-port-plan.md`（音频方案/预算/后续接口）、`docs\audio-hardware-bom.md`（硬件选型/接线/无声排查原始依据）、`docs\fw-上板验证清单.md` §6。

## 0. TL;DR

- 默认 `make all`（`AUDIO=off`）与 v3.0 基线**完全一致**，不改车辆/换挡 40ms 主循环；音频固件用 `AUDIO=on` 构建。
- 待烧产物：`f4-preview\f4_vcp_dash_v31_i2s.hex`（**VALIDATION 验证板，烧这个**；2026-11-25 22:58 **日志修复版**，sha256 前16 `E695F0015AEAF30E`）；`_formal.hex` 备用（正式版回板后）。
- 接线：PB13→BCLK、PB12→LRC、PB15→DIN；模块 VIN 接开发板 **5V**；GND 单点共地；SD 悬空/分压到 **0.16–0.77V**（(L+R)/2）；GAIN **悬空 = 9dB**；喇叭**跨接 OUT+/OUT−，禁止一端接地**。
- 上电听到 **1kHz 连续正弦**：峰值 -12.04dBFS（8192 LSB），数字 RMS -15.05dBFS；4Ω/5V 下约 0.1W，1m 约 75–80dB SPL（粗估，实测为准）。
- 串口应出现：`[I2S] start fs=32000` + `[I2S] bclk=1024000 16bit dma=2x256f ht=<n> tc=<n>`（ht/tc 应非 0 且相差 ≤1）。
- **日志修复（v3.1 修复版）**：`usb_printf()` 改为有边界重试（CDC 忙时等上一包，最多 20ms/条），连续横幅不再丢行；实机应依次看到 `[USB] CDC configured...` → `[SYS] board=VALIDATION build=v3.1` → `[I2S] start...` 三行（旧版只有第一行）。
- **CDC 行命令**（v3.1 修复版新增，串口终端直接发一行+回车）：`tone off` 静音 / `tone on` 1kHz / `tone 2000` 2kHz / `i2s?` 打印 `[I2S] stats ...` / `boot?` 重打横幅 / `DFU` 进 bootloader。详见 §4.1。
- 示波器判据：PB13 = **1.024MHz**、PB12 = **32.000kHz**、PB15 有数据翻转；MAX98357A 的 SD 电压落在 0.16–0.77V（混音）或 >1.4V（左声道）。
- 失败排查按 §8 五步；`[I2S] not started err=<n>` 给出失败阶段（1=PLL/复核、2=DMA、3=I2S、4=DMA 启动）。

## 1. 改动清单（v3.1）

| 文件 | 改动 | 说明 |
|---|---|---|
| `Inc\audio_i2s.h` | **新增** | `AudioI2S_Init()` / `LogStart()` / `IsRunning()`；修复版加 `SetTone()` / `LogStats()` / `Banner()` |
| `Src\audio_i2s.c` | **新增** | 宏关时为空实现；宏开时 I2S2+DMA 正弦自检（修复版：128 点表 + 相位累加器，可变速/静音），见 §4 |
| `Src\cli.c`、`Inc\cli.h` | **新增**（修复版） | CDC 行命令解析 `tone` / `i2s?` / `boot?` / `DFU`；主循环 `Cli_Tick()` |
| `Src\usbd_cdc_if.c` | **改**（修复版，GBK 编码） | `usb_printf()` 有边界重试（≤20ms/条）修连续丢行；`CDC_Transmit_FS()` 未枚举/空实例保护 |
| `Src\dfu.c` | **改**（修复版） | CDC 行命令解析移到 `cli.c`，`DFU_Tick()` 只执行 pending 跳转 |
| `Inc\board_config.h` | L95-101 增 `AUDIO_BRINGUP` | 默认 0（关）；`AUDIO=on` 构建时 `-DAUDIO_BRINGUP=1` |
| `Inc\stm32f4xx_hal_conf.h` | 取消注释 `HAL_I2S_MODULE_ENABLED` | HAL I2S 驱动纳入编译 |
| `Drivers\STM32F4xx_HAL_Driver\Src\` | 新增 `stm32f4xx_hal_i2s.c`、`stm32f4xx_hal_i2s_ex.c` | 从 Cube FW_F4 **V1.28.0**（HAL **1.8.2**，与本工程同版本）拷贝；V1.28.2 是 HAL 1.8.4，不要混用 |
| `Drivers\STM32F4xx_HAL_Driver\Inc\` | 新增 `stm32f4xx_hal_i2s.h`、`stm32f4xx_hal_i2s_ex.h` | 同上（`hal_i2s.h:438` 会 `#include "stm32f4xx_hal_i2s_ex.h"`，两个都要） |
| `Src\main.c` | 加 `#include "audio_i2s.h"/"cli.h"`；`MX_USB_DEVICE_Init()` 后 `Cli_Init()`；L75 `AudioI2S_Init();`；主循环 `Dashboard_Tick(); Cli_Tick(); DFU_Tick();`；枚举后 `AudioI2S_LogStart()` 与 `[SYS] board=%s build=v3.1` | 初始化在 `MX_USB_DEVICE_Init()` 之后；打印只在 USB 枚举后一次 |
| `build-gcc\Makefile` | L26-34 `AUDIO ?= off` / 输出目录加 `_audio`；L68 `DEFINES` 加 `$(AUDIO_DEF)`；L108-109 横幅打印 audio；L154-156 `both_audio` 目标 | 默认构建路径/行为不变（`build/`、`build_formal/`） |
| **未改** | `dashboard.c` 车辆/换挡逻辑、`rs_dash.c`、UI 布局、40ms 帧时序 | 音频全部在 `AudioI2S_Init()` 与 DMA 中断里，主循环只多一次空调用（宏关时） |

## 2. 验证板飞线接线表（F411 开发板 + MAX98357A 模块 + Ø20 4Ω）

> 依据 `docs\audio-hardware-bom.md` §1–§2。**接线前先核实物丝印**（模块可能 7/8/9 脚，顺序有差异）。

| F411 开发板 | MAX98357A 模块 | 说明 |
|---|---|---|
| **5V（USB）** | VIN | 优先 5V（3.2W/4Ω）；模块就近 100nF+10µF 到 GND，长线加磁珠 |
| **GND** | GND | **先接这根**；单点共地，别和屏背光/充电大电流共线 |
| **PB13**（I2S2_CK，AF5） | BCLK | 32kHz/16bit 时 **1.024MHz** |
| **PB12**（I2S2_WS，AF5） | LRC | **32.000kHz** |
| **PB15**（I2S2_SD，AF5） | DIN | I2S 数据 |
| — | SD（MODE） | 见下：悬空/分压到 0.16–0.77V = (L+R)/2；>1.4V = 左声道；<0.16V = 关断 |
| — | GAIN | **悬空 = 9dB**（上电锁存，验证板先用 9dB 便于暴露底噪/削顶；正式版建议 6dB 接 VIN） |
| — | OUT+ / OUT− | 喇叭两端（Ø20 4Ω，极性无所谓，接反只是相位反）；**BTL 差分，绝不能一端接 GND/外壳** |

要点：
- **SD 接法**：本固件 L/R 写同值，所以 SD 接 3.3V（左声道）也能出声；但想严格走 (L+R)/2 混音，请：
  - 先不接 SD，用万用表量模块 SD 脚电压——Adafruit 类模块用 1MΩ 上拉到 VIN、芯片内部 100kΩ 下拉，5V 时约 **0.45V**，正好落在 (L+R)/2 区间，可直接用；
  - 若量到 >1.4V（模块把 SD 硬拉高），在 SD 与 GND 之间加 **100kΩ** 拉到约 0.4–0.5V（会与上拉分压），或在 SD 与 GND 间用 1M/100k 分压网络。
  - **改 SD/GAIN 必须断电重上电**（上电锁存）。
- 飞线 ≤20cm；BCLK/DIN 分开走，别和屏 SPI 线捆一起；喇叭线用双绞，减少 330kHz PWM 辐射干扰屏/编码器。
- 上电顺序：**断电接线 → 万用表查 OUT± 对 VIN/GND 无短路 → 上 5V → MCU 运行**。关断反序：先停固件/断电。
- pop：模块 SD 常使能，上电/复位/掉电可能有轻微爆音；后续可用备用 GPIO 控制 SD（PCB 预留）或加 RC 延时。

### 2.1 市售 MAX98357 模块（BGA + 已焊排针，¥3.86）核对（2026-11-30）

> 来源：用户提供的商品页「MAX98357 BGA封装模块【已焊排针】」7 针。**结论：与验证板方案匹配，可直接用**；正式板仍用 TQFN 裸片。

| 项 | 我们 demo 的配置 | 该模块 | 判定 |
|---|---|---|---|
| 接口/格式 | I2S2 主机、Philips 16 bit 标准帧、32 kHz | I2S / LJ / TDM，8–96 kHz | ✅ |
| 主时钟 | 无 MCLK（`I2S_MCLKOUTPUT_DISABLE`） | 无需 MCLK | ✅ |
| 时序 | BCLK 1.024 MHz / LRC 32.000 kHz | 由主机给 | ✅ |
| 电源 | 验证板 5V（USB）；正式板 VSYS 3.0–4.2 V | VCC 2.5–5.5 V | ✅（3.3 V 时输出约 1/3） |
| 喇叭 | Ø20 4Ω（demo）/ Ø15 8Ω（正式） | 4Ω 3.2 W @5V；8Ω 1.8 W | ✅ BTL，禁止一端接地 |
| 增益 | 跳线 3/6/9/12/15 dB，建议 6–9 dB | 同档可选 | ⚠️ 模块可能自带分压，以实测为准 |
| 关断/声道 | SD 接 3V3（左声道）或分压 | SD 拉低 = 关断 | ✅ |
| 封装 | 正式板 BOM = `MAX98357AETE+T`（TQFN-16） | BGA/WLP 模块 + 排针 + 端子 | ❌ 只用于 demo，不能贴正式板 |

必须注意：

1. **针序按丝印对名，不按排针顺序**：该模块 7 针为 `LRC / BCLK / DIN / GAIN / SD / GND / VCC`，与上表逐名对应。
2. **固件前提**：交付的 `仪表盘固件-dev-v2d.hex` 是 `AUDIO=off`，**没有任何 I2S 输出**；要出声必须烧 `AUDIO=on`（1 kHz 自检）或 `AUDIO=on ENGINE=on`（声浪）版本。
3. **SD / GAIN 上电锁存**：改接法必须断电重上电；先量 SD 脚电压（0.16–0.77 V = (L+R)/2，>1.4 V = 左声道，<0.16 V = 关断）。
4. **开发板共用脚（新发现）**：KIT 板 `PB12 = W25QXX_CS`、`PB13/PB15 = SPI2`（与板载 SPI Flash、SD 座共用，SDK 另有 `SPI2_W25QXX` 例程佐证）。把 PB12 当 LRC 会让 Flash 的 CS 以 32 kHz 被随机拉低、并收到音频数据——不影响 MCU 启动（内部 Flash），但建议断开 Flash CS（若有 0Ω/跳线）或确认 Flash 里没有要保留的内容。
5. **功率**：标称 3.2 W 是 5V/4Ω/10% THD；Ø20 4Ω 2 W 喇叭别开满，先用 9 dB 档 + 软件限幅。
6. **VCC 接 3.3V 也可以**（芯片 2.5–5.5 V），但输出功率约为 5V 的 43%（3.3V/8Ω ≈ 0.6 W），且 3.3V 与 MCU/LCD 共轨——class-D 电流尖峰会污染这条轨（表现为屏闪/底噪/偶发复位）。若用 3.3V：就近加 100 µF + 0.1 µF，音量先 9 dB。**SD 接 3.3V 与 VCC 无关**（SD 只是逻辑脚，>1.4 V 即左声道使能；本固件 L/R 同值）。

## 3. 时钟与帧格式（零误差推导，代码注释同）

**PLLI2S → I2SCLK**（来源：RM0383 §6.3.2 PLLI2S 时钟树；HAL 1.8.2 `stm32f4xx_hal_rcc_ex.h` `RCC_PLLI2SInitTypeDef`）：

| 项 | 值 | 说明 |
|---|---|---|
| HSE | 25 MHz | 工程 `SystemClock_Config` 已用 HSE 25MHz |
| PLLI2SM | **25** | VCO 输入 = 25/25 = **1MHz**（F411 范围 2–63） |
| PLLI2SN | **256** | VCO = 1×256 = **256MHz**（F411 要求 ≥192） |
| PLLI2SR | **5** | I2SCLK = 256/5 = **51.2MHz** |

**HAL 分频计算**（`stm32f4xx_hal_i2s.c:336-422`，MCLK 关闭分支）：

```
packetlength = 16bit 数据 -> 16；Philips 标准（双声道）-> ×2 = 32
tmp  = (((51.2MHz / 32) * 10) / 32000) + 5 = 505；tmp /= 10 -> 50
i2sodd = 50 & 1 = 0；i2sdiv = 50/2 = 25
I2SPR = 25 -> 实际分频 = 2*25 + 0 = 50
BCLK = 51.2MHz / 50 = 1,024,000 Hz
fS   = 1,024,000 / 32 = 32,000 Hz（整数分频，零误差）
```

**帧格式**：`I2S_DATAFORMAT_16B`（16bit 数据 / 16bit 标准帧，32 BCLK/帧）、`I2S_STANDARD_PHILIPS`、`I2S_CPOL_LOW`、`I2S_MCLKOUTPUT_DISABLE`（MAX98357A 不需要 MCLK）、`I2S_CLOCK_PLL`。
> 说明：research 方案早期版本写过 `16B_EXTENDED` + BCLK 1.024MHz，两者不匹配（16B_EXTENDED 是 32bit 帧即 64 BCLK/帧 → 2.048MHz）。`audio-port-plan.md` 已更新为 **16B 标准帧**，本固件与新版方案、`audio-hardware-bom.md` §1.2 一致：**32 BCLK/帧 → BCLK=1.024MHz**，`I2S_DATAFORMAT_16B`。

**不盲信 HAL 版本**：`HAL_RCCEx_PeriphCLKConfig()` 在 HAL 1.8.2 的 F411 分支确实会写 PLLI2SM（`stm32f4xx_hal_rcc_ex.c:2541-2590` → 宏 `__HAL_RCC_PLLI2S_I2SCLK_CONFIG`，`stm32f4xx_hal_rcc_ex.h:6000`），但 `audio_i2s.c:98` 配置后仍**读回 `RCC->PLLI2SCFGR` 复核 25/256/5**，不符即 `err=1` 并在串口报 `[I2S] not started`（避免不同 HAL/示例不写 PLLI2SM 的坑）。

## 4. 固件行为

- **启动顺序**（`Src\main.c`）：`MX_USB_DEVICE_Init()` → `Cli_Init()` → `AudioI2S_Init()` → `while(1){ Dashboard_Tick(); Cli_Tick(); DFU_Tick(); }`。音频初始化不阻塞车辆逻辑（I2S 外设由 DMA 独立跑，主循环零负担）；`Cli_Tick()` 无完整行时立即返回，不增加帧时间。
- **`AudioI2S_Init()`**（`Src\audio_i2s.c`）：
  1. `audio_clock_config()`：配 `RCC_PERIPHCLK_I2S` + PLLI2S 25/256/5，并读回复核；
  2. `HAL_I2S_Init()` → 触发 `HAL_I2S_MspInit()`：PB12/13/15 → **AF5**；`DMA1_Stream4` Channel0、内存→外设、半字宽、循环、HIGH、FIFO 关；NVIC 优先级 **5**（低于 SysTick）；
  3. 填满 2 个半缓冲（各 256 帧，L/R 同值），`HAL_I2S_Transmit_DMA(..., 1024halfword)` 启动循环 DMA。
- **缓冲**：2×256 帧 = 512 帧/2KB（`s_audio_buf[1024]`）；每半缓冲 256/32000 = **8ms**；HT/TC 中断（`HAL_I2S_TxHalfCpltCallback`/`HAL_I2S_TxCpltCallback`）各重填 256 帧，**ISR 内只做整数查表/存储，无 printf/浮点**。
- **波形**（修复版）：128 点正弦表 + 32 位相位累加器（`audio_i2s.c`），默认 1kHz（1kHz 时每周期 32 样本）；`tone <freq>` 改相位步长、`tone off` 时填 0（DMA 不停）；幅度 `AUDIO_AMP_Q15 = 8192` = 0.25FS ≈ **-12.04dBFS 峰值**。
- **串口输出**（USB 枚举后仅一次，`AudioI2S_LogStart()` → `AudioI2S_Banner()`）：
  - 成功：`[I2S] start fs=32000` + `[I2S] bclk=1024000 16bit dma=2x256f ht=<n> tc=<n>`（n 为启动到打印时的半/全满中断计数，应非 0、近似相等）
  - 失败：`[I2S] not started err=<1|2|3|4>`（1=PLL 配置/复核、2=DMA init、3=HAL_I2S_Init、4=HAL_I2S_Transmit_DMA）
- **日志修复（修复版）**：`usb_printf()` 在 CDC 忙（上一包未完）时最多等 20ms 再发，连续 3 行横幅不再丢；超时丢弃本行但不长时间阻塞主循环。1Hz `[DASH]` 日志开销不变（正常一包 <1ms）。
- **宏关**（`AUDIO_BRINGUP=0`，默认）：`audio_i2s.c` 只编空函数；不初始化 I2S/PLLI2S/DMA、不产生任何日志、不影响 40ms 车辆主循环；CLI 仍编入（`tone` 会提示 `[I2S] audio not built`），无其他输出。
- 顺带修正启动横幅：`[SYS] board=%s build=v3.1`。

### 4.1 CDC 行命令（v3.1 修复版）

行结束 `\r\n`，不区分大小写；命令解析在 `Src\cli.c` 的 `Cli_Tick()`（主循环，无完整行立即返回）。

| 命令 | 动作 | 串口回显 |
|---|---|---|
| `tone on` | 打开正弦，用上次频率（默认 1kHz） | `[I2S] tone on 1000 Hz` |
| `tone off` | 静音（DMA 继续跑，填 0） | `[I2S] tone off` |
| `tone <20..8000>` | 打开正弦并设频率（超范围夹取；0=off） | `[I2S] tone on 2000 Hz` |
| `i2s?` | 打印 I2S/DMA 统计 | `[I2S] stats started=1 fs=32000 bclk=1024000 ht=<n> tc=<n>` |
| `boot?` | 重打板型 + I2S 横幅（验证日志通路） | `[SYS] board=... build=v3.1` + `[I2S] start...`/`[I2S] bclk...` |
| `DFU` | 请求跳系统 bootloader（危险，仅在需要升级时发） | `[SYS] DFU: CDC -> system bootloader @0x1FFF0000` 后跳转 |
| 其它 | 忽略 | `[SYS] CDC cmd ignored: <原文>` |

## 5. 构建与产物

Windows PowerShell（本机，路径按 AGENTS/前几版说明）：

```powershell
$make='D:\7_cubeIDE\STM32CubeIDE_1.17.0\STM32CubeIDE\plugins\com.st.stm32cube.ide.mcu.externaltools.make.win32_2.2.0.202409170845\tools\bin'
$gcc ='D:\7_cubeIDE\STM32CubeIDE_1.17.0\STM32CubeIDE\plugins\com.st.stm32cube.ide.mcu.externaltools.gnu-tools-for-stm32.12.3.rel1.win32_1.1.0.202410251130\tools\bin'
$env:Path = "$make;$gcc;$env:Path"
$mk = "$make\make.exe"
$dir = 'E:\6_harness\car-edc\f4_vcp_dash\build-gcc'

& $mk -C $dir all                          # 默认：验证板 + 音频关（= v3.0 基线）
& $mk -C $dir BOARD=formal all             # 正式版 + 音频关
& $mk -C $dir AUDIO=on all                 # 验证板 + 音频开启（本次产物）
& $mk -C $dir BOARD=formal AUDIO=on all    # 正式版 + 音频开启
# 或一次编两版：& $mk -C $dir both   /  & $mk -C $dir both_audio
```

产物与占用（`arm-none-eabi-size` 实测，2026-11-25 22:58，**日志修复版**）：

| 构建 | 目录 | text | data | bss | RAM（data+bss） | ROM（text+data） |
|---|---|---|---|---|---|---|
| VAL / AUDIO=off | `build-gcc\build\` | 62484 | 572 | 80300 | **80872 B（61.70%）** | **63056 B（12.03%）** |
| FORMAL / AUDIO=off | `build-gcc\build_formal\` | 61488 | 564 | 80276 | **80840 B（61.68%）** | **62052 B（11.84%）** |
| VAL / AUDIO=on | `build-gcc\build_audio\` | 67284 | 584 | 82536 | **83120 B（63.42%）** | **67868 B（12.95%）** |
| FORMAL / AUDIO=on | `build-gcc\build_formal_audio\` | 66288 | 576 | 82512 | **83088 B（63.39%）** | **66864 B（12.75%）** |

说明：修复版相对上一版（22:52）默认构建 RAM +64 B / ROM +672 B（CLI 行缓冲与命令字符串）；audio 构建 RAM +80 B / ROM +1028 B（可变频率相位步长含 64 位除法 + 命令表）。audio 相对 off 的增量：**RAM +2248 B / Flash +4812 B**（2KB DMA 双缓冲 + 句柄/计数器 + 表）。余量仍充足（RAM 余约 47.9KB、Flash 余约 456KB），task-12 的 7 biquad/混音预算（RAM 3.2KB/Flash 11KB）放得下。

交付产物（`f4-preview\`，2026-11-25 22:58，**已覆盖旧同名文件**）：

| 文件 | 大小 | SHA256（前 16 位） |
|---|---|---|
| `f4_vcp_dash_v31_i2s.hex`（VAL，待烧） | 191002 B | `E695F0015AEAF30E…` |
| `f4_vcp_dash_v31_i2s.bin`（VAL） | 67876 B | `3FFE1A38864A1818…` |
| `f4_vcp_dash_v31_i2s_formal.hex`（FORMAL） | 188175 B | `ABEF923F78E18788…` |
| `f4_vcp_dash_v31_i2s_formal.bin`（FORMAL） | 66872 B | `C21C994E880FEEF0…` |

编译告警：四个配置 `-Wall` 下 **0 warning / 0 error**（仅链接期 libnosys `_close/_lseek/_read/_write is not implemented` 正常告警；PowerShell 会误报 exit 1，看输出 `--- f4_vcp_dash build OK ---`）。完整构建日志：`f4-preview\_build_v31_logfix.log`。

## 6. 上板验证步骤（烧录后，在验证板执行）

> 烧录由 lead 统一安排；本固件在验证板上一次烧 `f4_vcp_dash_v31_i2s.hex` 即可（含 v3.0 双板/DFU 全部功能 + 音频）。

1. 断电，按 §2 接线（**先 GND、再信号、最后 5V**），万用表确认 OUT+/OUT− 对 VIN/GND 无短路、喇叭两脚 2–4Ω。
2. 上 5V，接 USB 到 PC（CDC：COM 口），打开串口终端（115200 或任意波特率，CDC 不限速）。
3. 看启动日志：`[USB] CDC configured, log start` → `[SYS] board=VALIDATION build=v3.1` → **`[I2S] start fs=32000`** → `[I2S] bclk=1024000 16bit dma=2x256f ht=<n> tc=<n>`。
   - 若出现 `[I2S] not started err=<n>`，按 §8 第 2 步处理。
4. **耳朵**：应听到连续、纯净的 1kHz 蜂鸣（不是断续/沙沙/爆音）；音量偏小属正常（-12dBFS）。
5. **示波器/逻辑分析仪**（有则做，最强判据）：
   - PB13（BCLK）：**1.024MHz** 方波，±0.1% 内（51.2M/50 精确）；
   - PB12（LRC）：**32.000kHz**，占空比 50%；
   - PB15（DIN）：在 LRC 边沿后出现 16bit 数据（L/R 同值 → 两半帧数据相同）；
   - MAX98357A SD 脚：0.16–0.77V（(L+R)/2）或 >1.4V（左声道，本固件也能响）。
6. **DMA 不 underrun**：ht/tc 计数在启动日志应非 0 且近似相等；若听到周期性断音，查主循环是否被卡（换挡/DFU 正常不该卡）、中断优先级（DMA1_Stream4=5，SysTick=0）。
7. 顺带回归 v2.9 车辆逻辑（见 `docs\fw-上板验证清单.md` §2/§5）：`[DASH]`、`[SHIFT]`、`[THR]`、`[TURN]` 应不受音频影响。
8. **CDC 行命令自检（修复版，重点验证日志不再丢行）**：串口终端逐条发送（每条回车）：
   - `i2s?` → `[I2S] stats started=1 fs=32000 bclk=1024000 ht=<n> tc=<n>`（ht/tc 应持续增长）
   - `tone off` → `[I2S] tone off`，声音停；ht/tc 仍增（DMA 在跑静音）
   - `tone on` → `[I2S] tone on 1000 Hz`，恢复 1kHz
   - `tone 2000` → `[I2S] tone on 2000 Hz`，音调明显升高（示波器 LRC 仍 32kHz、BCLK 仍 1.024MHz，PB15 波形周期变密）
   - `boot?` → 立刻重打 `[SYS] board=... build=v3.1` + `[I2S] start`/`[I2S] bclk` 三行（验证连续多行不再丢）
   - `DFU` → 打印 `[SYS] DFU: CDC -> system bootloader @0x1FFF0000` 后跳 bootloader（**仅在准备升级固件时发**；发完板子会变成 0483:DF11，需重新上电才回应用）

## 7. 电平 / CPU 估算与调音量

- **数字电平**：峰值 8192 LSB = 0.25 FS = **-12.04dBFS**；正弦 RMS = 8192/√2 ≈ 5793 = **-15.05dBFS**。
- **功率粗估**（5V/4Ω，9dB 档，0dBFS 参考 3.2W@10%THD）：-15dB → 约 **0.1W**；Ø20 喇叭 85–90dB/W/m → 1m 约 **75–80dB SPL**，30cm 约 85–90dB。**仅工程估算，实际以耳朵/手机 dB 计为准。**
- **CPU**：每 8ms 回填 256 帧（整数查表 + 2 次半字写）≈ 2500 cycles → 约 **0.33% CPU**；加 DMA 中断开销 <0.5% @96MHz（声浪主体算法预留 5–8%，见 plan）。
- **要更响**（临时验证）：把 `audio_i2s.c` 的 `AUDIO_AMP_Q15` 改 16384（-6dBFS，约 0.4W）或 2/3 FS；不建议直接 32767（0dBFS 易削顶/爆音）。
- **要更低底噪**（正式版）：GAIN 改 6dB（GAIN 接 VIN，上电锁存），软件增益补偿。

## 8. 无声 / 异常排查 5 步（依据 audio-hardware-bom §2.3）

1. **供电 / SD**：万用表量 VIN（4.5–5.5V）、SD 电压。SD <0.16V = 关断；3.3V 直连 = 左声道（本固件 L/R 同值仍响）；0.16–0.77V = (L+R)/2 最佳。
2. **时钟 / 固件**：先看串口有没有 `[I2S] start fs=32000`。
   - 有 `[I2S] not started err=1` → PLL 配置或读回复核失败（查 HSE 是否 25MHz 起振、`HAL_RCCEx_PeriphCLKConfig` 返回值）；
   - `err=2` → DMA1_Stream4 初始化失败（查 DMA1 时钟、Stream 冲突）；
   - `err=3` → `HAL_I2S_Init` 失败（查 GPIO AF5/参数）；
   - `err=4` → `HAL_I2S_Transmit_DMA` 失败（查 hdmatx 链接）。
   - 有串口但示波器 PB13 无 1.024MHz → I2S 外设没启动/时钟源没选 PLLI2S。
   - 启动只看到 `[USB] CDC configured`、缺 `[SYS]`/`[I2S]` 行 → 确认烧的是 **22:58 日志修复版**（hex sha256 前16 `E695F0015AEAF30E`）；修复版 `usb_printf` 会等上一包 CDC 发完（≤20ms）再发下一行。
   - 命令无回显 → 确认终端发送的是 `\r\n` 结尾整行、行内无其它字符；`AUDIO=off` 构建下 `tone` 只回 `[I2S] audio not built`。
3. **输出接法**：喇叭**跨接** OUT+/OUT−（量 2–4Ω）；任一端接 GND/外壳 = 无声或半波失真。
4. **软件/DMA**：ht/tc 是否非 0；有断音查主循环阻塞或优先级；确认烧的是 `_v31_i2s.hex` 而不是默认构建（默认构建 `AUDIO=off`，无 I2S 日志、无声音）。
5. **换件/干扰**：换模块/喇叭/杜邦线；底噪大查 5V 纹波与共地（与屏背光/SPI 共线最常见）、飞线过长、喇叭线未双绞。

## 9. 风险 / 未验证项 / 回滚

1. **未实测**：本机只编译级验证（无 MAX98357A 实物在手/未烧录），接线表依据 `audio-hardware-bom.md`，模块实物丝印与 GAIN/SD 实际接法需首次上电前用万用表核对。
2. **GAIN/SD 上电锁存**：改档必须断电重上电，否则不生效。
3. **pop / 底噪**：SD 常使能、上电/复位/掉电可能有轻微爆音；5V 与屏共地可能引入底噪。正式版建议 GAIN 6dB + SD 用 GPIO 控制。
4. **RAM 占用升到 63.42%**（余约 47.9KB、Flash 余约 456KB）：task-12 声浪算法预算（RAM 3.2KB/Flash 11KB）仍需实测复核；若紧张可降 DMA 缓冲到 2×128 帧（4ms）。
5. **`usb_printf` 有边界重试**：CDC 忙时最多阻塞 20ms/条（正常一包 <1ms，仅连续 burst 才有等待）；极端情况（主机不取数据）仍可能丢行但不会死等。若后续加入高码率日志（每帧 SHIFT/THR），再升级为环形缓冲 + 主循环 drain。
6. **采样率固定 32kHz**：未做 44.1/48k 切换；MAX98357A 支持，但当前 PLL 参数只对 32k 零误差。
7. **正式版 Ø15 vs Ø20 待用户拍板**（见 audio-hardware-bom §3）：Ø15 低频弱，验证板用 Ø20。
8. **回滚**：`make all`（不传 `AUDIO=on`）即回无音频行为（仍含 v3.1 修复版 CLI/日志修复）；HAL i2s 文件保留不影响（未引用时被 `--gc-sections` 裁掉）。

## 10. 文件清单

- 固件：`Src\audio_i2s.c`、`Inc\audio_i2s.h`、`Src\cli.c`、`Inc\cli.h`、`Src\usbd_cdc_if.c`（GBK）、`Src\dfu.c`、`Src\main.c`、`Inc\board_config.h`、`Inc\stm32f4xx_hal_conf.h`、`Drivers\STM32F4xx_HAL_Driver\{Src,Inc}\stm32f4xx_hal_i2s*`、`build-gcc\Makefile`
- 产物：`f4-preview\f4_vcp_dash_v31_i2s.hex/.bin`、`f4-preview\f4_vcp_dash_v31_i2s_formal.hex/.bin`（2026-11-25 22:58 日志修复版）
- 构建日志：`f4-preview\_build_v31_logfix.log`（上一版 `_build_v31_audio.log` 保留）
- 补丁脚本：`f4-preview\_patch_logfix_v31.py`（GBK 读写 `usbd_cdc_if.c`，带匹配数断言）
- 本文档：`docs\fw-i2s-bringup.md`
- v3.2 声浪引擎（task-12）已实现：7 biquad/点火脉冲/事件层替换正弦填充，详见 **§11** 与 `docs\fw-audio-engine-v1.md`。

## 11. v3.2 声浪引擎版（AUDIO=on ENGINE=on）

> 在 §5 的音频构建基础上多传 `ENGINE=on`（自动带 `AUDIO=on`；构建目录后缀 `_engine`）。
> 硬件接线**不变**（§2）；烧录后 I2S2 输出排气声浪，不再输出 1kHz 正弦。

```powershell
$mk  = "$make\make.exe"; $dir = 'E:\6_harness\car-edc\f4_vcp_dash\build-gcc'
& $mk -C $dir BOARD=val    ENGINE=on all    # → build-gcc\build_audio_engine\
& $mk -C $dir BOARD=formal ENGINE=on all    # → build-gcc\build_formal_audio_engine\
```

产物（`f4-preview\`，2026-11-25 23:1x）：

| 文件 | 大小 | SHA256（前 16 位） |
|---|---|---|
| `f4_vcp_dash_v32_engine.hex`（VAL，待烧） | 221496 B | `850BAC34040C8683…` |
| `f4_vcp_dash_v32_engine_formal.hex`（FORMAL） | 218656 B | `82B177501B1E2F67…` |

尺寸：VAL/engine RAM 84504 B（64.47%）/ ROM 78716 B（15.01%）；FORMAL/engine 84472 B（64.45%）/ 77712 B（14.82%）；
引擎增量（相对 AUDIO=on）RAM +1384 B、Flash +10840 B。默认与 `AUDIO=on` 构建的产物与 §5 完全一致。

固件行为差异（仅 ENGINE=on 构建）：

- 启动横幅多 `[SYS] audio engine v3.2 (AUDIO_ENGINE=1)` 与 `[I2S] engine=1 biquads=7`；
- **`tone on/off/<freq>` 禁用**：回 `[I2S] engine mode: tone disabled`（避免与声浪混音冲突）；
- 新命令 **`audio?`** → `[AUDIO] engine=1 fs=32000 block=256 rpm=<n> load=<n>% peak=<n> rms=<n> cpu=<x.y>%`
  （`peak/rms` 为 0..32767 的块统计，`cpu` 为 DWT 实测上一块渲染周期占比 → **上板必看**）；
- 其它命令（`i2s?`/`boot?`/`DFU`）行为不变。

风险提示：CPU 静态估算约 12~15% @96MHz（高于 research 8% 预算，真值以 `audio?` 实测为准）；
算法/事件表/预算/离线验证数据/回滚见 `docs\fw-audio-engine-v1.md`。
