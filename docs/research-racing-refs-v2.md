# 调研 v2：小屏 / EDC 赛车游戏与"背景贴图"拟真做法

- 任务：task-17（lead 2026-11-26 15:18）
- 平台：STM32F411（96MHz / 128KB RAM / 512KB Flash）+ 1.47" 320×172 ST7789（RGB565，SPI3 目标 24Mbit/s）
- 目标：验证"把天空/远山/城市剪影预渲染成静态图、存 Flash，只动态刷路面"这条路能不能更仿真、能不能 25~30fps
- 只做调研：不写产品代码、不烧录、不下单
- 前置文档：`docs/research-racing-visual-v1.md`（palette / 构图 / 廉价拟真技巧）、`docs/research-game-v1.md`（帧预算 / 资源账）
- 实测素材：`car-edc/f4-preview/product/render_racing_dusk_A.py` 是 320×172 1:1 程序化渲染器（342 行），本轮用它生成真图做了压缩/带宽实测

---

## §0 TL;DR（10 条）

1. **"背景贴图 + 动态道路"就是伪 3D 赛车的正统做法，不是偏门**。Lou's Pseudo 3D Page 原文：经典 raster road 从"一张平坦道路的透视全屏图"开始，逐行独立横移伪造 3D；OutRun 街机就是把预渲染背景层 + 逐扫描线道路画在 ROM 里的。
2. **但"背景贴图"应只贴"细节带"，不要整块照片式天空**。天空在 320×172 上只有 64 行渐变 + 一个太阳，程序化生成（9 色标 + Bayer 抖动）代码 <1KB、CPU <0.3ms/帧，观感与贴图等价；贴图的价值在**天际线/城市剪影/山脊/棕榈这种高细节低带宽内容**。
3. **本轮实测：对预抖动的渐变图，RLE 基本无效甚至变大**（320×64 天空条：RGB565 原 40,960B → 朴素 RLE 54,402B；8bpp 256色 20,480B → RLE 33,694B；16色 → 7,876B）。**要压就用 LZ（zlib/deflate）**：同一张 8bpp 图 2,572B(256色)/1,551B(64色)/868B(16色)；RGB565 全彩 4,042B。
4. **最省的不是"压缩整图"，是"拆层"**：① 渐变/太阳/雾 = 程序化（0 资产）；② 天际线/山脊 = 1bpp/4bpp 剪影掩码（320×24 1bpp 仅 960B，压缩后几百字节）；③ 棕榈/电线杆/护栏/对手车 = 4bpp 小精灵（每张 0.2~1KB）。3 个场景全部资产 **<10KB Flash**，而 Flash 余量 ~430KB。
5. **每帧带宽账（@24Mbit/s）**：全屏 110,080B=36.7ms（27.3fps 上限）；**道路带 86 行 55,040B=18.3ms**；背景细节带 320×24 15,360B=5.1ms；48×32 精灵 3,072B=1.0ms。→ 30fps 帧预算 33.3ms：道路 18.3 + 3 辆车 3.1 + HUD/杂项 ~1 = **22.4ms，余 11ms CPU 渲染**，目标可达。
6. **背景只在"进入场景/换弯"时画一次**（40,960B 天空条=13.7ms，一次性）。之后每帧只刷道路带 + 精灵 + 变化的 HUD 数字，这是 30fps 的关键；**若每帧重画天空，13.7+18.3=32ms 已接近 33.3ms 上限**，没有余量。
7. **参考项目没有一个是"完整照片贴图"**：ESP32-S3 arcade-3d 的天空是 640×120 RGB565 sprite（启动时在 PSRAM 生成，非 Flash 压缩），每帧横移+wrap 两次；Yellow-Racer（MIT，CYD 320×240）用 8bit RGB332 双缓冲、~25fps 无 PSRAM、天空+富士山是画出来的；Pico Racer 在 PICO-8 用"每扫描线 1px 高的缩放 sprite"代替预渲染路面条。**共识：分层（背景层/道路层/精灵层）+ 逐行位移，而不是一张大贴图。**
8. **路面纹理化在 MCU 上最省 = 逐行 span 填充 + 一维纹理 LUT**，不是位图 blit：每行先按 segment 算出 4 个 x 分界（左草/左路肩/路/右路肩/右草），用 16bit 颜色 LUT 填 span；沥青质感用 256~512 条目的 1D 灰度/噪声 LUT 按 (x+行偏移) 查表调制；车道虚线用"行号→相位"表。整帧 86 行 ×320 px 的填充在 96MHz 上约 0.5~1ms（写 RAM 带宽 2B/cyc 估算），比逐像素贴图快 5~10 倍。
9. **街机/掌机可搬的技巧**：OutRun 的"背景横移=转弯"（关键！我们已采纳）、Super Scaler 的多档缩放精灵（棕榈/对手车用 2~3 档预缩放即可）、Lotus 的"把路顶压到地平线下、缺口用纯色填"造下坡、SNES Mode 7 / GBA affine 的"逐行仿射"本质=我们的逐行位移+X 缩放、PS1 的距离雾盖住远处细节。**不可搬**：真 Z-buffer、纹理透视校正、大分辨率精灵表。
10. **结论**：这条路线值得做，但正确形态是 **R1 程序化背景（0 资产）+ R2 背景层画一次（细节带可换成 RLE/1bpp 掩码以更像概念图）+ 动态道路带 + 精灵**；"全屏照片贴图"在 320×172 上收益低、RAM 吃紧（40KB RGB565 几乎吃光 46KB 余量）、每帧重画带宽不够。**先做 R1+R2（约 3~4 人日），把"每帧只刷道路带"的帧率在真机上验证，再决定要不要 R3 视差滚动背景。**

