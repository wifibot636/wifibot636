# 赛车玩法特性：可移植性 / ROI / 六项专项评估（给 fw-dev v2）

> 目的：给 `car-edc\f4_vcp_dash` 赛车模式 v2 迭代做**优先级输入**。只调研，不改固件。
> 约束：STM32F411CEU6 @96MHz、RAM 128KB、Flash 512KB、320×172 RGB565 ST7789、SPI3 **24Mbit/s**、30fps 帧预算 33.3ms（其中道路带刷新已占 14.4ms）。当前 race 构建：RAM 65,072B(49.65%)、ROM 63,792B(12.17%)。写于 2026-11-30。

## 0. 一句话结论

现有 `race_demo.c`（v2b，2681 行）已有 **MENU→COUNTDOWN→RACE→FINISH 状态机、3 圈/检查点/圈速/名次、3 台 AI、撞车/出界惩罚、座舱仪表盘**。v2 应"长"在它上面：**Top8 里 6 项 ≤1 人日**；六项专项评估全部可在现有代码上低成本实现（山丘最贵 1.5~2 人日且要动 HUD，建议放最后）。新增特性 RAM 总增量 ≤10KB、CPU ≤4ms/帧。

---

## 1. 参考游戏/项目清单（14 个已验证 + 1 个未核实）

可移植性：**高**=算法/玩法可直接搬；**中**=可借部分；**低**=只能借"感觉"。成本=1 人实现的人日（含调试）。收益 1~5（对"一局好玩"的贡献）。

| # | 参考 | 平台/年份 | 链接 | 核心玩法点（我们能用的） | 可移植性 | 成本 | 收益 |
|---|---|---|---|---|---|---|---|
| 1 | **OutRun (1986)** | 街机/Sega | https://en.wikipedia.org/wiki/Out_Run | 检查点**加时**（终点前剩余时间）、分叉路、漂移甩尾 | **高** | 0.5 | 5 |
| 2 | **OutRun 2** | 街机/2003 | https://en.wikipedia.org/wiki/OutRun_2 | 太阳/黄昏美术、连续漂移、后车尾流 | 中（美术） | 1 | 4 |
| 3 | **Horizon Chase Turbo** | PC/主机 Aquiris | https://80.lv/articles/the-creation-of-horizon-chase | **无真 3D**：天空/远景按弯道横移做视差（"会动的 LED 广告牌"）；高饱和低多边形 | **高** | 1 | 5 |
| 4 | **Pole Position** | 街机/Namco | https://en.wikipedia.org/wiki/Pole_Position | 排位圈（先跑一圈定发车顺位）、出界/撞车惩罚 | 高 | 0.3 | 3 |
| 5 | **Top Gear** | SFC/1992 | https://en.wikipedia.org/wiki/Top_Gear_(video_game) | 名次/油量/分段、夜景与灯光 | 中 | 1 | 3 |
| 6 | **Lotus Turbo Challenge** | Amiga/1990 | https://en.wikipedia.org/wiki/Lotus_(video_game_series) | 分段计时（每段必须达标）、检查点焦虑感 | 高 | 0.3 | 4 |
| 7 | **Sega Rally** | 街机/1995 | https://en.wikipedia.org/wiki/Sega_Rally_Championship | 拉力路面差异（沥青/砂石抓地）、弯道刹车点 | 中 | 1.5 | 3 |
| 8 | **Road Rash** | 3DO/1994 | https://en.wikipedia.org/wiki/Road_Rash | 路侧障碍/撞车反馈、对手缠斗 | 中 | 1 | 3 |
| 9 | **NFS Underground/MW** | PC/2003~05 | https://en.wikipedia.org/wiki/Need_for_Speed:_Underground | **氮气**、尾流、引擎音效挂钩、夜间霓虹调色 | 中 | 1.5 | 4 |
| 10 | **Mario Kart (SNES/8)** | Nintendo | https://en.wikipedia.org/wiki/Super_Mario_Kart | **橡皮筋 AI**、道具位、漂移蓄力 | 低（道具太重） | 2~3 | 2 |
| 11 | **Crazy Taxi** | 街机/DC | https://en.wikipedia.org/wiki/Crazy_Taxi | "限时任务"节奏（可借检查点加时的紧张感） | 低 | 1 | 2 |
| 12 | **Slip Runfast** | Godot 开源 | https://github.com/nelsonwenner/godot-slip-runfast | 真伪 3D 引擎（GDScript 可读）、OutRun 风 | 中（读源码） | 0.5 | 3 |
| 13 | **esp32s3-arcade-3d** | ESP32-S3 + ILI9341 | https://github.com/davidmonterocrespo24/esp32s3-arcade-3d · 技术文 https://velxio.dev/blog/posts/esp32-s3-3d-racing-game/ | 无 Z-buffer 画家算法；**每段自带 y 高度做坡道**；**背景 sprite 横移**；指数雾；车底阴影；AI 车 | **高（算法）** | 1.5 | 5 |
| 14 | **Yellow-Racer** | ESP32 CYD 320×240 | https://github.com/hooloovoochimico/Yellow-Racer （MIT） | 完整可玩伪 3D（Pole Position 风）：路肩/车流/计时/HUD | **高** | 1 | 5 |
| 15 | **Pico Racer** | PICO-8 128×128/30fps | 技术文 https://kometbomb.net/2016/04/03/how-does-pico-racer-work/ | 每扫描线 1px 高缩放 sprite；**调色板 LUT 做昼夜**；精灵面积是瓶颈；30fps 全数学 | **高（思路）** | 1 | 5 |
| 16 | **ST7789-STM32-uGUI** | STM32F103/F411 + 135×240 SPI | https://github.com/MrHertzz/ST7789-STM32-uGUI | **F411 + ST7789 60fps@32MHz** 的 UI/刷新参考（DMA、run-length） | 高 | 0.3 | 3 |
| 17 | **Cannonball / Pico-OutRun** | PC/RP2350 | https://github.com/flamewing/cannonball · https://flashable.dev/builds/fruit-jam-pico-outrun | OutRun 引擎逆向实现（算法可读）；**许可证非商业**，只可参考 | 中 | 0 | 2 |
| 18 | **JetStudio** | MCU 游戏引擎 | https://github.com/fedyfausto/JetStudio | 含 partially-3D OutRun 风 demo（ILI9341 SPI） | 中 | 0 | 2 |
| — | *No Brake (STM32L151)* / *racingKit(vasir)* | — | **未核实**（公开搜索只命中 STM32L151 数据手册与 Luau 版 racingKit，未找到对应 STM32 赛车项目） | — | — | — | — |

