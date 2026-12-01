# REPORT-build.md — F4_LCD（STM32F411CEU6）arm-none-eabi-gcc 命令行构建报告

- 生成时间：2026-11-25 10:11 左右（最终验证快照）
- 工程：`E:\6_harness\car-edc\F4_LCD`（原 Keil MDK 工程 `MDK-ARM\F4_LCD.uvprojx`）
- 构建目录：`E:\6_harness\car-edc\F4_LCD\build-gcc\`
- 本次快照对应源码：`Core/Src/dashboard.c` 28632 B @10:10:13、`Core/Src/main.c` 6015 B @10:07:57（已接入仪表盘），
  干净构建 exit 0

## 1. 结论（TL;DR）

| 项目 | 结果 |
|---|---|
| 一键构建 | **通过**：`build-gcc\build.cmd`（可选 `-Clean`） |
| 编译错误 | **0 error** |
| 编译告警 | **2 条**（均来自 `dashboard.c` 的未使用局部变量，不影响功能） |
| 链接告警 | 8 条（`--specs=nosys.specs` 的 syscall 桩，属预期，详 §7） |
| 输出文件 | `build\F4_LCD.elf` 432912 B、`build\F4_LCD.bin` 62012 B、`build\F4_LCD.hex` 174478 B、`build\F4_LCD.map` 669463 B |
| Flash 占用 | **62012 B / 512 KB = 11.83%**（`text 61100 + data 900`） |
| RAM 占用 | **46032 B / 128 KB = 35.12%**（`data 900 + bss 45132`，含 32 KB 画布 `s_cvbuf`） |
| 工程源码改动 | **无**。除 `build-gcc\` 内新建文件外，`Core/`、`Drivers/`、`USB_DEVICE/`、`Middlewares/`、`MDK-ARM/` 一个字节都没有改 |

一键构建实测：干净构建（`-Clean`）约 **2.6 s**，增量空构建约 **0.2 s**（8 并行 job）。

## 2. 怎么构建

### 2.1 一键脚本（推荐）

```bat
cd /d E:\6_harness\car-edc\F4_LCD\build-gcc
build.cmd                :: 增量构建
build.cmd -Clean         :: 先删 build，再全量构建
build.cmd -Clean -Jobs 4 :: 指定并行 job 数（默认 = CPU 核数）
```

- `build.cmd` 只是给 `build.ps1` 套了一层 `powershell -NoProfile -ExecutionPolicy Bypass -File`：
  本机 PowerShell 5.1 执行策略是 `RemoteSigned`，直接 `.\build.ps1` 会报“未对文件进行数字签名”。
- 双击 `build.cmd`（不带参数）时脚本会在结束处 `pause`，方便看结果；命令行带参数时不停。
- 日志固定写到 `build-gcc\build.log`（每次运行覆盖/追加；`-NoLog` 可关闭）。
- 退出码：成功 `0`，失败非 0（可直接接 CI）。

### 2.2 纯 make 方式（不经过 PowerShell）

```bat
:: 需要把 CubeIDE 的 make 目录显式告诉 make
set MAKE_EXE=D:\7_cubeIDE\STM32CubeIDE_1.17.0\STM32CubeIDE\plugins\com.st.stm32cube.ide.mcu.externaltools.make.win32_2.2.0.202409170845\tools\bin\make.exe
%MAKE_EXE% -C E:\6_harness\car-edc\F4_LCD\build-gcc -j8 all
%MAKE_EXE% -C E:\6_harness\car-edc\F4_LCD\build-gcc clean
%MAKE_EXE% -C E:\6_harness\car-edc\F4_LCD\build-gcc size
```

Makefile 已 `export PATH := $(MAKE_BIN);$(GCC_BIN);...` 并把 `SHELL/MKDIR/RM` 指到绝对路径，所以
**不需要**预先配置 PATH 也能直接跑 `make.exe`（实测通过）。注意 `clean` 与 `all` 要**分两次**
调用：`make -j clean all` 会让 clean 和链接并行，把 build 目录删掉导致失败（脚本里已经分成两步）。

### 2.3 构建产物

```
build-gcc\build\F4_LCD.elf    调试/符号用（含 -g DWARF）
build-gcc\build\F4_LCD.bin    裸 flash 镜像（从 0x08000000 起，61 828 B）
build-gcc\build\F4_LCD.hex    Intel HEX（烧写用）
build-gcc\build\F4_LCD.map    链接 map，查符号/体积
```

烧写：`STM32CubeProgrammer` 选 `.hex` 或 `.bin`（bin 的起始地址填 `0x08000000`）即可，
也可用 `STM32_Programmer_CLI -c port=SWD -w build\F4_LCD.hex -v -rst`。

## 3. 工具链与环境

| 组件 | 路径 / 版本 |
|---|---|
| gcc | `D:\7_cubeIDE\STM32CubeIDE_1.17.0\STM32CubeIDE\plugins\com.st.stm32cube.ide.mcu.externaltools.gnu-tools-for-stm32.12.3.rel1.win32_1.1.0.202410251130\tools\bin\arm-none-eabi-gcc.exe`（GNU Tools for STM32 12.3.rel1，gcc 12.3.1） |
| make | `...\com.st.stm32cube.ide.mcu.externaltools.make.win32_2.2.0.202409170845\tools\bin\make.exe`（GNU Make 4.4.1_st）；同目录的 `sh.exe/mkdir.exe/rm.exe` 被 Makefile 直接绝对路径引用 |
| CMSIS/HAL 源码 | `C:\Users\zhuziheng\STM32Cube\Repository\STM32Cube_FW_F4_V1.28.2\`（工程内 `Drivers/` 已有副本，构建用工程内副本） |
| 启动文件 | `STM32Cube_FW_F4_V1.28.2\Drivers\CMSIS\Device\ST\STM32F4xx\Source\Templates\gcc\startup_stm32f411xe.s` → 已复制为 `build-gcc\startup_stm32f411xe.s`（工程原本只有 Keil 的 arm 汇编启动文件） |
| 链接脚本 | 工程原本没有 gcc 用的 `.ld`；以 FW 包里同容量几何的 `Projects\STM32446E-Nucleo\Examples\GPIO\GPIO_IOToggle\STM32CubeIDE\STM32F446RETX_FLASH.ld` 为蓝本，改写为 `build-gcc\STM32F411CEUx_FLASH.ld` |
| 设备几何 | Flash 512 KB @ `0x08000000`，RAM 128 KB @ `0x20000000`（与 uvprojx 的 IROM/IRAM 以及 STM32F411CEUx 一致） |

## 4. build-gcc 目录内容

| 文件 | 说明 |
|---|---|
| `Makefile` | 构建入口：`all / clean / size / rebuild`，目标 `build/F4_LCD.elf/.bin/.hex`，结束自动打印 `arm-none-eabi-size` |
| `startup_stm32f411xe.s` | 从 FW 包复制的 GCC 启动文件（向量表 + Reset_Handler + 默认弱中断） |
| `STM32F411CEUx_FLASH.ld` | 512K/128K 链接脚本：`.isr_vector` → `.text/.rodata` → `.data`(VMA RAM, LMA ROM) → `.bss` → `_user_heap_stack`（heap 0x200 / stack 0x400 为下限），`_estack = 0x20020000` |
| `build.ps1` | 实际构建逻辑：校验工具链 → 组 make 参数 → 打印版本/耗时/产物大小/size |
| `build.cmd` | 一键入口（绕过 PowerShell 签名策略），`%*` 透传 |
| `build.log` | 最近一次构建完整日志 |
| `build/` | 目标文件 `obj/**.o`、依赖文件 `obj/**.d`、以及 elf/bin/hex/map |

## 5. 构建配置（与 Keil 工程的对应关系）

源文件用**通配符**收集，主线程新增的 `.c` 自动进入构建，无需改 Makefile 或目录：

| 来源 | 通配 |
|---|---|
| 应用代码 | `../Core/Src/*.c`（现有 10 个，含新加的 `dashboard.c`）|
| HAL | `../Drivers/STM32F4xx_HAL_Driver/Src/*.c`（19 个，全编，靠 `--gc-sections` 裁掉未用）|
| LCD 组件 | `../MDK-ARM/Components/Devices/SPI_LCD/*.c`（3 个，注意该目录在 MDK-ARM 下）|
| USB 设备 | `../USB_DEVICE/App/*.c`（3）+ `../USB_DEVICE/Target/*.c`（1）|
| USB 中间件 | `Middlewares/.../Core/Src/*.c`（3）+ `Class/CDC/Src/*.c`（1）|

本次共 **40 个 C 文件 + 1 个启动汇编 = 41 个 .o**。

**通配符边界（会不会误纳入文件）**：`Core/Src/*.c` 只匹配该目录第一层、**不递归**，所以放在
`Core/Src/` 子目录（例如 `Core/Src/_old/`）里的文件不会被编进去，可当临时停放区。目前 `Core/Src` 的 10 个 `.c`
与 Keil `uvprojx` 的 `<FilePath>` 列表**完全一致**（`dashboard.c` 也已同时加进 Keil 工程）。
风险点：若以后把「Keil 里故意排除」或备份用的源文件（如 `main_old.c`、定义了重复 `main()`/同名全局函数的文件）
直接丢在 `Core/Src/` 下，gcc 会自动编译它 → 出现 duplicate symbol / 重复定义错误；此时把文件移到
`Core/Src` 的子目录或工程外即可，不用改 Makefile。HAL/中间件目录同样是全通配，未用函数会被
`--gc-sections` 裁掉，不会白占 Flash。

编译/汇编参数：

```
-mcpu=cortex-m4 -mthumb -mfpu=fpv4-sp-d16 -mfloat-abi=hard
-DUSE_HAL_DRIVER -DSTM32F411xE          # 与 uvprojx <Define> 完全一致
-std=gnu11 -Os -g -ffunction-sections -fdata-sections -Wall -MMD -MP
```

包含路径与 uvprojx `<IncludePath>` 一一对应：`Core/Inc`、`Drivers/STM32F4xx_HAL_Driver/Inc`(+`/Legacy`)、
`Drivers/CMSIS/Device/ST/STM32F4xx/Include`、`Drivers/CMSIS/Include`、`MDK-ARM/Components/Devices/SPI_LCD`、
`USB_DEVICE/App`、`USB_DEVICE/Target`、`Middlewares/.../Core/Inc`、`Middlewares/.../Class/CDC/Inc`。

链接参数：

```
-T STM32F411CEUx_FLASH.ld --specs=nano.specs --specs=nosys.specs
-Wl,--gc-sections -Wl,-Map=build/F4_LCD.map,--cref -Wl,--print-memory-usage
-Wl,-u,_printf_float   # 保留 printf/ vsnprintf 的 %f 浮点支持，见 §7.3
-lm
```

优化等级：gcc 用 `-Os`（Keil 工程设的是 -O3）。原因是本工程 Flash 有 512 KB、当前才用 12%，
省体积不是刚需；若后续画表/滤波觉得慢，可把 Makefile 的 `-Os` 改成 `-O2` 再测（体积会涨一些，
RAM 不受影响）。

## 6. 构建结果（本次快照）

### 6.1 size

```
   text    data     bss     dec     hex
  61100     900   45132  107132   1a27c   build/F4_LCD.elf
Memory region         Used Size  Region Size  %age Used
             RAM:       46032 B       128 KB     35.12%
             ROM:       62012 B       512 KB     11.83%
```

section 明细：`.isr_vector 408`、`.text 44724`、`.rodata 15768`、`.data 900`、`.bss 43596`、
`._user_heap_stack 1536`（_Min_Heap_Size 0x200、_Min_Stack_Size 0x400 计入）。

镜像头自检（`build/F4_LCD.bin` 前 8 字节）：`00 00 02 20 | dd 75 00 08`
→ 初始 MSP = `0x20020000`（RAM 顶），Reset_Handler = `0x080075DC`（向量表里的 thumb 位 `0x080075DD`），
`readelf -h` Entry point = `0x80075dd`，与 `.map` 中 `Reset_Handler` 一致 ✔

### 6.2 RAM 大户（`arm-none-eabi-nm --size-sort`）

| 符号 | 大小 | 说明 |
|---|---|---|
| `s_cvbuf` | 32768 | 仪表盘画布缓冲（`dashboard.c`），本次 RAM 从 11 KB 涨到 45 KB 的主因 |
| `UserRxBufferFS` / `UserTxBufferFS` | 2048 ×2 | USB CDC 收发缓冲 |
| `hpcd_USB_OTG_FS` | 1252 | USB PCD 句柄 |
| `line_buffer` / `hUsbDeviceFS` / `mem.0` / `USBD_StrDesc` / `cdc_rx_ring` / `g_tach` | 640 / 732 / 544 / 512 / 512 / 496 | 串口协议、USB 设备栈、转速等 |

RAM 还剩约 82 KB，加功能没问题；但若再开第二块 32 KB 画布要留意 128 KB 上限。

### 6.3 与 Keil 构建的对比

- Keil 旧构建（`MDK-ARM\F4_LCD\F4_LCD.build_log.htm`，2026-08-18，armcc V5.06，无仪表盘）：
  `Code=26284 RO-data=13864 RW-data=460 ZI-data=13484` → Flash 40608 B，RAM 13944 B。
- 本次 gcc（**含**仪表盘）：Flash 62012 B、RAM 46032 B。
- 可用 apples-to-apples 对照：gcc 在**加仪表盘之前**的基线是 Flash 51968 B（bin 51980 B）、RAM 12200 B。
  即 gcc 版比 Keil 版基线大约 **+11.4 KB Flash**，原因（按贡献排序）：
  1. `-Wl,-u,_printf_float`（让 `lcd_print` 支持 `%f`）约 **+12.7 KB**；
  2. newlib-nano vs ARM 标准库、GCC vs armcc 代码生成、`-Os` vs `-O3` 的差异（有正有负，净差不大）。
- 仪表盘本身给 gcc 版增加 Flash **+10032 B**（51980 → 62012），RAM **+33832 B**（主要是画布 32768）。

## 7. 告警 / 错误逐条结论

**编译错误：0 条。**

**编译告警（2 条，全部来自本次新加的 `dashboard.c`）：**

| 告警 | 结论 / 建议 |
|---|---|
| `../Core/Src/dashboard.c:308:13: warning: unused variable 'x' [-Wunused-variable]`<br>`../Core/Src/dashboard.c:308:16: warning: unused variable 'y'` | `gauge_prepare()` 里声明了 `int16_t x, y;` 但没用到。**无害**，不影响功能。建议主线程删掉这行声明（或真正使用时保留）；不改也能过编译。Keil armcc 下通常也会有类似 warning。 |

早期（10:07 前后）还出现过两条告警/错误，属于**主线程正在写文件时的时序现象，不是工程缺陷**，现已消失：

- `dashboard.c:852:24: error: 's_last_tick' undeclared` —— 当时 `dashboard.c` 还没写完（`s_last_tick` 定义在文件后面），
  文件写完后重新构建即通过。**提醒：构建时尽量避免和编辑同时进行，遇到莫名语法错误先重试一次。**
- `dashboard.c:257:5: warning: implicit declaration of function 'lcd_set_address'` —— 当时 `lcd.h` 还没加原型；
  现在 `lcd.h:45` 已有声明，告警已消失。

**链接告警（8 条，预期内，不需要处理）：**

```
(.text._close_r+0xc): warning: _close is not implemented and will always fail
...同样格式还有 _fstat / _getpid / _isatty / _kill / _lseek / _read / _write
```

原因：`--specs=nosys.specs` 提供的是“未实现”桩，newlib-nano 的 `vsnprintf` 等会引用这些 syscall。
本工程不用文件/控制台 I/O，这些桩不会被调用（`lcd_print` 只是内存里 `vsnprintf`），纯粹是链接期提示。
如需彻底消掉，可自己实现 `_write` 等强符号，或去掉 `nosys.specs` 自己提供 syscalls —— 不必要。

### 7.1 `stm32f4xx_hal_conf.h` 检查结果：不需要改

工程里已启用本工程用到的全部模块：HAL、I2C、SPI、PCD、GPIO、EXTI、DMA、RCC、FLASH、PWR、CORTEX；
`HSE_VALUE=25000000`、`HSI_VALUE=16000000`。gcc 构建直接复用，**没有动任何开关**。

### 7.2 链接脚本为什么自己写

工程只带 Keil 用的 `.sct`（分散加载文件），没有 gcc 的 `.ld`；FW 包里 F411 对应目录的工程模板里也没有现成的
`.ld`（只有 F446 的）。因此按 F446 同几何模板改写，容量/地址/栈顶/堆栈下限都按本板改好，已用 bin 头与
`--print-memory-usage` 双重验证。

### 7.3 `-Wl,-u,_printf_float` 的取舍（主线程请知悉）

`lcd_print()` 内部是 `vsnprintf`，若传入 `%f` 而链接时没有浮点 printf 支持，**输出会是空/错**（不会报错）。
因此默认加了 `-Wl,-u,_printf_float` 强制链接浮点格式化，代价约 **+12.7 KB Flash**（实测：去掉后
Flash 51968 → 39264 B）。当前 Flash 只用了 11.83%，建议保留；若主线程确认永远不打印小数，
可去掉 Makefile:88 的 `-Wl,-u,_printf_float` 省 12.7 KB。

## 8. 需要主线程注意的点

1. **新增 `Core/Src/*.c` 不用动构建**：Makefile 用通配符 + `-MMD` 依赖自动发现，`dashboard.c` 已被自动编入
   （本次构建日志里能看到 `CC ../Core/Src/dashboard.c`）。新增头文件放 `Core/Inc` 即可。
2. **构建与编辑别并发**：写文件过程中构建会看到“半截”源码（已实际遇到一次），报错先重试。
3. 当前 `main.c` 已调用 `Dashboard_Init(&lcd_desc)` / `Dashboard_Tick()`（main.c:31/114/129），链接正常；
   仪表盘已进镜像（`Dashboard_Tick` 1404 B、画布 32 KB 在 bss）。
4. `dashboard.c:308` 的 `x, y` 未使用告警建议顺手清掉（仅 1 行）。
5. 若后续想打印小数务必保留 `-u _printf_float`（见 §7.3）；若用 `%f` 前已去掉该开关，输出会静默为空。
6. 本构建与 Keil 工程**互不影响**：Keil 仍可照常打开 `.uvprojx` 编译；两边源码同一份
   （`dashboard.c` 已同时加入 uvprojx 的文件列表，当前两边文件集合一致）。gcc 专用的启动文件与 `.ld`
   只在 `build-gcc\` 里，不会被 Keil 引用。
7. 校验/烧写用 `build\F4_LCD.hex`（或 `.bin` 起始地址 0x08000000）；调试断点用 `.elf`。
8. 如需改优化等级：Makefile:78 的 `-Os` → `-O2`，改完跑 `build.cmd -Clean` 对比 size 即可。

## 9. 未改动工程文件的声明与复现

- 本次交付全部新增文件都在 `build-gcc\` 内：
  `Makefile`、`STM32F411CEUx_FLASH.ld`、`startup_stm32f411xe.s`、`build.ps1`、`build.cmd`；
  生成物在 `build-gcc\build\`，日志 `build-gcc\build.log`。
- `Core/`、`Drivers/`、`USB_DEVICE/`、`Middlewares/`、`MDK-ARM/` **未做任何修改**（本次快照期间这些目录的变化
  全部来自主线程的仪表盘开发）。
- 复现验证（任意一台装了同版本 STM32CubeIDE 的机器，路径一致即可）：

```bat
cd /d E:\6_harness\car-edc\F4_LCD\build-gcc
build.cmd -Clean
"D:\7_cubeIDE\...\gnu-tools-for-stm32.12.3.rel1.win32_1.1.0.202410251130\tools\bin\arm-none-eabi-size.exe" build\F4_LCD.elf
```

期望：退出码 0、`error:` 0 条、`text 61100 data 900 bss 45132`、`ROM 62012 B / 512 KB`（本次快照值）。
（数字会随主线程继续加代码而变，只要 ROM < 512 KB、RAM < 128 KB 即安全。）

## 10. 常见问题（Troubleshooting）

| 现象 | 原因 / 处理 |
|---|---|
| `.\build.ps1` 报“未对文件进行数字签名” | 本机 PS 策略 RemoteSigned 且脚本未签名 → 用 `build.cmd`，或 `powershell -ExecutionPolicy Bypass -File build.ps1` |
| 直接 `make` 报 `*** [Makefile:106: all] Error -1` | Windows 下 make 通过 PATH 解析 shell；Makefile 已 `export PATH` 指向工具目录，若仍报错，检查 `MAKE_BIN/GCC_BIN` 路径是否与安装一致（Makefile:28/29） |
| `make -j clean all` 偶发 “No such file” | clean 与 all 并行竞争；请分开两次调用（`build.cmd -Clean` 已处理） |
| 链接报 `undefined reference to ...` | 新增源文件若不在通配目录内需加进 Makefile；目前 Core/Src、LCD、USB、Middlewares 都已覆盖 |
| 运行到 `_close/...` 桩崩溃 | 本工程不调用文件 IO；若确实用了，需自己实现 syscalls 替换 nosys 桩 |
| 想给 Keil 用同一份链接信息 | Keil 仍用 `MDK-ARM\F4_LCD.sct`，不要在 Keil 里引用本目录 `.ld` |