---

## §1 参考项目与"背景怎么处理"（目标 1）

| 项目 | 平台/屏 | 伪 3D 做法 | 背景做法 | 资源/帧率 | 许可证 |
|---|---|---|---|---|---|
| **ESP32-S3 arcade-3d**（davidmonterocrespo24，Velxio 博客拆解） | ESP32-S3 240MHz / ILI9341 320×240 SPI | 200 段×200 单位、画家算法远→近、无 Z-buffer、二次曲线累加 | **640×120 RGB565 sprite（2×屏宽）启动时生成在 PSRAM**：垂直渐变+太阳+两层程序化城市剪影（窗灯）；每帧按弯道横移并贴两次 wrap；作者称"Horizon Chase 效果" | ~2,500 行 C++；PSRAM 8MB；调色板 3 套（昼/昏/夜） | 未读到 LICENSE（GitHub API 限流；复用前必须确认） |
| **Yellow-Racer**（hooloovoochimico） | ESP32-CYD / ILI9341 320×240 SPI | Jake Gordon 风格投影 segment 渲染器（弯道+上下坡）、离心力、草地减速、3 条赛道 3 圈 | **无贴图**：红白路肩、虚线、天空、富士山剪影都画进 **8bit RGB332 双缓冲** | **~25 稳定 FPS，无 PSRAM**（ESP32 320KB RAM） | **MIT** ✓（可读码/借鉴，保留版权声明） |
| **Pico Racer**（kometbomb，PICO-8） | PICO-8 128×128（掌机/桌面） | 迭代屏幕 Y 求段；经典 raster road：**全屏直路透视图逐行横移** | PICO-8 存不下预渲染路面素材 → 改用**每扫描线 1px 高的缩放 sprite（4 个/行：2 边+2 路面）**=真纹理平面；远处行换浅色纹理+抖动防闪烁；夜间/调色板按亮度级查 LUT | 30fps；瓶颈是精灵面积；缩放上限 100% | PICO-8 车卡默认 CC BY-NC-SA 4.0（思路可参考，素材不复制） |
| **Cannonball / pico-outrun** | PC / RP2350（Adafruit Fruit Jam，HDMI） | OutRun 引擎重实现（分段+精灵） | 原版 OutRun 资源（ROM 需自备） | 非小屏方案；性能未满速 | **非商业**（GitHub 判 NOASSERTION）→ 不可抄 |
| **Jet Studio**（fedyfausto） | Arduino Nano ESP32 / **STM32F746** + ILI9341 SPI | 真 3D 引擎（Godot 风格编辑器） | 有 partially-3D Outrun 风 demo，无细节披露 | 2D 射击 62/83fps | **MIT** ✓ |
| **OutRun 街机（1986）** | Sega 专用硬件 | 道路按扫描线从 ROM 取条带绘制；曲线=每行水平偏移 | **2 层预渲染背景 tilemap（在 ROM）**，弯道时整层横移；地平线随之滚动 | 60fps（街机） | IP 属 Sega，只可学思路，不可用素材 |
| **Lotus / Top Gear / Jaguar XJ220** | Amiga / MD / SNES | 分段道路条带+颜色带 | 预渲染天空/远山条带滚动 | 25~60fps | IP 各自所有 |
| **SNES F-Zero / GBA 竞速** | Mode 7 / affine 背景 | 硬件逐行仿射变换（位移+缩放） | 预渲染瓷砖纹理 | 硬件加速 | 任天堂 IP |
| **Atari 2600 Enduro** | 2600 | 用 missile sprite 画路两侧 | **每行位移表放 RAM（占近一半 RAM）**：预计算"行→偏移"表 | 60fps | 学术参考 |