> 备注：F-Zero、Crazy Taxi 等"高速/任务"感可以借，但物理/道具不做。嵌入式里 **没有能直接抄的 STM32 伪 3D 赛车**（已反复确认）；能抄的是 **Velxio 文章的算法** + **Yellow-Racer/Pico Racer 的渲染取舍**。

---

## 2. Top 8 借鉴清单（按 ROI = 收益/成本 排序 + 排期归属）

| 排序 | 借鉴点 | 来自 | 收益/成本 | 归属 | 为什么是它 |
|---|---|---|---|---|---|
| 1 | **检查点加时制**（剩余时间，过 CP +8s，归零结束） | OutRun/Lotus | 5 / 0.5d | **v2b** | 现有 `s_cp` 已在，只加一个计时器；把"3 圈"变"限时"立刻有街机味 |
| 2 | **碰撞反馈强化**（火花+尘土+抖动+音效+撞 3 次动力 −10%） | Road Rash/OutRun | 5 / 0.5d | **v2c** | 现有撞车只减速度；加粒子（s_strip 上的 span）与 `audio_post_event()`，零新缓冲 |
| 3 | **AI 三档 + 性格 + 轻橡皮筋**（激进/稳健/漂移，band 0.85/0.95/1.02） | Mario Kart/Top Gear | 5 / 1d | **v2c** | 现有 3 台 AI 只固定 3 车道；加 lane_tgt/timer/persona 即可 |
| 4 | **结算页增强**（POS/TIME/BEST/TOP/撞车/出界 + 最佳圈落 Flash） | 全街机 | 5 / 0.5d | **v2b** | FINISH 叠层已有，补字段 + 16B Flash 页 |
| 5 | **天空随弯道横移视差调参**（分层：远山×0.6/城市×0.8/近云×1.0） | Horizon Chase | 4 / 0.3d | **v2b** | **现有代码已有 `s_sky_prev_x0/x1` 脏带刷新**，基本只调系数与分层 |
| 6 | **氮气（限 3 次）** | NFS | 4 / 0.5d | **v2c** | 加速度 ×1.8、速度线加密、音效升调；`s_nitro_ms/s_nitro_n` 两个变量 |
| 7 | **尾流/弹弓**（同车道前方 1.5~4m → 加速度 +12%） | NFS | 4 / 0.5d | **v2c** | 只改 `race_update()` 一项，AI 零改动 |
| 8 | **暗角 + 距离雾 + 夜间调色** | Pico Racer/OutRun 2 | 3 / 0.5~1d | **v2c** | `P_FOG`/`mix565` 已有；alette 换成 3 套（黄昏/夜/白天）循环 |

