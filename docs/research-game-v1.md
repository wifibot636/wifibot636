# F411 本地开车游戏 + 编码器方向盘 可行性调研（v2）

> 范围更新（lead m00931）：**不做 PC USB HID 方向盘**，只做本地伪 3D 开车游戏，先调研不实现。
> 本文是 2026-11-26 第一版的重写版；原版里 HID 部分压缩为 §0.2 一段"为什么不做"，其余按新重点展开。
> 平台：STM32F411CEU6 96MHz / 128KB RAM / 512KB Flash，1.47" 320×172（原生 172×320）ST7789 SPI，SPI3 当前 12Mbit/s，EC11 编码器 20 脉冲/圈，声浪引擎已占 RAM 84.5KB / Flash 78.7KB / CPU 12~15%。
> 调研日期：2026-11-26。数据来源分两类：**本地实测/源码**（标"实测"）与**网上公开资料**（标链接）；网上数据可能有平台差异，已尽量注明。

---

## TL;DR（给决策者的 8 条）

1. **能跑，且 30fps 有把握**：同款 170×320 ST7789 面板在 ESP32 上 80MHz 稳定、8bit 基准 88fps^[1]；F411 + ST7789 有 **135×240 @32MHz 跑 60fps** 的公开项目^[2]，按像素数折算到我们 320×172 约 **26~35fps**；F4 + 170×320 + SPI DMA 的驱动也有现成开源^[3]。
2. **瓶颈是 SPI，不是 CPU**：全屏一帧 110,080B（880,640bit）→ @12Mbit **73.4ms(13.6fps)**、@24Mbit **36.7ms(27.2fps)**、@48Mbit **18.3ms(54.6fps)**；只刷道路区 320×120=76,800B → @24Mbit 25.6ms(39fps)。**首推 24Mbit，一步到位可上 48Mbit**（需要从 SPI3 换到 SPI1）。
3. **24Mbit 是零成本改动**：SPI3 在 APB1(48MHz) 上，分频 4→2 即可 12→24Mbit，只改 `spi.c` 一个字段；48Mbit 必须把屏幕引脚从 SPI3(AF6) 切到 SPI1(AF5)（PB3/PB5 同一对引脚，且 SPI1 在 APB2 96MHz 上）。
4. **DMA 必须做**：现有 `lcd_write_bulk()` 是**阻塞** `HAL_SPI_Transmit`^[4]（传输期间 CPU 全停），游戏里必须换 `HAL_SPI_Transmit_DMA` + 双带缓冲，否则 24Mbit 下每帧 CPU 被吃掉 25ms。
5. **渲染用"逐行/分带"而不是整帧缓存**：我们只有 43.5KB RAM 余量，全屏 110KB 必须切片（参考 lbthomsen 的 240×5 片、我们可 320×8=5,120B/带 ×2）；伪 3D 道路正好是"按扫描线填充"，天然适合分带。
6. **现成 STM32 伪 3D 赛车没有可直接搬的**：GitHub `pseudo3d` topic 34 个仓库全是 PC/游戏引擎实现^[5]；STM32 上只有 **F407 矢量 3D 15fps** 的论坛先例^[6]（三角形建模、无贴图、模型 <128KB）和 F429 Discovery 的 2D 俯视赛车^[7]（LTDC 硬件贴图，不是 SPI）。**算法照 OutRun 教程自己写，渲染按分带自己搭**。
7. **编码器手感：EC11 直连偏粗、可用；要"像方向盘"建议 4:1 减速或换 AS5600**（详见 §6）；固件里 `encoder.c` 现有 40ms 采样 + 200ms 锁死是"菜单旋钮"逻辑，**必须重写**才能当方向盘。
8. **推荐路线：A 伪 3D（8~12 人日）为主，先做 1~2 天 SPI/DMA 管线验证（§7），C 像素卷轴可作为"能玩"的最小 demo**。与声浪引擎共存可行（CPU 预算 ~25~35% @30fps），但需要给音频固定优先级。

---

## §0 范围与结论

### 0.1 本次要回答的 7 个问题 → 去哪个章节

| 问题 | 章节 |
|---|---|
| ① 网上现成案例（STM32F4 伪 3D / 赛车 / 帧率 / 屏 / RAM Flash） | §2 |
| ② OutRun 式算法 + F411 逐行渲染帧预算 | §3 |
| ③ 这块 320×172 ST7789 的 SPI 上限 + DMA 帧率 | §1 |
| ④ 资源账（RAM 余 46KB / Flash 余 430KB / 与声浪冲突） | §4 |
| ⑤ 画面方案 A 伪 3D / B 俯视 / C 像素卷轴 对比（人日/风险） | §5 |
| ⑥ 编码器方向盘两种手感 | §6 |
| ⑦ 推荐路线 + 先做哪一步 | §7 |

### 0.2 为什么不做 PC USB HID 方向盘（保留结论，不再展开）

