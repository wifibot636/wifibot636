# v3.2 声浪引擎 v1（7 谐振器排气声 + 点火脉冲 + 事件层）

> 状态：**已编译（VAL/FORMAL 两配置）、离线逐样本验证通过、未烧录**（烧录由 lead 统一安排）。
> 日期：2026-11-25；本体对应 task-12；前置 I2S2 bring-up 见 `docs\fw-i2s-bringup.md`。
> 硬件接线**不变**（PB13=BCLK / PB12=LRCK / PB15=DIN + MAX98357A，见 `fw-i2s-bringup.md` §2 与 `audio-hardware-bom.md` §2）。

## 0. TL;DR

- 新增 `Src\audio_engine.c`（1056 行）+ `Inc\audio_engine.h`，`AUDIO=on ENGINE=on` 时 I2S2 DMA 双缓冲改由引擎渲染（替换 1kHz 正弦自检）；默认构建（`AUDIO=off`）与 v3.1 完全一致。
- 算法：**7 个并联二阶谐振器（Q24 系数 / Q23 状态 / int64 累加）**模拟排气 IR + 点火脉冲串（4 缸，f_fire=rpm/30）+ 负载亮度交叉淡化 + chuff/进气/机械噪声 + 事件层（启动、回火、换挡断油、转向滴答）+ tanh 软限幅。
- 引擎增量（相对 `AUDIO=on`）：**RAM +1384 B、Flash +10840 B**（预算 RAM ≤8KB / Flash ≤16KB，**均达标**）。
- 离线逐样本对比参考浮点引擎（`docs\audio_ref_engine.py`）：**SNR 63.4 dB**（连续控制输入）；同一份量化控制输入下 **51.0 dB**；7 组 Q24 系数逐项 MATCH；峰值 0.571（-4.9 dBFS）零削顶。
- **CPU 风险**：静态估算约 **12~15% @96MHz**（保守），**高于 research 的 8% 预算**；真值须看板上 `audio?` 命令的 DWT 实测（`cpu=x.y%`）。功能上 12~15% 可接受（ISR 约 1.2~1.5ms / 8ms 块，主循环余量充足），但若要求严格 8% 需按 §6 优化或降采样率。
- 引擎版 `tone *` 命令返回 `[I2S] engine mode: tone disabled`（停止正弦自检）；`audio?` 新增打印统计。

## 1. 构建与产物

前置：CubeIDE make + gcc 路径加入 PATH（同前几版，`fw-i2s-bringup.md` §5）。

```powershell
$mk  = "$make\make.exe"; $dir = 'E:\6_harness\car-edc\f4_vcp_dash\build-gcc'
& $mk -C $dir BOARD=val    ENGINE=on all   # 验证板引擎版 → build-gcc\build_audio_engine\
& $mk -C $dir BOARD=formal ENGINE=on all   # 正式版引擎版 → build-gcc\build_formal_audio_engine\
```

- `ENGINE=on` 自动带 `AUDIO=on`，并加 `-DAUDIO_ENGINE=1`；构建目录后缀 `_engine`。
- 其余配置不变：默认 `all` / `BOARD=formal all` / `AUDIO=on all` / `BOARD=formal AUDIO=on all`。

六配置尺寸（`arm-none-eabi-size` 实测，clean `-Os` 重建，2026-11-25 23:2x；完整日志 `f4-preview\_build_v32_engine.log`）：