**v2b（本次先做，1.5~2 人日）**：Top1 加时 + Top4 结算页 + Top5 天空视差 + 名次/超车横幅 + 圈数切换（3 圈制保留为菜单选项）。
**v2c（下一轮，1.5~2 人日）**：Top2 碰撞反馈 + Top3 AI 性格/难度 + Top6 氮气 + Top7 尾流 + Top8 调色/暗角 + 音效钩子。
**不做/后置**：全屏后视镜、终点回放/幽灵车、Mario Kart 式道具、多 AI（>3 台）、真物理轮胎/悬挂、全屏运动模糊、动态贴图（详见 §5）；**山丘/坡度**先不做（见 §3.1）。

### 2.5 三台 AI 最简实现（配速带 / 变道 / 碰撞盒）

| AI | 定位 | 目标配速 band | 变道周期 | 碰撞盒 | 备注 |
|---|---|---|---|---|---|
| AI-1 | 激进 | 1.02（+2%） | 2.0~3.5s，超车后回中线 | 0.55×1.15m | 跟车 3~6m 主动占位 |
| AI-2 | 稳健 | 0.95 | 3~5s | 0.55×1.15m | 默认模板，负责"可超" |
| AI-3 | 慢车/路障 | 0.85 | 4~6s 或不动 | 0.55×1.15m | 内/外线制造绕行 |

- 配速：`v_target = clamp(player_speed * band, 80, 198km/h)`，加速度 ≤6m/s²，避免瞬移感。
- 橡皮筋只作用于**最后一名**：`band += clamp(2e-5*(player_dist - ai_dist), -0.08, +0.08)`，领先者不减速（防止"超车无意义"）。
- 变道用 1 维 `lane_tgt` + 0.3 单位/s 插值；同向且 `|lane_ai - lane_player| < 0.35` 视为同车道。
- 碰撞盒沿用现有 `dist<1.15m && |lane|<0.55`，只按车速微调（高速 1.3m）即可。

### 2.6 HUD 排版（320×172，v2b 落地版）

```
y=0..63    天空/远山（分层视差，只刷脏带）
y=64..117  道路 54 行
  y=66   LAP 1/3                                      POS 2/4
  y=74   T 1:23.4                                    BEST 1:18.9
  y=82   D 0620M            [OVERTAKE!] 1s 横幅
y=118..171 仪表台（54 行静态缓存）
  y=122..171 转速表(左 x=28..180) | 速度 3 位(x=120..180) | 挡位(x=250..291)
  y=124..126 6 颗换挡灯 x=186..231
  y=150..171 加时条：TIME ▓▓▓▓▓░░░（+8s 闪 3 下，v2b 新增）
```

- 加时条用 8 段 tick（每段 10s），闪动用 `s_flash_ms`；超车横幅复用 `race_state_overlay()` 的 1s 叠加层。
- 结算页：中央 "FINISH / POS 2/4 / T 3:52.1 / BEST 1:18.9 / PASS 5 / CRASH 2"，底部 "BRAKE = MENU"。

---

## 3. 六项专项评估（都能在现有 race_demo.c 上做，给出成本/做法/风险）

### 3.1 山丘/坡度（per-segment y + rClip 遮挡）→ **可做，但 v2 先不做（1.5~2 人日）**
- 现状：`HORIZON=64`、道路 54 行、投影是**平面**（只有 `s_curve` 的横向偏移 `off = curve*90*(1-t)²`，无高度）。
- 做法（Velxio 文的做法）：给世界段（如每 5m）存高度 `seg_y[]`（正弦山路 `A*sin(dist/300)`，A=±2~3m）；投影时用 `(seg_y - cam_y)*scale` 叠加到行 y；绘制按"远→近"，并维护**每行已被占据的最高点**做 rClip（只画更低/更近的部分），避免山体穿路。
- 成本：1.5~2 人日；CPU +0.3~0.6ms；RAM 段高度表 200 段×2B=400B。
- 风险/前置：① 需要动态地平线 → 与固定 54 行道路带、HUD 行 y=66/74/82 冲突，**要先把 HUD 挪到屏幕两侧**；② rClip 写错会闪烁/穿模；③ 小屏上坡道收益不如"背景视差+雾"直观。**结论：放 v3，先做 §3.2/3.3。**