- **用户已明确不做**（m02742，经 lead 转达）：EDC 玩具的卖点是"口袋里的仪表"，插线连 PC 会改变产品形态。
- 技术上无硬障碍：固件已经在用 ST USB Device Library（`build-gcc/obj/Middlewares/ST/STM32_USB_Device_Library` 参与编译，实测），加一个 HID class 与现有 CDC 组成复合设备可行；社区有 STM32F103 自制方向盘（8 键 + 2 编码器）^[8]、FreeJoy（F103，8 轴 + 编码器→轴）^[9] 可抄报告描述符。
- 但**兼容性成本高**：Windows 下 DInput 手柄可直接认，XInput 游戏需要 Steam Input / x360ce 重映射；调试涉及 PC 端游戏，验证链长。
- 工作量 3~5 人日 + 后续兼容性迭代，收益是"能接 PC 玩"，与"本地伪 3D"的目标重复度高。
- **结论**：本阶段不做；将来若用户想接 PC，FreeJoy 的"编码器→轴 + 8 轴 12bit"方案是首选参考，固件保留 CDC 日志即可。

---

## §1 显示链路：这块 1.47" 320×172 ST7789 能跑多快

### 1.1 硬件与当前配置（实测源码）

| 项 | 值 | 来源 |
|---|---|---|
| 面板 | 1.47" 320×172，原生竖屏 172(W)×320(H)，横屏用 MADCTL 旋转 | 项目 BOM |
| 控制器 | ST7789（面板内置，8bit 并/4线SPI） | 项目事实 |
| 接口 | SPI 4 线（SCK/MOSI/CS/DC）+ RST + 背光 BL，**无 TE 引脚** | `lcd_io_desc` |
| MCU 引脚 | PB3=SCK、PB5=MOSI（AF6=SPI3）；CS/DC/RST/BL 为 GPIO | `Spi.c` / `main.c` |
| SPI 配置 | SPI3、1LINE、8bit、CPOL=High/CPHA=2Edge、NSS soft、**BaudRatePrescaler=4** | `spi.c` |
| 时钟 | HSE 25MHz → PLLM=25、PLLN=192、PLLP=2 → SYSCLK 96MHz；APB1=48MHz、APB2=96MHz | `main.c` |
| 当前 SPI 时钟 | APB1 48MHz / 4 = **12Mbit/s** | 计算 |
| 写屏路径 | `lcd_write_bulk()` → 阻塞 `HAL_SPI_Transmit(..., 0xffff)` 分块；**无 DMA** | `lcd_port.c` |

### 1.2 SPI 时钟上限：三层证据，结论 40MHz 可用（PCB 连线）

| 证据 | 内容 | 对我们的含义 |
|---|---|---|
| **ST7789 同类模块实测（ESP32/TFT_eSPI）**^[1] | 同款 **170×320** 面板 + ESP32，**80MHz SPI 稳定**，甚至 50cm 排线也可；170×320 基准：Bouncy_Circles 88fps、boing_ball 134fps、SpriteRotatingCube 303fps（DMA） | 面板/控制器本身能跑到 80MHz，数据手册写周期是保守值；我们 24~48MHz 远在能力内 |
| **STM32 HAL 驱动实测（lbthomsen/stm32-st7789）**^[3] | 240×240 与 **170×320** 屏；**杜邦线**：CLK 不超过 40MHz，"否则传输崩"；20cm 杜邦实测 21.25MB/s 稳定；但接上逻辑分析仪探头（15cm）后 21.25MB/s 不行、必须降到 10.625MB/s；**PCB 连线可稳定 40MB/s** | **验证板用杜邦线：24Mbit 现实、48Mbit 有风险**；正式版 PCB/FPC 连线：48MHz 可行。这也解释了为什么同款屏在 ESP32 开发板上能 80MHz——板子走线短 |
| **ST7789 数据手册** | 未抓到原文（analog/ST/alldatasheet 均被挡）。社区广泛引用的串行写周期约 16ns（≈62.5MHz） | 待实物验证；不作为结论依据 |

**结论**：
- **SPI3 24Mbit（prescaler=2）**：零成本、验证板杜邦线大概率能跑，先做这个。
- **SPI1 48Mbit（AF5）**：正式版 PCB 上可行，验证板能不能过要看线长/地线，做了 24Mbit 实测再决定。
- 不做 36Mbit：F411 分频只有 /2 /4 /8 /16…，APB1 上 24 就是上限、APB2 上 48 是上限，没有 36 档（除非改 PLL 不动系统时钟，不值）。

### 1.3 F411 SPI 分频与可选路径

| 路径 | 总线 | 总线时钟 | prescaler | SPI 时钟 | 改动 |
|---|---|---|---|---|---|
| 现状 | SPI3 (APB1) | 48MHz | 4 | 12Mbit/s | — |
| **推荐第一步** | SPI3 (APB1) | 48MHz | **2** | **24Mbit/s** | `spi.c` 一个字段 |
| 上限 | SPI3 (APB1) | 48MHz | 2 | 24Mbit/s | 再往上不可能（PCLK1 只有 48） |
| **可选进阶** | SPI1 (APB2) | 96MHz | 2 | **48Mbit/s** | 引脚 AF6→AF5（PB3/PB5 同一对脚）、SPI1 初始化、DMA 换到 DMA2 |