关键结论：
- **没有任何一个 MCU 项目把整张全彩背景图存 Flash 再每帧贴**。最接近的是 ESP32-S3 的 640×120 sprite：它**在 PSRAM 里**（不是 Flash/压缩），因为 F411 没有 PSRAM。
- 可复用的最小集合：**背景层（可横移的细节带）+ 逐行位移的道路层 + 少量精灵**。
- Pico Racer 的"1px 高缩放 sprite"思想在 F411 上可以更省：我们直接按行算颜色（span 填充），连 sprite 都不用。

---

## §2 F411 上的实测：背景图到底占多少（目标 2 预算）

### 2.1 测量方法

用 `car-edc/f4-preview/product/render_racing_dusk_A.py`（A 黄昏方案 1:1 320×172 渲染器）生成真图，裁出 320×64 天空/背景条，做：
- 原始 RGB565、8bpp（PIL 中位切分量化，256/128/64/32/16 色）、4bpp（16 色）；
- 朴素 RLE：逐行 restart，count 1B + value（RGB565 2B / 8bpp 1B / 4bpp 0.5B）；
- zlib 压缩（python zlib level 9，作为 LZ 类参考）。
- 查询日期：2026-11-26；脚本与数字可复现（见 §9.3）。

### 2.2 实测结果（320×64 天空/背景条 = 20,480 px）

| 格式 | 原始字节 | 朴素 RLE | zlib-9 | 说明 |
|---|---|---|---|---|
| RGB565 | **40,960** | **54,402**（比原始还大！） | **4,042** | 抖动图案让 RLE 全长成短 run |
| 8bpp 256 色 | 20,480 | 33,694 | 2,572 | 同上 |
| 8bpp 128 色 | 20,480 | 31,156 | 1,987 | |
| 8bpp 64 色 | 20,480 | 23,798 | 1,551 | |
| 8bpp 32 色 | 20,480 | 14,530 | 1,126 | |
| 8bpp 16 色 | 20,480 | **7,876** | **868** | 16 色已够天空+远山 |
| 4bpp 16 色 | 10,240 | ~5,907（nibble 近似） | — | 最省位图的 RAW 形态 |
| 地平线细节 24 行，8bpp16 | 7,680 | 6,462 | 699 | 只存细节带很划算 |
| 道路带 86 行 RGB565 | 55,040 | — | 3,407 | 道路内容每帧重画，不需要存 |
| 道路带 86 行 8bpp64 | 27,520 | 13,296 | 1,599 | 同上 |

**结论（重要）**：
- RLE 对"预抖动渐变"几乎无效，甚至在 RGB565 上变大 33%；**lead 问的"RLE 后估计"答案是：按 8bpp 算 7.9KB(16色)/23.8KB(64色)/33.7KB(256色)，比预期差**，不要按 RLE 做预算。
- LZ（deflate）才有意义：**全彩天空 4KB、16 色 868B**。F411 上可以放一个小 inflate/uzlib（Flash +2~4KB），一次性解压到 RAM 或逐行解压。
- **更省的是根本别存这张图**：天空渐变 + 太阳 + 雾 = 程序化（9 个色标 + Bayer 4×4 + 径向光晕 LUT，代码 <1KB，CPU <0.3ms/帧，且和概念图逐像素一致，因为概念图本来就是这套算法生成的）。

### 2.3 分层资产预算（推荐形态）