| 构建 | 目录 | text | data | bss | RAM（data+bss） | ROM（text+data） |
|---|---|---|---|---|---|---|
| VAL / off | `build-gcc\build\` | 62484 | 572 | 80300 | 80872 B（61.70%） | 63064 B（12.03%） |
| FORMAL / off | `build-gcc\build_formal\` | 61488 | 564 | 80276 | 80840 B（61.68%） | 62060 B（11.84%） |
| VAL / audio | `build-gcc\build_audio\` | 67284 | 584 | 82536 | 83120 B（63.42%） | 67876 B（12.95%） |
| FORMAL / audio | `build-gcc\build_formal_audio\` | 66288 | 576 | 82512 | 83088 B（63.39%） | 66872 B（12.75%） |
| **VAL / engine** | `build-gcc\build_audio_engine\` | — | — | — | **84504 B（64.47%）** | **78716 B（15.01%）** |
| **FORMAL / engine** | `build-gcc\build_formal_audio_engine\` | — | — | — | **84472 B（64.45%）** | **77712 B（14.82%）** |

引擎增量（相对 AUDIO=on）：**RAM +1384 B / Flash +10840 B**。默认两配置与 v3.1 相比 RAM/text/data 完全一致（ROM 63064 vs 63056 的 8B 是段对齐尾差，引擎代码全被 `#if` 排除；行为不变）。

交付产物（`f4-preview\`，2026-11-25 23:1x 从 clean 构建复制）：

| 文件 | 大小 | SHA256（前 16 位） |
|---|---|---|
| `f4_vcp_dash_v32_engine.hex`（VAL engine，待烧） | 221496 B | `850BAC34040C8683…` |
| `f4_vcp_dash_v32_engine.bin`（VAL engine） | 78716 B | `FBD40FF3EFD1B962…` |
| `f4_vcp_dash_v32_engine_formal.hex`（FORMAL engine） | 218656 B | `82B177501B1E2F67…` |
| `f4_vcp_dash_v32_engine_formal.bin`（FORMAL engine） | 77712 B | `CA56D5BB9640C0A3…` |

bin 字符串核对：`[AUDIO] engine=1`、`engine=1 biquads=7`、`audio engine v3.2`、`audio?`、`[I2S] engine mode` 均在。

安装口：烧 `f4_vcp_dash_v32_engine.hex` 后串口启动横幅应多一行 `[I2S] engine=1 biquads=7`（还有 `[SYS] audio engine v3.2 (AUDIO_ENGINE=1)`）。

## 2. 接口

`Inc\audio_engine.h`：

```c
typedef struct {
    uint16_t rpm;        /* 0..6300+（截 uint16 足够） */
    uint8_t  throttle;   /* 0..100 % */
    uint8_t  gear;       /* 1..6 */
    uint8_t  speed_kmh;
    uint8_t  state;      /* 0=OFF，1=RUN */
    uint8_t  brake;
    uint8_t  turn;       /* 0/1/2（左/右） */
} audio_ctrl_t;

void     AudioEngine_Init(uint32_t fs_hz);      /* AudioI2S_Init 内调用，配系数/清状态/DWT */
void     AudioEngine_Poll(void);                /* 主循环，8ms 限速读快照 + 事件派发 */
void     AudioEngine_Render(int16_t *dst, uint16_t frames); /* DMA 中断逐样本渲染 */
void     AudioEngine_PostEvent(uint8_t type, uint16_t amp_q15); /* 其它模块可投事件 */
uint32_t AudioEngine_GetCpuCycles(void);        /* 上一块渲染周期数 */
void     AudioEngine_LogStats(void);            /* audio? 命令调用 */
```

- 数据来源：`Dashboard_GetAudioState()`（`Src\dashboard.c:1612`，只读快照，不改车辆模型/UI）。
- 渲染节拍：I2S2 DMA 半/全满中断各回填 256 帧（8ms），`audio_fill_half()` 在引擎模式下调 `AudioEngine_Render()`。
- 事件：`AUDIO_EV_KEY=1 / STARTER=2 / STARTER_HIT=3 / PUMP=4 / POP=5 / TICK=6 / THUNK=7 / SHIFT=8`；ISR 侧环形队列深度 8（满丢最旧，`__DMB` 保护头尾指针），主循环 `Poll()` 生产、ISR `ae_events_block()` 消费。
- **不烧录约束**：本版只做编译级 + 离线验证；板上听感由 lead 统一安排。

## 3. 算法链路

```
Dashboard 快照(8ms) ── AudioEngine_Poll ── 边沿派发事件（点火/熄火/换挡/松油回火/转向滴答）
                                              │