> F411 数据手册：PB3 = SPI1_SCK (AF5) / SPI3_SCK (AF6)；PB5 = SPI1_MOSI (AF5) / SPI3_MOSI (AF6)。切 SPI1 不需要改 PCB，只改 GPIO AF 与 SPI 句柄；`NSS` 仍是软件 GPIO（CS），PA15/PA4 不冲突（我们没用硬件 NSS）。
> **注意**：PB3/PB4/PB5 复位后默认是 JTAG 引脚（JTDO/NJTRST），用 SPI 前要开 AF 时钟并重映射，现有代码已这么干（SPI3），改 SPI1 时别把 SWD 的 PA13/PA14 动了。

### 1.4 帧预算（关键表）

一帧像素数 320×172 = 55,040 px，RGB565 = **110,080B = 880,640bit**。

| 刷新区域 | 字节数 | @12Mbit/s | @24Mbit/s | @48Mbit/s |
|---|---|---|---|---|
| 全屏 320×172 | 110,080B | 73.4ms → **13.6fps** | 36.7ms → **27.2fps** | 18.3ms → **54.6fps** |
| 道路区 320×120 | 76,800B | 51.2ms → 19.5fps | 25.6ms → **39.1fps** | 12.8ms → 78.1fps |
| 道路区 320×112 | 71,680B | 47.8ms → 20.9fps | 23.9ms → 41.9fps | 11.9ms → 83.7fps |
| HUD 小改（如 120×24 数字区） | 5,760B | 3.8ms | 1.9ms | 1.0ms |

**DMA 双带后的实际帧时间**：把屏幕按 **8 行一带**切（320×8×2B = **5,120B/带**），21.5 带/全屏、15 带/道路区（120 行）。

| 场景 | 传输总时长 | 渲染总时长（估算 §3.2） | 帧时间 ≈ max(传输,渲染)+切换开销 | 帧率 |
|---|---|---|---|---|
| 全屏 @24Mbit | 36.7ms | 5~8ms | ~37~39ms | **25~27fps** |
| 道路区 @24Mbit | 25.6ms | 3~6ms | ~27~29ms | **34~37fps** |
| 道路区 @48Mbit | 12.8ms | 3~6ms | ~14~17ms | **59~71fps（受渲染限制 ~60）** |
| 全屏 @48Mbit | 18.3ms | 5~8ms | ~19~21ms | **48~53fps** |

> 结论：**24Mbit + 道路区刷新 = 30fps 目标可达**（留给 CPU 的时间 25.6ms 里渲染只用 3~6ms）；**48Mbit 才能稳定 60fps 级别**，且受渲染/音频限制。
> 注意：8-bit 数据模式下每个像素仍发 **2 字节**（RGB565），所谓 12bpp/RGB444 **不省带宽**（ST7789 串行仍按每像素 2 字节），不要指望用色深换帧率；省带宽只能靠"少刷区域"。

### 1.5 代码改造点（实测定位）

| 文件 | 现状 | 改成 |
|---|---|---|
| `Src/spi.c` | `BaudRatePrescaler = SPI_BAUDRATEPRESCALER_4`（12Mbit） | 先改 `_2`（24Mbit）；进阶加 SPI1 初始化 |
| `Components/Devices/SPI_LCD/lcd_port.c` | `lcd_write_bulk()` → 阻塞 `HAL_SPI_Transmit` | 新增 `lcd_write_bulk_dma(buf, len, cb)`：`HAL_SPI_Transmit_DMA` + `HAL_SPI_TxCpltCallback` 切下一带；DC 是 GPIO，在"设窗口命令"与"像素数据"之间翻转（数据段才走 DMA） |
| `lcd_core.c` | `lcd_fill` 已按行 `line_buffer`（320×2B） | 改成"带缓冲"（2×5,120B），`lcd_flush_band(y0,y1)` |
| DMA 资源 | I2S2_TX 用 **DMA1 Stream4 Ch0**（声浪引擎已占） | SPI3_TX 可用 **DMA1 Stream5 或 Stream7 Ch0**（与 Stream4 不冲突）；若改 SPI1 则用 **DMA2 Stream3/Stream5 Ch3**（与音频无冲突，推荐） |

> 实测提醒：`lcd_draw_point()` 是"每次 set_address + 写半字"，**绝对不能用于游戏**；`lcd_show_picture()` 是整幅一次 bulk，也不适合逐帧。

---

## §2 现成案例调研

### 2.1 直接可比：F411/F4 + ST7789 + SPI

| 项目 | 平台 | 屏 / 接口 | SPI 时钟 | 帧率 / 关键数据 | 可借鉴点 |
|---|---|---|---|---|---|
| **MrHertzz/ST7789-STM32-uGUI**^[2] | **STM32F103 与 STM32F411** | 135×240，4 线 SPI | **32MHz** | **60fps**；DMA 填充比原版快 13×；uGUI 移植；像素打包 + 同色 run-length 合并单次写；配置在 `st7780.h` | **F411 + ST7789 + 60fps 的直接先例**；按像素数折算：32,400px@60fps = 1.94Mpx/s，我们 55,040px → 同像素率 **35.3fps**；再乘 24/32MHz → **26.5fps** |
| **lbthomsen/stm32-st7789**^[3] | F4（HAL） | 240×240 / **170×320** | 杜邦 21.25MHz 稳定、**PCB 40MHz 稳定** | 简单 DMA 支持；帧缓存切片（如 240×5）；"DMA 只对大块写有意义（fill/bitmap）" | SPI 上限的一手实测；**切片帧缓存**正是我们要的 |
| 本项目现状（实测源码） | F411，SPI3 12Mbit，**阻塞** HAL_SPI_Transmit | 320×172 | 12MHz | dashboard 25fps 目标、每帧只刷 ~33KB（注释） | 证明"部分刷新 + 12Mbit"已能到 20~25fps 量级；全屏/大区域必须提 SPI + DMA |