| 资产 | 形态 | Flash（未压） | Flash（zlib） | RAM |
|---|---|---|---|---|
| 天空渐变 + 太阳 + 雾 | 程序化（9 色标 + 光晕参数） | ~100B 常量 + <1KB 代码 | — | 0（每帧算或 64 行 LUT 128B） |
| 远山两层剪影 | 320×24 1bpp 掩码 + 2 色 | 960B | ~200B | 0（逐行解码/直接画） |
| 城市/棕榈天际线 | 320×24 4bpp 索引 | 3,840B | ~700B | 0 |
| 对手车精灵 | 3 档尺寸 × 32×24 4bpp | 3×384B=1.2KB | — | 1.2KB |
| 棕榈/电线杆/护栏 | 16×48 / 8×48 / 32×8 4bpp | ~2KB | — | ~2KB |
| 路面一维纹理 LUT | 256×16bit 噪声/沥青 | 512B | — | 512B |
| 3 个场景合计 | | **<10KB** | **<4KB** | **<4KB** |

对比 Flash 余量：当前固件 78.7KB/512KB → 余 ~430KB。**资产不是问题，问题只有 RAM 与每帧带宽。**

---

## §3 每帧带宽账（@24Mbit/s，SPI3 prescaler=2）

传输时间 = 字节×8 / 24e6；含 25~30fps 目标帧 33.3ms 预算。

| 项目 | 字节 | 传输 @24Mbit | 备注 |
|---|---|---|---|
| 全屏 320×172 RGB565 | 110,080 | **36.7ms**（27.3fps 上限） | 不能全屏重画 |
| 道路带 86 行（y=64..150） | 55,040 | **18.3ms** | 每帧必刷 |
| 背景细节带 320×24 | 15,360 | 5.1ms | 只在换弯/换场景刷 |
| 天空条 320×64（画一次） | 40,960 | 13.7ms | 一次性，不参与每帧 |
| 对手车精灵 48×32 | 3,072 | 1.0ms | ×3 辆 = 3.1ms |
| 背景列条（横移增量）8px×64r | 1,024 | 0.34ms | 用窗口写而不是整带重刷 |
| HUD 数字变化（小矩形） | ~200 | 0.07ms | 只有数字/指针 |

**R1/R2 每帧预算**：18.3（道路）+ 3.1（3 车）+ 0.3（HUD/杂项）≈ **21.7ms** → 理论上限 46fps；30fps（33.3ms）下**余 ~11.6ms 给 CPU 渲染**（96MHz 下约 110 万周期），足够逐行 span 渲染 + 精灵缩放。

**若每帧重画天空**：+13.7ms = 35.4ms → 28fps 且 CPU 只剩 -2ms，**不可行**。
**若每帧重画整条背景细节带**：+5.1ms = 26.8ms → 37fps 理论、CPU 余 6.5ms，可行但没必要（除非做视差滚动）。

---

## §4 三条实现路线（伪代码级）

### R1（推荐，先做）：程序化背景 + 动态道路 + 精灵

- Flash：0 贴图（天空/山/天际线全程序化），只有代码；
- RAM：8 行带缓冲 2×5,120B=10,240B + 精灵 ~2KB + 状态 ~1KB ≈ **13KB**（余量 46KB 够）；
- 每帧：道路带 86 行按 8 行分带双缓冲 DMA；天空**只在场景切换时画一次**；背景细节（远山/天际线）横移用"窗口列条"增量刷新（可选，先不做）。

```c
// 初始化（进场景一次）
game_load_scene(scene_id);   // 读取 palette/曲线/弯道表（全部 const，Flash 直接读）
draw_sky_strip();            // 64 行：9 色标插值 + Bayer + 太阳光晕 → 直接 SPI 写 64 行
draw_backdrop_once();        // 远山/天际线（程序化或 1bpp 掩码）→ 写一次

// 每帧（30fps，DMA 双带）
for (band = 0; band < 11; band++) {          // 86 行 = 10×8 + 6
    render_band(rows[band], y0, y1);          // 写 uint16_t line_buf[2][320*8]
    dma_wait_prev();
    spi_dma_send(line_buf[cur], w*h*2);       // 5,120B / 带 → 1.7ms
    cur ^= 1;
}
draw_cars();                                  // 3 辆，按 z 查 3 档预缩放精灵
draw_hud_digits();                            // 只刷变化的小矩形
```