### 3.2 天空随弯道横移视差（Horizon Chase 手法）→ **低成本，现有代码已有一半（0.2~0.5 人日）**
- 现状（读码确认）：`race_draw_sky_row()` + `s_sky_plain[]` 画天空，`race_prep_rows()` 里 `off = s_curve*90*(1-t)²`；`s_sky_prev_x0/x1[RACE_SKY_BANDS]` 做**按带差异刷新**（避免整屏重画），太阳光晕也有。
- 做法：把"一层偏移"改"分层偏移"——天空底 ×0.3、远山 ×0.6、城市剪影 ×0.8、近云/棕榈 ×1.0；系数写死常量即可（Horizon Chase 就是"根据当前弯道横移背景"）。刷新仍走 prev_x0/x1 的脏带逻辑（只重画变化带）。
- 成本 0.2~0.5 人日；CPU≈0；**无风险**（不新增缓冲）。→ **v2b 做**。

### 3.3 指数雾 + 黄昏/夜晚调色循环 → **低成本（0.5~1 人日）**
- 现状：已有 `P_FOG` + `mix565(grass/road/sh, P_FOG, fw)` 的距离雾（线性）；配色集中在 `P_*`/`C_*` 常量（A 黄昏）。
- 做法：① 雾改指数 `f = 1-exp(-d*k)`（k 按场景 0.8~1.5）；② 颜色表拆成 3 套（黄昏/夜/白天，值已在 `research-racing-visual-v1.md`）；③ 按 `s_dist` 或比赛时间插值 2~3 个关键帧做"黄昏→夜"（Pico Racer 的调色板 LUT 思路）；④ 夜赛加车灯锥（3 段梯形加色）与尾灯发光。
- 成本 0.5~1 人日；CPU <0.2ms；RAM 0（色表放 Flash）。→ **v2c 做**。

### 3.4 AI 性格与橡皮筋（rubber-banding）→ **低成本（0.5 人日），但橡皮筋要克制**
- 现状：3 台 AI（`RACE_CAR_LANES={-0.62,0.06,0.55}`），只有相对 dist/车道/重生，车道固定不动、无难度、无性格。
- 做法：
  - **性格**：`persona` 0=激进（band 1.02，变道 2~3.5s，跟车近）/1=稳健（0.95，3~5s）/2=慢车（0.85，4~6s）；只用现有 `s_cars[]` 加 2 个字段。
  - **轻橡皮筋**：`band += clamp(k*(player_race_dist - ai_total_dist), -0.08, +0.08)`，且**只对最后一名启用**（领先者不减速，避免"超车无意义"）；k 取 0.00002 /m。
  - 配速带：`target = player_speed*(1+band)`，限制 80~198km/h，加速度 6m/s² 追。
- 成本 0.5 人日；CPU <0.1ms；完全兼容现有状态机（只改 `race_cars_update()`）。→ **v2c 做**。

### 3.5 名次显示 → **几乎免费（0.2~0.3 人日）**
- 现状：已有 `POS x/4`（y=66 行），由 `s_pos` 按 `dist>0` 计数；超车次数 `s_pass_n` 已统计。
- 做法：① 名次改序数（1st/2nd/3rd/4th）或加大字；② 超车瞬间 1s 横幅 "OVERTAKE!"（复用 `race_state_overlay`）；③ 结算页显示名次；④ 可选："距前车 12m"小字。
- 成本 0.2~0.3 人日；CPU≈0。→ **v2b 做**。

### 3.6 起跑倒计时与结果页 → **低成本（0.5 人日）**
- 现状：**两者都有雏形**——`RACE_ST_COUNTDOWN` 3s（换挡灯 2 颗/秒依次点亮 + GO 800ms 全亮）；`RACE_ST_FINISH`（油门/刹车边沿回 MENU），`race_state_overlay()` 有叠加文字。
- 做法：① 倒计时加"引擎轰鸣渐强 + 最后 1 秒红闪 + GO 瞬间速度线爆闪"（音效走 `audio_post_event()`）；② 结果页按 §2-Top4 扩展；③ 可选：起跑前"3 圈/限时"模式选择（刹车键切换）。
- 成本 0.5 人日；RAM <100B。→ **v2b 做**。

---

## 4. 现有 race_demo.c 可复用点（fw-dev 直接对号入座）