### 2.2 伪 3D / 赛车渲染参考（非 STM32，抄算法不抄代码）

| 项目 | 平台 | 内容 | 价值 |
|---|---|---|---|
| **davidmonterocrespo24/esp32s3-arcade-3d**^[10] | ESP32-S3 + ILI9341 320×240 SPI | OutRun 式伪 3D 赛车，**PSRAM 全帧双缓冲**，同一份源码可编到 Windows（Raylib 模拟器） | **最接近的参考实现**：道路段投影、sprites、AI 车、输入层；可先在 PC 上把玩法调好再搬到 MCU |
| **McCampins/OutRun-1986**^[11] | C++ / SDL | 复刻 1986 OutRun 第一关，模块化、支持新关卡/岔路，YouTube 演示 | 道路分段数据结构、岔路口、关卡状态机 |
| **agavinm/OutRun**^[12] | C++ / SFML | 从零复刻，难度 5/10/15 同屏敌车、可关 AI、像素画模式、西语报告 PDF | 敌车 AI 与难度曲线、像素化渲染选项 |
| fenyesb/stm32-discovery-gta^[7] | STM32F429ZI Discovery（LTDC 240×320） | 2D 俯视 tilemap 赛车 + 车辆物理（vx/vy/omega/phi、线性/二次阻力、旋转限幅） | **STM32 上的赛车游戏先例**（但用 LTDC 硬件贴图，不是 SPI）；物理参数可抄 |
| GitHub `topic:pseudo3d`^[5] | 34 repos | wheatup/pseudo3D（cocos JS 119★）、h8man/TurboTrack2D（Unity 92★）、gbegreg/FMXOutrun（Delphi 33★）、noahwagner04/pseudo3d（C99 单头库）、TyPaporotnyk/Pseudo3dGame（C++/SFML）等 | **没有一个 STM32 案例**；适合对照投影公式与调参 |
| JetStudio（fedyfausto）^[13] | 多 MCU 板卡 | Godot/Jet 引擎派生的单片机游戏引擎 | 可选参考，但对 F411+SPI 屏的支持未知 |

### 2.3 STM32 上做 3D 的先例（能证明"MCU 能做 3D"，但不能证明"SPI 能跑"）

| 来源 | 平台 | 内容 | 帧率 |
|---|---|---|---|
| openedv《STM32F407-矢量3D渲染显示-速度可达15帧每秒》^[6] | STM32F407（正点原子板，FSMC/并口屏） | 3ds Max ASE 三角形模型（点/面），旋转渲染；**只支持 <128KB 模型、无贴图**；有 Youku 视频 | **15fps** |
| openedv《STM32F407 运行 Mode7 3D引擎 15帧/秒》（tid=77217） | STM32F407 | Mode7（伪 3D 地面）引擎 | **15fps** |

> 这两个是 **F407 @168MHz + 并口屏**，帧率 15fps；我们 F411 @96MHz + SPI 屏，**不要指望比他们快**。我们的优势是**分辨率小（320×172 vs 240×320）**且**只刷道路区**；劣势是 SPI 带宽受限、无硬件贴图。

### 2.4 案例结论

1. **F411+ST7789 跑 2D/UI 类内容 60fps 有公开先例**（135×240@32MHz），我们屏大 1.7 倍 → 24Mbit 下约 26fps、48Mbit 下约 53fps（全屏）。
2. **没有"STM32F4 + SPI 屏 + 伪 3D 赛车"的现成开源**；只能自己写（算法抄 OutRun 教程，渲染按分带自己搭）。
3. STM32 上 3D 的论坛先例（F407/15fps）用的是并口屏和 168MHz，**不能当作我们能跑 30fps 的证据**；我们的 30fps 结论来自"SPI 带宽账 + 分带 DMA + 只刷道路区"。

---

## §3 OutRun 式伪 3D：算法与逐行渲染成本

### 3.1 算法骨架（Lou's Pseudo 3D 精简版）

```
道路 = 段数组 segments[N]，每段: { curve, y(坡度), sprite 列表, 长度 SEGLEN }
玩家: playerZ(沿路位置), playerX(-1..1 横向), speed
相机: camH(高度), camDepth = 1/tan(fov/2), drawDistance(段数)

每帧:
  base = findSegment(playerZ / SEGLEN)        // 玩家所在段
  x = 0; dx = -(base.curve * basePercent)
  for n in 0..drawDistance:                    // 从近到远累加曲线
      seg = segments[(base.idx + n) % N]
      // 投影：scale = camDepth / (seg.z - camZ)
      p1 = project(seg.p1, playerX*roadW - x)
      p2 = project(seg.p2, playerX*roadW - x - dx)
      x += dx; dx += seg.curve
      renderSegment(p1, p2, seg)               // 远段先画? → 实际从远到近画，近处覆盖
```