成本：SPI 18.3ms + 渲染 ~2~3ms + 精灵 ~1ms ⇒ 30fps 稳。

### R2（更像概念图）：背景层"画一次"+ 可选视差

- 把 R1 的程序化远景换成"预渲染细节带"：远山/城市/棕榈条（8bpp 或 4bpp，zlib 存 ~1~3KB，解压一次进 RAM 20KB 内），启动时画一次；
- 视差：弯道时把细节带横向滚动，**只写新露出的列条**（8px×64 行 = 1KB = 0.34ms/次），不整带重刷；
- RAM：+20KB（8bpp 细节带）或 +5KB（4bpp）→ 总 ~18~33KB，仍在 46KB 余量内（紧）；
- 风险：ST7789 窗口写命令（CASET/RASET）按列条会频繁切窗口，命令开销增加；建议按 16px 步进、一次写 16 列。

```c
scroll_backdrop(int dx_px) {                 // dx_px: -16..+16，弯道累计
    int strip = clamp(dx_px - last_dx, -16, 16);
    if (!strip) return;
    for (int px = 0; px < abs(strip); px += 8) {
        int w = min(8, abs(strip) - px);
        set_window(x_col, 0, w, 64);          // 一次写 w 列 × 64 行
        for (y = 0; y < 64; y++) {
            const uint16_t *src = backdrop[y] + wrap(x_col);
            copy_expand_palette(dst, src, w);  // 8bpp→RGB565
        }
        spi_send(dst, w*64*2);
    }
}
```

### R3（不推荐先做）：整条全彩背景贴图每帧/隔帧滚动

- 40KB RGB565 常驻 RAM 会顶满余量；8bpp 也要 20KB + 展开 CPU；
- 每帧整带重刷 +13.7ms，且抖动图案随内容移动会产生"抖动闪烁"，观感未必更好；
- 只有"隔 2~3 帧刷一次背景"才勉强，但会出现背景 10~15fps 与道路 30fps 的撕裂感。
- 除非用户明确要"照片级天空"，否则不做。

---

## §5 路面纹理化：最省的四种做法 + 推荐组合（目标 2 ②）

| 做法 | 每像素成本 | 内存 | 适用 | 参考 |
|---|---|---|---|---|
| A. 逐行 span 填充（纯色带） | ~1.5~2 cyc/px | 0 | 路面/草/路肩分块 | OutRun、Lotus、几乎所有伪 3D |
| B. 逐行 span + 一维纹理 LUT（沥青噪点/颗粒） | +1 次查表 ≈ 2.5~3 cyc/px | 256~512×2B | 让路面"有颗粒不塑料" | 推荐 |
| C. 条带 blit（预渲染 16~32 行的路面条，按距离缩放选条） | memcpy ~1 cyc/B | 每档 320×N×2B | 路面纹理复杂时；要做几档缩放 | Super Scaler 式 |
| D. 逐像素仿射纹理映射 | ~8~12 cyc/px | 纹理 2~8KB | 真正纹理路面/标线透视 | Mode 7 式 |

**推荐 = A + B**（跨度填充 + 一维 LUT 调制）：

```c
// 每行：先算 4 个 x 分界，然后分 5 段填充
void render_road_row(uint16_t *dst, int y, int road_x0, int road_x1, int curve) {
    // 1) 草：左右两段，颜色按距离查 grass_lut[d]
    fill_span(dst, 0, road_x0, grass_lut[y]);
    // 2) 路肩：红白按 (world_y/8)&1 交替
    fill_span(dst, road_x0, road_x0 + rumble_w, rumble_col[(world_y>>3)&1]);
    // 3) 路面：基础色 + 1D 噪点 LUT[(x + y*13) & 255] 做明暗调制
    for (x = road_x0 + rumble_w; x < road_x1 - rumble_w; x++)
        dst[x] = dither_mix(road_col[y], tex_lut[(x + row_phase) & 255], y);
    // 4) 车道线：按 world_y 的段号 + x 分界画 2~3 条虚线（宽度随距离 1~3px）
    fill_lane_dashes(dst, y, road_x0, road_x1);
    // 5) 右路肩/右草同上
}
```