DMA ISR × 256 帧 ── AudioEngine_Render ───────┴─────────────► int16 L/R 同值
  点火脉冲(phase+=step_q24) → exc=Q23(amp)
        │
        ├─ 7 模态并联谐振器 bank（Q24/Q23，int64 累加）→ eng
        ├─ chuff 瞬态（点火后 BP250-2200，独立灌入，常数衰减）→ eng
        ├─ 亮度交叉淡化：eng →(1-w)·LP1300 + w·LP(1300+5200·load)
        ├─ body BP240 Q0.9 并联 ×0.55 → HP45 → tanh(1.35x)/0.874
        ├─ + 进气噪声 BP600-3800 × in_amp + 机械噪声 BP2500-9000 × hs_amp
        ├─ + 事件 voice 求和（启动/回火/滴答…）
        └─ tanh 软限幅 ×AE_MASTER_GAIN(0.86) → 限幅 int16
```

## 4. 定点与参数

- 系数 **Q24**（1.0=2^24），状态 **Q23**（1.0=2^23），乘积用 **int64** 累加后 `>>24`；混音/非线性用 FPU float32。
- 7 模态 IR（f, τ, g）：55/.030/1.00、110/.026/.90、220/.020/.75、440/.014/.55、880/.009/.38、1500/.006/.22、2500/.004/.12；
  `r=exp(-1/(τ·FS))`、`θ=2πf/FS`、`b1=g·r·sinθ`、`a1=-2r·cosθ`、`a2=r²`。
- 硬编码 Q24 系数（与参考 `qcoef(mode_coef())` 逐项一致，离线脚本已断言 MATCH）：
  55Hz b1=180989 a1=-33517543 a2=16742300；110: 325709/-33506310/16736935；220: 542525/-33470792/16724869；
  440: 794429/-33354751/16702485；880: 1092308/-32940209/16661111；1500: 1065871/-31942787/16603360；2500: 941661/-29362077/16517109。
- 每块（256 帧）参数：`load=min(thr*1.1,1)`；`w=min(0.2+0.8·load,1)`；`lp_brt=rbj_lp(1300+5200·load)`；`step_q24=round((rpm/30)/FS·2^24)`；`base_amp=0.30+0.55·load+0.22·min(rpm/6000,1)`；`in_amp=(0.040+0.130·load)·min(rpm/6500,1)^0.6`；`hs_amp=0.020·load²·min(rpm/6500,1)`。
- 每样本点火：`phase+=step_q24`，≥2^24 归零并注入 `exc=Q23(base_amp·jit·lope·IGN_IN)`；`jit=1+0.075·(u16(lfsr)-32768)/32768`、`lope=1+0.09·sin(2π·2.3·t+0.7)·(1-load)`；chuff 包络 `CHUFF_AMP·IGN_IN`（Q23），按 `exp(-1/(0.010·FS))` 衰减。
- 噪声：xorshift32 → 偏移二进制 `(u16-32768)<<8`；chuff BP250-2200、进气 BP600-3800、机械 BP2500-9000（rbj BP：`fc=√(lo·hi)`、`q=fc/(hi-lo)`）。
- 限转：`rpm≥6900` 断油 8 块（64ms），恢复 3 块（24ms）后主循环补一声 POP；换挡 `EV_SHIFT` 断油 80ms（不发声）。
- 主输出：`AE_MASTER_GAIN=0.86`（对应参考 -1.3dBFS 目标；离线无事件峰值 0.571 = -4.9dBFS，留 ~5dB 余量给事件层，必要时可提到 1.0~1.1 试听）。

事件表（`ae_voice_start()`；amp 已含该事件归一化）：

| 事件 | 触发 | 时长 | 合成 | 相对幅度 |
|---|---|---|---|---|
| KEY | 点��（state 0→1） | 12 ms | 900Hz 单音 | 0.10 |
| PUMP | 同上（延迟 3 块=24ms） | 550 ms | 1600Hz τ250ms | 0.012 |
| STARTER | 同上（8 块=64ms） | 800 ms | 430Hz+0.4×860Hz，6.5Hz FM，Hann^0.35 | 0.085 |
| STARTER_HIT ×4 | 同上（17/42/67/92 块 ≈ 136/336/536/736ms） | 90 ms | 55Hz τ20ms | 0.13 |
| THUNK | 熄火（1→0） | 250 ms | 像回火 | 0.30 |
| POP | rpm>4000 且油门骤降≥25 点；限转恢复 | 250 ms | 白噪 BP100-900 + 0.5×BP1800-6000 + 65Hz，双包络 | 0.45（rpm>6200 用更高 amp） |
| TICK | 转向灯开启瞬间、之后每 500ms | 45 ms | 1050Hz+0.6×2600Hz | 0.13 |
| SHIFT | 挡位变化 | — | 只断油 80ms，不发声 | — |

## 5. 离线逐样本验证

脚本：`f4-preview\_sim_audio_engine.py`（镜像 C 引擎定点/浮点路径：硬编码 Q24、rbj、256 点 sin LUT、256 帧块、同 load/amp；控制输入用参考引擎 `ctrl_arrays()`，无事件层）。
参考：`docs\audio_ref_engine.py` 的 `render_engine(fixed=False)`（Python 双精度浮点）。

```powershell
$env:PYTHONIOENCODING='utf-8'; C:\Python314\python.exe E:\6_harness\car-edc\f4-preview\_sim_audio_engine.py
# 输出：E:\6_harness\car-edc\f4-preview\serial_log_v32_engine_sim.txt
```

结果（7s，seed 20261125）：

| 项目 | 结果 | 判据 |
|---|---|---|
| Q24 系数表 vs 参考 qcoef | 7/7 逐项 MATCH | 必须一致 |
| SNR 定点 C vs 浮点参考（连续控制） | **63.4 dB** | ≥40 dB → PASS（参考自检 54.9dB） |
| SNR 同一量化控制输入 | 51.0 dB | 实现精度口径 |
| 连续控制参考 vs 量化输入 | 30.1 dB | 差异来自 Dashboard 8ms 快照量化（rpm 整数 / 油门 1%），非定点误差 |
| 峰值（无事件，pre-master / 最终） | 0.782 / **0.571（-4.9dBFS）** | 零削顶 |
| 分段 RMS（镜像/参考） | idle 0.050/0.050、mid 0.180/0.180、pull 0.259/0.259、high 0.266/0.267 | 电平一致 |
| 基频（镜像 vs 期望） | idle 28.7/30.3（-5.2%）、mid 90.7/99.3（-8.7%）、pull 203.8/203.2（+0.3%）、high 206.5/205.6（+0.4%） | 高转速段准确；低转速段信噪比低属正常 |
| 梳状比 comb（idle/mid/pull/high） | 0.89 / 0.72 / 0.99 / 0.99 | pull/high 符合 4 缸点火谐波 |

说明：离线镜像**不含事件层**（事件合成只在板上听感/示波器验证）；C 与参考的实现差异仅剩 LUT sin 插值精度与 float32 累加（已含在 63.4dB 内）。

## 6. CPU 预算与风险（重点）

- 静态估算：约 300+ 条指令/样本（含 7×3 int64 MAC + 3 个定点 BPF + 4 个浮点 biquad + tanh + voice），保守估 **12~15% @96MHz**（8ms 块预算 768000 cycles）。
- **高于 research 的 8% 预算**：功能不受影响（ISR 占约 1/6，主循环仍可跑 25fps UI + 车辆模型），但文档需如实标注；真值以板上 `audio?` 的 `cpu=x.y%`（DWT 实测上一块渲染周期）为准。
- 若实测接近/超过 15% 或要求压到 8%，候选优化（按收益）：
  1. 噪声 BPF（chuff/intake/hiss）与亮度 LP 改 float32 单精度（Q23 精度对这些非谐振滤波器不必要）；
  2. tanh 逼近改 64 点 LUT；
  3. `fs 32k→16k`（CPU 线性减半，但 >8kHz 内容丢失，需与用户确认音色）；
  4. 7 模态砍到 5（去 1500/2500 弱模并重标定），会改变音色、需重新对参考引擎。
- 其它风险：事件层未经离线比对/板上听感（只代码走读）；`AE_NOISE_GAIN=3.0`、POP/STARTER 幅度为参考标定值，实板需按听感微调；限转/换挡断油依赖 dashboard 快照 8ms，瞬态可能有 8ms 级延迟。

## 7. 上板验证清单（engine 版，等 lead 统一烧）

1. 烧 `f4_vcp_dash_v32_engine.hex`（VAL），复位，串口应见：`[USB]` → `[SYS] board=VALIDATION build=v3.1` → `[SYS] audio engine v3.2 (AUDIO_ENGINE=1)` → `[I2S] start fs=32000` → `[I2S] bclk=1024000 …` → `[I2S] engine=1 biquads=7`。
2. **怠速听感**：连续低频（≈29Hz 基频）排气声，不应有 1kHz 蜂鸣（tone 已禁用）。
3. 踩油门/高转：声调随转速上升、音量/亮度随负载增加；松油 4000rpm 以上有回火 pop；换挡有短暂断油。
4. 点火/熄火：钥匙 click → 油泵 → 起动机 → 4 次撞击；熄火 thunk。
5. 转向灯：开启瞬间 + 每 500ms 滴答（与视觉同步）。
6. `audio?` → `[AUDIO] engine=1 fs=32000 block=256 rpm=… load=…% peak=… rms=… cpu=x.y%`，记录 cpu 百分比（**关键**）、peak（0..32767 内）。
7. `i2s?` → ht/tc 持续增长（DMA 正常）；`tone on` → `[I2S] engine mode: tone disabled`。
8. 音量：如偏小，先改 `AE_MASTER_GAIN`（0.86→1.0/1.1）重编；上位音量以实际听感为准。
9. 回归：车辆/换挡/转向/皮肤/DFU 行为与 v3.1 一致（引擎只挂 I2S 渲染，不改 dashboard 语义）。

## 8. 风险 / 未验证项 / 回滚

- **未烧录**：本机无板（ST-Link 在线但按 lead 约定不擅自烧）；上板数据（CPU/底噪/听感/事件层）全部待实测。
- 未做 MASTER_GAIN 与噪声增益的板上标定；POP/STARTER 峰值可能与音乐/提示音叠加削顶（tanh 已软限幅）。
- 未验证与后续正式版 PCB（Ø15 喇叭、SD 分压、GAIN 6/9dB）的差异。
- **回滚**：`ENGINE=off AUDIO=on` → 回 v3.1 1kHz 正弦自检版（`f4_vcp_dash_v31_i2s.hex`）；默认构建（不传 AUDIO/ENGINE）→ 回无音频 v3.0 行为，与 v3.1/v3.2 的默认产物字节级一致（RAM/text/data 相同）。

## 9. 文件清单

- 新增代码：`Src\audio_engine.c`（1056 行 / 36371 B）、`Inc\audio_engine.h`（53 行）。
- 修改：`Src\audio_i2s.c`（引擎/正弦双路径 + Banner/SetTone）、`Src\main.c`（`AudioEngine_Poll` + 引擎横幅）、`Src\cli.c`（`audio?`）、`Inc\board_config.h`（`AUDIO_ENGINE` 默认 0）、`Inc\dashboard.h` + `Src\dashboard.c:1612`（只读快照接口）、`build-gcc\Makefile`（`ENGINE` 开关/目录后缀/`both_engine`）。
- 产物：`f4-preview\f4_vcp_dash_v32_engine.hex/.bin`、`f4_vcp_dash_v32_engine_formal.hex/.bin`。
- 构建日志：`f4-preview\_build_v32_engine.log`。
- 离线验证：`f4-preview\_sim_audio_engine.py`、`f4-preview\serial_log_v32_engine_sim.txt`；参考 `docs\audio_ref_engine.py`；方案 `docs\audio-port-plan.md`。
- 前序：`docs\fw-i2s-bringup.md`（v3.1 I2S bring-up / 接线 / 命令表）；硬件 `docs\audio-hardware-bom.md`。