关键公式（Lou 教程）：
- `scale = camDepth / (z - camZ)`，`screenY = H/2 - (camH + y)*scale*H/2`（y 为段高度），`screenX = W/2 + (x*scale)*W/2`。
- 段内插值画"梯形"：对 `screenY` 的每一行，按该行的 `scale` 插值道路中心与半宽，画 5 类横条：草地(左/右)、路肩/rumble(左/右)、路面、车道线（虚线按段号取模）。
- 先画天空/远景（1~2 张横条或渐变），再**从远到近**画段（近处覆盖远处），最后按 `scale` 从大到小画 sprites（车/树/广告牌）。

### 3.2 对 320×172 的逐行/分带成本

| 项目 | 估算 | 说明 |
|---|---|---|
| 道路区扫描线数 | 120 行（y=52..172） | 上方 52 行给天空/HUD |
| 每行计算 | ~30~60 cycle | 1/Z 插值（可用 Q16 定点/查表）、x 插值、半宽计算 |
| 每行填充 | 4~6 个 span（草地/路肩/路面/车道线） | 典型：路面 ~180px + 两侧草地各 ~70px + 车道线 ~10px；总像素 ≈ 320×120 |
| 道路区总写入 | 320×120×2B = **76,800B/帧** | 与 SPI 带宽账一致 |
| span 填充速度 | 按 4B/cycle（32bit 展开 memset）≈ 19k cycle ≈ **0.2ms** | 这是纯写内存 |
| 数学 + 分支 + sprite | 1~3ms | 含每行插值、段循环、5~10 个 sprite 的缩放 blit |
| **单帧渲染总计** | **2~4ms @96MHz（≈6~12% CPU）** | 30fps 下 CPU 时间片 33ms，渲染占 6~12%，余量充足；音频 12~15% 也吃得下 |

> 与 §1.4 的传输账对照：**@24Mbit 道路区传输 25.6ms > 渲染 3~6ms** → 帧率由 SPI 决定（~35fps 上限，目标 30fps 稳）。
> 若改用 48Mbit：传输 12.8ms，渲染 3~6ms，帧时间 ~15~17ms → 可达 60fps（但要确认 48MHz 在实板上稳定）。

### 3.3 数据结构与内存（建议实现）

```c
typedef struct {
    int16_t  curve;        // 弯道强度
    int16_t  y;            // 段高度（坡）
    uint8_t  sprites;      // 该段路边 sprites 位图
    uint8_t  flags;        // 起点/终点/岔路
} seg_t;                   // 8B/段

#define SEG_LEN      200   // 世界单位
#define SEG_COUNT    256   // 8~10KB 的赛道，可循环
#define DRAW_DIST    48    // 可见段数（视 fov 调）
#define ROAD_W       2000  // 世界单位，对应屏宽
```

- **段数据放 Flash**（const），运行时不改；若要做动态赛道再拷到 RAM。
- **sprite 位图放 Flash**（const uint16_t），渲染时按行读（Flash 读受 wait state 影响，必要时拷到 RAM；RAM 紧张就前 16KB 放 RAM）。
  - 1 种敌车 3 档尺寸：16×12(384B) + 32×24(1,536B) + 64×48(6,144B) ≈ 8KB/种；2 种 ≈ 16KB。
- **分带缓冲**：2 × (320×8×2B) = **10,240B**，双缓冲轮换；DMA 传 band[i] 时 CPU 画 band[i+1]。
- **路侧 sprites**（树/广告牌）用 16×16 或 8×8 小图 + 缩放，Flash 里几 KB。

> 渲染顺序（从远到近）与分带（从上到下）**天然一致**：第 0 带是最远的段。实现时"每算完一条带就提交 DMA"，不需要整帧缓冲。

---

## §4 资源账：RAM / Flash / CPU

### 4.1 基线（lead 给 + 实测）

| 项 | 当前（带声浪引擎） | 余量 |
|---|---|---|
| RAM | 84.5KB / 128KB（64.5%） | **43.5KB ≈ 46KB** |
| Flash | 78.7KB / 512KB（15%） | **~430KB** |
| CPU（音频静态估算） | 12~15% | 87% 左右 |
| 显示 | dashboard 25fps、每帧 ~33KB、SPI 12Mbit | — |

### 4.2 游戏需要新增

| 项 | RAM | Flash | 说明 |
|---|---|---|---|
| 分带双缓冲（320×8×2B×2） | **10.2KB** | — | DMA 必需 |
| 赛道段数据 256×8B | 0（放 Flash） | 2KB | 可循环赛道 |
| sprite 位图（2 种敌车 + 路侧） | 0~16KB（放 RAM 则 16KB） | 20~40KB | Flash 读慢，建议热点 sprite 放 RAM |
| 游戏状态/相机/输入 | ~1KB | — | |
| HUD 数字/表盘（可复用现有） | 0~2KB | 3~5KB | 现有 dashboard 可借用 |
| 代码（渲染 + 物理 + 状态机） | — | 15~25KB | 不含资源 |
| **合计** | **~12~29KB** | **~40~72KB** | RAM 余量 43.5KB 够（取上限 29KB 仍有 14KB 余）；Flash 430KB 远超 |