- 车道虚线/路肩交替用"行号→相位"表（const uint8_t），不需要每行算三角函数；
- 距离明暗用 64 项 LUT（远处→雾色），配合 §2 的雾色，可让"拟真感"大幅提升；
- **不用纹理位图**：320px 宽的路面用 1D LUT 已足够（16 位色带 2~3 档明暗即可骗过眼睛）。

参考代码：
- **Yellow-Racer（MIT）** `src/renderer.cpp`：投影 segment + 8bit sprite 双缓冲，是 Jake Gordon（codeincomplete JavaScript Racer）C++ 移植的工程化版本；可直接读实现思路（保留版权声明）。
- Pico Racer 技术文里的"每行 1px 缩放 sprite"（纯色/渐变条）与我们 span 填充等价。
- 不要抄 Cannonball/pico-outrun（非商业许可）或 OutRun 素材。

---

## §6 街机/掌机技巧 → 320×172 可搬性（目标 1 ③）

| 技巧 | 出处 | 搬到 F411 的形态 | 判断 |
|---|---|---|---|
| 背景层横移 = 转弯感 | OutRun 1986；ESP32-S3 项目称"Horizon Chase 效果" | 细节带窗口列条增量刷新（0.34ms/次） | **可搬，建议做** |
| 预渲染背景 tilemap 多层视差 | OutRun、Lotus | 2 层：远山（慢）/棕榈+护栏（快），各自不同 gain | 可搬（R2） |
| 逐行水平偏移伪造 3D | Lou's Pseudo 3D | 现有伪 3D 渲染器已用 | **已有** |
| 逐行仿射（位移+缩放） | SNES Mode 7 / GBA affine | 道路行宽缩放 + 位移；背景行只位移 | 已有 |
| 预缩放精灵档位（Super Scaler） | Hang-On/After Burner | 对手车 3 档、棕榈 2 档预缩放 4bpp 精灵 | 可搬，省 CPU |
| 颜色带/LUT 渐变（无贴图） | Lotus、Pico Racer | 60~64 项行 LUT + 16 色 palette | **已有** |
| 距离雾盖住绘制终点 | PS1 | 远段 lerp 到雾色；最后一行直接画雾色带 | 建议加 |
| 路顶压到地平线下、缺口填纯色造下坡 | Lotus | 上坡时道路行号偏移，缺口用远山/雾色 | 可选 |
| 抖动（Bayer）做渐变 | Amiga/PC 时代通用 | 已有（8 带 Bayer 4×4） | **已有** |
| 真 Z-buffer / 透视校正纹理 | PC/PS1 | 不做（无 RAM/CPU） | 不可搬 |
| 大分辨率精灵表/全彩背景 | 街机 ROM | 不搬（Flash 够但 RAM/带宽不够） | 不可搬 |

---

## §7 EDC / 口袋玩具形态参考（目标 1 ④）

- **Pico Racer**（PICO-8，128×128，30fps）：最接近"口袋小屏伪 3D"的成品，证明 128~320px 宽、16 色、30fps 可以有完整赛车体验；其 UI（速度/时间/名次大字）可参考。
- **Yellow-Racer**（ESP32-CYD 320×240 手持开发板，MIT）：同样是"一块板 + 屏 + 触摸"的口袋形态；它的 **8bit RGB332 双缓冲 + ~25fps 无 PSRAM** 说明：320×240 全帧 8bpp 双缓冲在 ESP32（320KB）可行，但在 F411（128KB，余 46KB）**不可行** → 我们必须分带渲染，这正是本项目的差异点。
- **Jet Studio**（MIT，STM32F746 + ILI9341）：证明 STM32 + SPI 屏可以跑 3D/伪 3D demo，但其 STM32F746 有 320KB RAM，不能直接对比 F411。
- **交互**：用户手上的 EDC 参考板是"2 个推子 + 1 拨杆 + 1 旋钮 + 2 个 12mm 键"；我们正式版 5 键位（见 `research-controls-v1/v2.md`）。赛车模式的映射建议：**编码器=方向盘（EC11 20 脉冲/圈，4 倍频 80 counts/圈，需重写读取）**、长行程键=油门、另一键=刹车，A/B 键=换挡/喇叭；这与 research-game-v1 §6 的结论一致。
- **外壳**：60×40×18 口袋尺寸本身就是 EDC 形态，屏幕 1.47" 竖屏但赛车用横屏（320×172），HUD 放底部（复用 VC 仪表条）。