| 现有实现 | 位置/常量 | 可直接扩展为 |
|---|---|---|
| 状态机 MENU/COUNTDOWN/RACE/FINISH | `race_state_step()` 1805-1855；长按刹车 800ms 开始；弯道灯 2 颗/秒 | 结果页、模式选择、暂停 |
| 检查点 500m / 3 圈 ×1500m | `RACE_CP_M=500`、`RACE_LAP_M=1500`、`RACE_LAPS=3`、`s_cp/s_lap/s_lap_ms/s_best_lap` | 加时制、分段成绩 |
| AI 3 台 | `race_cars_update()`；车道 ±0.62/0.06/0.55；撞车判据 dist<1.15 & lane<0.55 | 性格/难度/变道/橡皮筋 |
| 撞车/出界/护栏 | `RACE_HIT_*`、`RACE_OFF_*`（草地限速 30m/s、2s 惩罚）、`s_shake_ms` | 火花/损毁/音效 |
| 天空/远山/太阳 | `race_draw_sky_row()`、`s_sky_plain[]`、`s_sky_prev_x0/x1` 脏带 | 分层视差（§3.2） |
| 雾/调色 | `P_FOG`、`mix565()`；`P_*`/`C_*` 常量 | 指数雾/三套 palette |
| HUD | `race_race_hud()` y=66/74/82；`hud_text5`/`hud_digits3`；底部 y=118..172 | 加时/名次/横幅/结果页 |
| 性能统计 | `race_prof_init()`/`race_cyc_to_us()`（DWT） | 加完特性先量再上线 |

---

## 5. 风险 / 不能做（无整帧缓冲、无 PSRAM）

| 想法 | 结论 | 原因 |
|---|---|---|
| 全屏后视镜 / 画中画 | **不做** | 需要第二套完整投影 + 二次渲染，CPU +2~3ms；可做 80×36 小窗（反投影 4~6 行，<1ms）当 v2c 可选项 |
| 运动模糊（保留上一帧） | **不做** | 没有 framebuffer，也没 PSRAM 存上一帧 |
| 全屏半透明叠加 | **只能抖动** | 每像素 blend 成本 ×2；用 Bayer 4×4 查表 <0.3ms |
| 动态贴图/每帧解压背景 | **不做** | Flash 读+解压+SPI 三重成本；静态层进 RAM 缓存（当前 `s_bottom_bg` 34.5KB） |
| 多角度精灵（3 车×5 距离×3 角度） | **不推荐** | 45 张图占 Flash；现有"矩形拼车"够用，只加尾灯/车窗细节 |
| 终点回放 / 幽灵车 | **不做** | 10~30s 轨迹存储 + 回放渲染，RAM/Flash 都不够；最多存最佳圈时间 |
| 真物理轮胎/悬挂 | **不做** | CPU/调试成本高，小屏看不出；现有 1 维横向+速度模型够 |
| AI 数量 >3 | **不做** | 渲染+碰撞+名次线性涨；用"重生"制造车流密度 |
| 山丘/坡度 | **v3 可选** | 好处中等、要动 HUD 与投影（§3.1）；先把视差/雾/调色做出"像游戏" |

**预算红线**：新增 RAM ≤10KB（当前余 ~63KB，但要给声浪合体和后续留量）；新增 CPU ≤4ms/帧（30fps 下渲染 3~6ms + 音频 4~5ms 已占）；不新增全屏缓冲（320×172 RGB565=110KB，会爆）；素材总量 ≤10KB（火花/尾灯全程序化，0 资产）。

---

## 6. 给 lead 的 3 句话

1. **v2b 先做 4 件事（1.5~2 人日）**：检查点加时制、结算页增强、天空分层视差（代码已有脏带基础，只调系数）、名次/超车横幅——全部挂现有 `race_demo.c`，不新增缓冲。
2. **v2c 做 5 件事（1.5~2 人日）**：碰撞火花/音效/损毁、AI 三档性格+克制橡皮筋、氮气限次、尾流、暗角+指数雾+夜色调色（色表已在 visual doc）。
3. **六项专项评估全部可低成本实现**：天空视差 0.2~0.5d、雾/调色 0.5~1d、AI 性格+橡皮筋 0.5d、名次 0.2d、倒计时/结果页 0.5d 均 ≤1 人日；**只有山丘/坡度要 1.5~2 人日且得先挪 HUD，建议放最后**。不做：全屏后视镜、幽灵车、动态贴图、运动模糊、>3 AI。