> 若不做 sprite RAM 缓存（全放 Flash），RAM 增量 ≈ **12KB**，最保守。

### 4.3 与声浪引擎的冲突

| 资源 | 冲突点 | 处理 |
|---|---|---|
| CPU | 音频 ISR（32kHz，每 31µs）占 12~15%；渲染 3~6ms/帧 | 音频 ISR **必须最高优先级**；渲染在主循环、可被中断；30fps 下总占用 ~25~35%，可行 |
| DMA | 音频 I2S2_TX 用 **DMA1 Stream4 Ch0**；SPI3_TX 用 DMA1 Stream5/7 Ch0（不冲突）；SPI1_TX 用 DMA2（不冲突） | 若用 SPI1 最干净；用 SPI3 也 OK，注意两个外设都走 DMA1 时仲裁优先级：**给 I2S 更高**（DMA 通道优先级 Very High），SPI 用 High/Medium |
| Flash 总线 | 渲染读 sprite 与音频取指/取常量为同一 Flash 接口（96MHz 3 wait states） | 渲染代码/数据尽量放 RAM 或 ART 加速；音频表已在 RAM（前面计划表） |
| 主循环 | `Dashboard_Tick()` 40ms 周期与游戏帧循环互斥 | 游戏模式下**停掉 dashboard 刷新**（状态机切换），HUD 在游戏帧里画 |
| 功耗 | 30fps 连续刷屏 + 音频功放 | 电流预算另测（与声浪任务的电源账合并） |

> CPU 细化：30fps 下每帧 33.3ms = 渲染 3~6ms + 音频 ISR 摊 4~5ms + 游戏逻辑 <1ms + 空闲 ~20ms。**余量充足**；60fps 时每帧 16.7ms = 渲染 3~6 + 音频 2.5 + 逻辑 0.5，仍可行（前提 48Mbit）。

---

## §5 画面方案 A/B/C 对比

| | **A：伪 3D（OutRun 式）** | **B：俯视 2D 赛车** | **C：像素卷轴（侧视）** |
|---|---|---|---|
| 画面 | 公路向前、弯道、路边景物、敌车；最像"开车" | 从上往下看赛道/车，类似 FC 越野摩托 | 侧视横向卷轴（像素风），车道滚动 + 视差背景 |
| 渲染 | 逐行道路段投影 + span 填充（§3） | tilemap + sprite 贴图（透明抠图） | 预生成横条/分带表，滚动指针即画；几乎无 3D 数学 |
| 帧率上限 | 受 SPI 带宽限制：24Mbit 道路区 ~35fps；48Mbit ~60fps | 同上（大量 sprite 反而更吃填充） | 可只刷窄条（如 320×80），12Mbit 就 60fps |
| RAM | 12~29KB | 10~20KB | 4~8KB |
| Flash | 40~72KB | 30~50KB | 10~20KB |
| MVP 工作量 | **8~12 人日**（含调手感/敌车/计时） | 4~6 人日 | **2~4 人日** |
| 主要风险 | 30fps 手感调优、弯道/坡度参数调试、48MHz 未必过 | 俯视"不够像开车"，玩法单薄 | 玩法上限低，仅为 demo |
| 适合 | **主推**：EDC 玩具的"开车"卖点 | A 的性能降级版/备选 | 最快验证 SPI+DMA 管线；可作为 A 的子集 |

**结论**：A 是目标，C 是最快验证手段（2 天），B 作为 A 的降级版本。**不建议只做 B**（用户要的是"开车"感，俯视给不了）。

---

## §6 编码器当方向盘：两种手感与参数

### 6.1 分辨率/增益计算（实测硬件 + 固件）

- EC11：**20 脉冲/圈**（标称），TIM3 四倍频解码 = **80 counts/圈 = 4.5°/count（每格）**。
- 24 定位/圈的型号也可用（4x → 96 counts/圈 = 3.75°/格），但手头是 20 脉冲。
- 虚拟方向盘角度范围 L（锁到锁）。每格对应虚拟角度 = L / (20 × 减速比 × 物理圈数)。

| 方案 | 减速比 | 每格虚拟角度（L=360°） | 锁到锁物理圈数 | 手感 |
|---|---|---|---|---|
| 直连 1:1，L=360° | 1 | **18°** | 1 圈 | 粗，像键盘点按（不推荐） |
| 直连 1:1，L=900° | 1 | **4.5°** | 2.5 圈 | 细，但转满要 ~2.5s（慢） |
| **4:1 减速，L=360°** | 4 | **4.5°** | 1 圈 | **细且快（推荐原型）** |
| 4:1 减速，L=540° | 4 | 6.75° | 1.5 圈 | 折中 |
| 直连 1:1，L=540° | 1 | 27° | 1.5 圈 | 粗 |

> 结论：**EC11 20 脉冲/圈直接当方向盘分辨率偏粗**；要"像方向盘"要么 4:1 减速（皮带/齿轮，随手可 3D 打印），要么换 **AS5600 磁编码器（4096/圈 = 0.088°/count，绝对角度）**——AS5600 单价约 ¥3~8（裸片/小板，估价）。
> 验证阶段先直连 + L=900° 跑通（软件手感可调），不急着上机械减速。