---

## §8 Flash / RAM / 帧率总预算（目标 2 ⑤）

### 8.1 Flash（512KB，已用 78.7KB，余 ~430KB）

| 方案 | 新增 Flash | 说明 |
|---|---|---|
| R1 程序化 | ~2~4KB 代码（天空/山/天际线生成器）+ palette 常量 | 最省，无资产 |
| R2 预渲染背景带（1bpp 远山 + 4bpp 天际线 + 4bpp 精灵） | ~5~10KB（未压）+ 可再 zlib 压到 ~2~4KB | 推荐 |
| R3 全彩天空条 ×3 场景（zlib） | 3×2.6KB ≈ 8KB + 解码器 2~4KB | 不推荐 |
| 路面 1D LUT + 精灵表 | ~4KB | 三种方案共用 |
| **结论** | **R1/R2 < 15KB，Flash 完全不是瓶颈** | 512KB 下可放 A/B/C 三套场景 + 额外赛道 |

### 8.2 RAM（128KB，当前余 46KB）

| 方案 | 新增 RAM | 明细 |
|---|---|---|
| R1 程序化 | ~13KB | 双 8 行带 10.2KB + 精灵 2KB + 状态 1KB |
| R2 背景带缓冲 | ~18~33KB | +5KB(4bpp) 或 +20KB(8bpp) 解码缓冲 |
| R3 全彩 | 40KB+ | 几乎吃光余量，不可行 |
| 音频引擎 | 已有 84.5KB 占用（含 12~15% CPU） | 与游戏共存时 CPU 预算需预留 |

### 8.3 帧率（30fps，33.3ms 预算）

| 方案 | SPI 传输 | CPU 渲染 | 合计 | 判定 |
|---|---|---|---|---|
| R1 | 18.3 + 3.1 + 0.3 ≈ 21.7ms | ~2~3ms | ~24ms | **稳 30fps**，余 ~9ms |
| R2（背景每帧不重刷） | 同 R1 + 视差列条 0.3~0.7ms | ~3~4ms | ~25ms | **稳 30fps** |
| R3（背景整带每帧） | 13.7 + 18.3 + 3.1 = 35.1ms | ~2~3ms | >38ms | **不可行（<26fps）** |
| 若 SPI 只跑 12Mbit | 道路 36.7 + 6.1 = 42.8ms | 3ms | 46ms | 只有 21fps，低于目标（再次确认必须 24Mbit） |

---

## §9 风险、未验证项、链接与许可证

### 9.1 风险

1. **ST7789 窗口写开销**：分带 11 次/帧、每带 CASET+RASET+RAMWR 命令；实测需确认命令开销不吞掉 DMA 收益（预计 <0.5ms，但需板上测）。
2. **抖动闪烁**：背景若滚动，抖动图案锚定在屏幕坐标而非源图坐标，否则整幅会"沙沙响"；需固定 4×4 相位。
3. **SPI3 24Mbit 在验证板杜邦线上是否稳定**：b33 记录 lbthomsen 实测 20cm 杜邦 21.25MB/s 稳定、40MHz 需 PCB；我们 24Mbit=3MB/s 余量大，但 eeworld/自己板要实测误码。
4. **RAM 实测缺口**：46KB 余量是"当前固件"的数；加赛车模式（状态机/精灵/缓冲）后需重新编译确认。
5. **CPU 与声浪冲突**：声浪引擎 12~15% CPU + 游戏渲染 10~15%，合计 <35%，但若用 DMA 填充 + 中断优先级需调好（音频优先）。
6. **资产版权**：参考项目许可证不同（见下表），美术一律自绘（我们的概念渲染器已自产）。
7. **"看起来不像游戏"的真实原因**：构图（地平线/消失点/机盖比例）比贴图更重要；即使全程序化，按 research-racing-visual-v1 §6 参数即可接近概念图。

### 9.2 未验证项

- 320×172 这块面板在 24Mbit/s 与 48Mbit/s 下的误码率（需上位机 SPI 回环/CRC 或照片比对）；
- ST7789 部分窗口刷新（8 行带）实际吞吐 vs 全屏写；
- F411 SPI3 24Mbit + DMA + I2S2 DMA 并发时总线争用（FSMC 无、但 Flash 取指与 DMA 读 RAM 有竞争）；
- "每帧只刷道路带"时，是否出现道路与背景接缝的 1px 闪烁（需真机看）；
- zlib 解码在 F411 上的耗时（估 20KB 解压 ~1~3ms，未实测）。