### 6.2 方案 A：增量 + 自动回中（推荐，街机手感）

```c
// 每 1ms：读 TIM3->CNT 差值 delta（处理回绕），累加
steer_cnt += delta;                       // int32，无漂移
steer = clamp(steer_cnt * DEG_PER_CNT / L * 2, -1, 1);  // -1..1

// 自动回中：检测到 "无转动" 超时后，松手回中
if (now - last_turn_ms > 150 && !holding) {
    steer_cnt -= (int32_t)(steer_cnt * RETURN_GAIN * dt); // RETURN_GAIN≈8/s
}
// 软限位：steer_cnt 夹在 ±(L/2)/DEG_PER_CNT
```
- 手感参数：`L=900°`、`RETURN_GAIN=8/s`（约 0.3s 回中 2/3）、`DEADZONE=±0.02`、转向速率限幅 ±3/s。
- 优点：松手自动回正，像街机/手柄；无绝对角度漂移；断电不需要校准。
- 缺点：无法"保持方向盘角度"（除非加 hold 模式：长按刹车=保持）。

### 6.3 方案 B：软限位绝对角度（"真方向盘"感）

```c
angle = steer_cnt * DEG_PER_CNT;              // 累加计数 = 绝对角度
angle = clamp(angle, -L/2, +L/2);             // 软限位（打满即停）
steer = angle / (L/2);
```
- 优点：物理上"打满"有明确止点（软限位），不漂移；更接近真实方向盘。
- 缺点：EC11 是无限旋转的，**软限位靠软件**——用户继续拧会"空转"（计数被夹住），手感上像打滑；且转满要 2.5 圈，慢。
- 变体：软限位 + 阻尼/回弹（到限位时给一个反向力反馈——没有电机做不了物理反馈，只能软件"卡住"）。

### 6.4 固件改造点（`Src/encoder.c` 实测）

现状：
- TIM3 编码器模式 TI12、四倍频、IC filter=15；
- 主循环 **40ms** 读一次差值；
- **4 counts = 1 格**、输出一格后 **200ms 锁死**（`s_lock_until`）、250ms 无脉冲清残余 → **≈5 步/秒上限**，是菜单旋钮逻辑。

改造：
1. 删除 200ms 锁死与 4 计数取整逻辑，改为 **每 1ms 读原始 CNT 差值**（在主循环/TIM 更新中断里），int32 累加。
2. 保留硬件滤波（TIM_ICFilter=15 已足够，EC11 抖动小）。
3. 增加"原始计数 → 角度/steer"映射层（§6.2/6.3 参数集中在一个 struct）。
4. 校准：上电时 `steer_cnt=0` 视为中位；若方案 B 需要绝对零点可加"开机拧到中间"提示或 AS5600。

---

## §7 推荐路线与第一步

### 7.1 路线结论

| 路线 | 工作量 | 风险 | 体验 | 建议 |
|---|---|---|---|---|
| **本地伪 3D（A）** | 8~12 人日 | SPI 24Mbit 稳定否 / 30fps 手感 / 弯道参数 | ★★★★ 最像"开车" | **主推**；先 1~2 天做 §7.2 的管线验证 |
| 本地俯视（B） | 4~6 人日 | 画面不够刺激 | ★★ | A 的降级/备选 |
| 像素卷轴（C） | 2~4 人日 | 玩法单薄 | ★★ | 作为 SPI+DMA 管线验证 demo，2 天出"能玩" |
| PC HID | 3~5 人日 + 兼容性迭代 | 用户已否决 | — | 不做 |

### 7.2 第一步（按顺序，每步都有可验证产物）

| 步 | 内容 | 耗时 | 验收标准 |
|---|---|---|---|
| 0 | **不改代码先测**：示波器/逻辑分析仪量现有 SPI3 12Mbit 的 SCK 波形与一帧传输时间，确认理论值 | 0.5h | 实测全屏传输 ≈73ms |
| 1 | **SPI3 分频 4→2（24Mbit）**，跑现有 dashboard + 全屏 fill 计时 | 0.5 天 | 全屏 fill 传输时间 ≈36.7ms（无花屏/错位）；dashboard 不异常 |
| 2 | **写 `lcd_write_bulk_dma` + 双带缓冲**（320×8），全屏 fill 改 DMA，测 CPU 占用（DWT/SysTick） | 1~2 天 | 全屏 25~27fps；CPU 渲染占用 <10% |
| 3 | **改 SPI1 AF5（48Mbit）**（同一对 PB3/PB5），重测步骤 1/2 | 0.5~1 天 | 全屏 >45fps；杜邦线不行就退回 24Mbit（正式版 PCB 再上） |
| 4 | **静态伪 3D 单帧**：固定相机，渲染一条 256 段赛道的一张图（无动画） | 1~2 天 | 画面正确（弯道/路肩/车道线），单帧渲染 <6ms |
| 5 | **动态道路 + 编码器**：滚动、油门加速、转向（方案 A 手感） | 2~3 天 | 30fps 稳定，能开完一圈 |
| 6 | 敌车/计时/HUD/声浪联动/状态机（待机 ↔ 游戏） | 2~3 天 | 完整可玩，退出游戏回到仪表 |