### 9.3 复现与链接

- 本报告数字的复现脚本（本轮临时文件，未放入仓库）：用 `car-edc/f4-preview/product/render_racing_dusk_A.py` 的 `draw_scene()` 生成 320×172 图，PIL 裁 320×64/320×24/320×86，量化（MEDIANCUT，dither=NONE）后做 RLE/zlib 统计；命令历史见本次会话。
- Lou's Pseudo 3D Page（伪 3D 权威教程，raster road/Z-map/Enduro/案例）：https://www.extentofthejam.com/pseudo/
- Pico Racer 技术文（静态路面图逐行横移 / 1px 缩放 sprite / 调色板 LUT）：https://kometbomb.net/2016/04/03/how-does-pico-racer-work/
- Yellow-Racer（MIT，CYD 320×240，25fps，8bit 双缓冲）：https://github.com/hooloovoochimico/Yellow-Racer
- ESP32-S3 arcade-3d 拆解（640×120 背景 sprite、画家算法、exp 雾）：https://velxio.dev/blog/zh-cn/posts/esp32-s3-3d-racing-game
- Jet Studio（MIT，Nano ESP32/STM32F746 + ILI9341，含伪 3D demo）：https://github.com/fedyfausto/JetStudio
- Cannonball（OutRun 引擎重实现，非商业许可）：https://github.com/ffont/Cannonball （pico-outrun 为其 RP2350 移植：https://github.com/PicoPlus-devel/pico-outrun ，NOASSERTION）
- Jake Gordon / codeincomplete JavaScript Racer 教程：https://codeincomplete.com/articles/javascript-racer/
- Mode 7 原理（Wikipedia）：https://en.wikipedia.org/wiki/Mode_7
- Hackaday：Jet Studio 文章 https://hackaday.com/2026/11/01/a-game-engine-for-microcontrollers/ ；ESP32 OutRun 时钟（仅风格参考）https://hackaday.com/2021/10/19/esp32-clock-pushes-outrun-graphics-over-composite/

### 9.4 许可证一览（复用代码前必查）

| 项目 | 许可证 | 能否复用代码 |
|---|---|---|
| Yellow-Racer | **MIT** | ✓ 保留声明 |
| Jet Studio | **MIT** | ✓ 保留声明 |
| Lou's Pseudo 3D Page | 教程文章（版权保留） | 只能学原理/重写代码 |
| Pico Racer（PICO-8） | CC BY-NC-SA 4.0（默认） | 仅思路参考，不可商用、素材不复制 |
| Cannonball / pico-outrun | 非商业（NOASSERTION） | ✗ |
| OutRun / Lotus / Sega 等 | 商业 IP | ✗（素材/名称） |
| ESP32-S3 arcade-3d | 未确认（API 限流未读到 LICENSE） | 暂只参考思路 |

---

## §10 一句话回答 lead 的问题

- **"背景贴图能不能更仿真？"** 能，但正确的"贴图"是**分层细节带**（远山/天际线/精灵），不是整块全彩天空：天空程序化即可（0 资产、0 RAM、<0.3ms/帧）；细节带用 1bpp/4bpp 掩码 + zlib（整场景 <4KB Flash）。
- **"RLE 后多少？"** 实测 RLE 对抖动渐变无效（7.9~33.7KB，甚至比原图大）；要压必须 LZ：全彩天空 4KB、16 色 868B。
- **"能到 25~30fps 吗？"** 能：静态背景**画一次**（13.7ms 一次性），每帧只刷道路带 18.3ms + 3 车 3.1ms + HUD ≈ 21.7ms → 30fps 稳，余 ~11ms CPU；若每帧重画天空则不够（35.4ms）。
- **"先做哪一步？"** 先做 R1：把 `render_racing_dusk_A.py` 里的天空/远山生成逻辑移植成 C（程序化），道路带逐行渲染 + DMA 分带，**不改资产先验证 30fps**；之后按需要把细节带换成 1bpp/4bpp 预渲染（R2），如仍要视差再上列条滚动。