> **不要跳过第 1、2 步**：SPI 带宽和 DMA 是全部体验的物理上限，先量出来再写游戏。
> 如果只想先看到"能玩"：做 **C 像素卷轴 2 天 demo**（只刷 320×80 区域，12Mbit 就 60fps），验证输入/循环/声音联动。

---

## §8 风险与未验证清单

| # | 风险/未验证 | 影响 | 应对 |
|---|---|---|---|
| 1 | **48MHz 在验证板杜邦线上能否稳定** | 达不到 60fps，只能 30fps | 先做 24Mbit（步骤 1）；48 只在正式版 PCB/FPC 上承诺 |
| 2 | 这块 **1.47" 320×172 模块的 ST7789 具体批次**支持的最高 SCK（数据手册未取到） | 80MHz 是 ESP32 同款面板证据，非本模块 | 实物上限测试（步骤 1/3）；出现花屏/错位就降频 |
| 3 | 现有 `lcd_port.c` 的 DC/CS 时序与 DMA 配合（数据段前必须保证 DC=1） | 花屏/偏移 | 每次 DMA 前 `lcd_set_address` 用阻塞小传输，像素段才 DMA |
| 4 | SPI3_TX 与 I2S2_TX 都在 DMA1 的仲裁 | 音频卡顿/SPI 变慢 | 优先用 SPI1（DMA2）；若留 SPI3，DMA 优先级 I2S=VeryHigh、SPI=High |
| 5 | 30fps 下音频 ISR + 渲染的抖动 | 声浪断音 | 音频 DMA 双缓冲 128~256 帧；渲染按带提交、单带 <1.7ms（24Mbit） |
| 6 | 编码器手感（EC11 20 脉冲/圈，4.5°/格） | 转向"一格一格" | 先直连 L=900° + 平滑滤波；后续 4:1 减速或 AS5600 |
| 7 | 分带渲染的弯道/坡度视觉正确性（需要对拍 PC 端模拟器） | 返工 | 先在 PC（Raylib/SDL）写同款算法对拍（esp32s3-arcade-3d 支持 PC 编译） |
| 8 | Flash 里 sprite 读取速度（96MHz/3 wait states） | 渲染变慢 | 热点 sprite 拷 RAM 16KB；或降 sprite 尺寸 |
| 9 | 内存碎片/栈（渲染递归？） | 崩溃 | 渲染用迭代、无大局部数组；栈已留 4KB |

---

## §9 链接与出处

1. mboehmerm/Three-IPS-Displays-with-ST7789-170x320-240x280-240x320（ESP32 80MHz 实测）：<https://github.com/mboehmerm/Three-IPS-Displays-with-ST7789-170x320-240x280-240x320>
2. MrHertzz/ST7789-STM32-uGUI（F411 + 135×240，60fps@32MHz）：<https://github.com/MrHertzz/ST7789-STM32-uGUI>
3. lbthomsen/stm32-st7789（F4 HAL ST7789 170×320，DMA，杜邦 vs PCB 上限实测）：<https://github.com/lbthomsen/stm32-st7789>
4. 本项目源码：`E:\6_harness\car-edc\f4_vcp_dash\Src\spi.c`、`Components/Devices/SPI_LCD/lcd_port.c`、`lcd_core.c`、`Src/encoder.c`
5. GitHub topic pseudo3d：<https://github.com/topics/pseudo3d>
6. openedv《STM32F407-矢量3D渲染显示-速度可达15帧每秒》：<https://www.openedv.com/forum.php?mod=viewthread&tid=305869>（前作 Mode7 15fps：tid=77217）
7. fenyesb/stm32-discovery-gta（F429 Discovery 2D 赛车）：<https://github.com/fenyesb/stm32-discovery-gta> / <https://fenyesb.github.io/projects/gta.html>
8. ckyuen/stm32-steering-wheel-usb-joystick（F103 HID 方向盘）：<https://github.com/ckyuen/stm32-steering-wheel-usb-joystick>
9. FreeJoy-Team/FreeJoy（F103 可配置 HID 控制器，8 轴 12bit、AS5600、编码器→轴）：<https://github.com/FreeJoy-Team/FreeJoy>
10. davidmonterocrespo24/esp32s3-arcade-3d（ESP32-S3 OutRun 式，PC 模拟器）：<https://github.com/davidmonterocrespo24/esp32s3-arcade-3d>
11. McCampins/OutRun-1986（C++/SDL 复刻）：<https://github.com/McCampins/OutRun-1986> / <https://mccampins.github.io/OutRun-1986/>
12. agavinm/OutRun（C++/SFML 复刻）：<https://github.com/agavinm/OutRun> / <https://agavinm.github.io/OutRun/>
13. fedyfausto/JetStudio（MCU 游戏引擎）：<https://github.com/fedyfausto/JetStudio>
14. 像素级伪 3D 教程（Lou's Pseudo 3D Page，旧版 codeincomplete 系列）：<http://www.extentofthejam.com/pseudo/>
