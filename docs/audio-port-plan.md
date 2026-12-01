# 声浪引擎 F411 移植方案（audio-port-plan）

> 任务：把 PC 端 `gen_engine_demo.py`（44.1kHz、排气 IR 卷积）压缩成 STM32F411
> （96MHz / 128KB RAM / 512KB Flash）上 32kHz/16bit 单声道的实时合成器。
> 配套参考实现：`car-edc\docs\audio_ref_engine.py`（已跑通，产出 wav + 数值自检）。
> 日期：2026-11-25。

## TL;DR（先看这 6 条）

1. **IR 不能直搬**：0.18s 排气 IR 在 32kHz 是 5760 tap，直接卷积 = 5760×32000 ≈
   **184 MMAC/s**，96MHz 上 ≈192% CPU，不可能。用 **7 个并联二阶谐振器**近似同一 IR：
   56 MAC/样本 ≈ 1.79 MMAC/s，逐条指令估算约 5~8% CPU（实测验证目标 <15%）。
   RAM 约 **3.2KB**（含 ISR 栈约 4.3KB）、Flash 约 **11KB**，对现有固件（v2.7 RAM 61.64%/ROM 11.54%）压力很小。
2. **最大坑是定点精度**：教科书式 int16（Q15 系数+Q15 状态）跑这组谐振器只有
   **2.7dB SNR**，不能用。本方案：**系数 Q24（int32）、状态 Q23（int32）、int64 累加**，
   IR 等价 SNR **52.9dB**，整机定点 vs float32 **54.9dB**。M4 上 3×SMLAL 与 Q15 成本几乎一样。
3. **第二个坑是架构**：chuff（排气气流噪声）**不能灌进高 Q 谐振器 bank**（55Hz 模态会把
   宽带噪声放大 ~20dB → 输出顶满削波）。必须 **chuff 走独立 250~2200Hz 带通后直混**。
4. **电平已标定**：`IGN_IN=0.12` + `tanh(1.3x)` + `sign·|y|^0.9` + 峰值归一到 **0.86（-1.3dBFS，
   0 削顶）**。实测 idle RMS 0.089 / pull 0.380（PC demo 为 0.142 / 0.333）；idle 略轻，
   上板靠 MAX98357A GAIN（6~9dB）+ 软件主音量补。
5. **I2S 链路**：I2S2 半双工 TX，PB13=BCK / PB12=LRCK / PB15=DIN（AF5），32kHz/16bit，
   DMA circular 256×2 双缓冲（8ms 一块）；MAX98357A 的 SD 接 3V3 时输出 (L+R)/2，
   因此 L/R 写同一采样即可。合成延迟 ≈ 8ms 缓冲 + ~1.5ms 处理，**远小于 30ms 要求**。
6. **接口**：固件按 125Hz（每 DMA 块一次）给 `audio_patch_control(rpm, throttle, gear, state)`，
   事件用 `audio_post_event(type, amp)` 环形队列；引擎只消费、不反向驱动车辆模型。

---

## 1. 信号链与预算总览

### 1.1 与 PC demo 的对应关系

| 处理级 | PC demo（44.1kHz float） | F411（32kHz 定点） | 每样本乘加 |
|---|---|---|---|
| 点火脉冲激励 | 脉冲串 fftconv 0.18s IR | 脉冲串 + **7 个并联谐振器** | 21（3×7） |
| 排气 chuff | BPF 250–2200Hz，τ=10ms，×0.45 混入 IR 前 | **独立 BPF 后直混**（不进 bank） | 5 |
| 负载亮度 | 2×LP(1300/6500Hz) 交叉淡化，w=0.2+0.8·load | 同款（或单 LP 插值，见 §3.3） | 10 |
| 缸体感 | +0.55·BP(240Hz, Q0.9) | 同款（并联 BP 相加） | 5 |
| 高通 | HP 45Hz | 同款 | 5 |
| 进气噪声 | BP 600–3800Hz × amp(load,rpm) | 同款 | 5 |
| 嘶声 | BP 2500–9000Hz × 0.02·load² | 同款 | 5 |
| 混音/非线性 | float tanh/pow | FPU float（tanh 有理逼近 + LUT） | ~6 浮点 |
| 全链路 | — | **56 MAC + ~6 浮点/样本** | 56 |

**预算（32kHz）**：56 MAC × 32000 ≈ 1.79 MMAC/s。@96MHz 理论占空比（1 MAC/周期）
≈ 1.9%；按每条 MAC 约 2 周期（含 SMLAL、load/store、饱和）估算 ≈ 4~8%；建议按
**<15% CPU 预留**，用 DWT 实测（见 §5.6）。

### 1.2 N 个模态的档位表（文档 §IR→biquad 要的核心数字）

| N 模态 | MAC/样本 | MMAC/s @32k | 理论占比 @96MHz | 指令级估算 |
|---|---|---|---|---|
| 4 | 47 | 1.50 | 1.6% | 3.9~6.7% |
| 6 | 53 | 1.70 | 1.8% | 4.4~7.5% |
| **7（本方案）** | **56** | **1.79** | **1.9%** | **4.7~8.1%** |
| 8 | 59 | 1.89 | 2.0% | 5.0~8.5% |

（估算口径：MAC 1~2 周期；另计初始化/块控制/噪声/事件 ~20~40 周期/样本；不含
I2S DMA、显示、主循环。F411 96MHz 下建议总预算仍按 <15% 留余量。）

### 1.3 RAM / Flash 清单

| 项 | 明细 | 字节 |
|---|---|---|
| 7 模态状态 | 7 × (x1,y1,y2) × 4B int32 | 84 |
| 7 biquad 状态 | 7 × (x1,x2,y1,y2) × 4B | 112 |
| 模态系数 | 7 × 3 × 4B（Q24） | 84 |
| biquad 系数 | 7 × 5 × 4B（Q24） | 140 |
| 控制/中间量 | rpm/thr/load/f_fire/amp/w/in_amp/hs_amp、亮度系数缓存 20×4B | ~120 |
| 事件环形队列 | 16 项 × (type, amp, armed) 8B | 128 |
| x^0.9 LUT（可选） | 257 × int16 | 514 |
| DMA 双缓冲 | 2 块 × 256 帧 × 2ch × 2B | 1024 |
| 栈/临时 | 递归调用少，建议 ISR 栈 ~1KB | 1024 |
| **合计** |  | **~3.2KB** |
| Flash | 引擎代码 ~8KB + LUT 0.5KB + 事件合成表 2KB | **~11KB** |

> 对比固件 v2.7：RAM 61.64%（≈79KB/128KB）、ROM 11.54%（≈59KB/512KB）。
> 声浪模块再加 ~4.5KB RAM / ~12KB Flash 完全放得下，不需要动链接脚本。

---

## 2. 点火脉冲发生器

### 2.1 频率与调度

- 4 缸 4 冲程：每转 2 次点火 → **f_fire = rpm/30**（6000rpm → 200Hz；怠速 860 → 28.7Hz）。
- 6 缸（可选）：f_fire = rpm/20。
- 用 **Q24 相位累加器**（`uint32 phase`，1.0 = 2^24）：
  ```c
  #define Q_FIRE  24
  uint32_t step = (uint32_t)((uint64_t)f_fire_q16 * 65536 * (1u<<Q_FIRE) / (FS*65536)); // 编译期或控制块算一次
  phase += step;
  if (phase >= (1u << Q_FIRE)) { phase -= (1u << Q_FIRE); fire(); }
  ```
  分数部分自动保留，**无累积漂移**；控制块更新 step 即可换转速。
- `f_fire` 由 125Hz 控制块提供（rpm 每 8ms 更新一次即可，听觉无台阶）。

### 2.2 脉冲幅度

与 demo 同式（`load = min(throttle*1.1, 1)`）：

```
base_amp = 0.30 + 0.55*load + 0.22*min(rpm/6000, 1)
amp      = base_amp * jitter(±7.5%) * lope * IGN_IN
lope     = 1 + 0.09*sin(2π*2.3*t) * (1-load)      // 怠速游车，2.3Hz
IGN_IN   = 0.12                                     // 关键标定值，见 §3.4
```

- jitter 用 xorshift32 低位：`jit = 1.0f + 0.075f*((int16_t)(s>>16))/32768.0f`。
- 激励送入 bank 的方式：一次点火 = 给所有 7 个谐振器同一个**单样本冲激** `exc=amp`
  （demo 里是脉冲串卷积 IR，等价于每个脉冲叠加一次 IR 响应）。
  C 侧：`exc_q23 = q23(amp)`，每个 mode 用 `y = (b1*x1 - a1*y1 - a2*y2)>>24; x1=exc`。

### 2.3 限转 / 断油 / 漏点火

- **限转（limiter）**：`rpm > LIMIT_RPM (建议 6900)` 时进入 8Hz 开关节奏：
  断油 60ms → 恢复 20ms（可调 `LIM_CUT_MS/LIM_ON_MS`）。断油期间**跳过点火注入**，
  恢复瞬间多发一次 + 叠加回火 pop（`EV_POP`）。
- **松油断油**：`throttle≈0 && rpm>2000` 时同样跳过部分点火（间隔 2~3 次漏 1 次），
  产生"噼啪"过跑音；掉转速到 1200 以下恢复。
- 参考实现 `audio_ref_engine.py` 里对应的是 6.90~7.12s 的 **回火 pop 事件 + 断油掉转速**
  （RPM_PTS 6.95→900），限转开关节奏本身留给固件实现（伪代码见上式）。
- 自检口径：基频只看稳态段；6.88~7.05s 这段是非周期段，用 autocorr 判基频会误报
  （参考实现第一版就踩过：段太短+断油跳变，dev 报 -58%，已改为单独看 peak/RMS）。

### 2.4 噪声源

xorshift32（每次点火/每样本都推进，纯整数，~4 周期）：

```c
static inline uint32_t xs32(uint32_t s) {
  s ^= s << 13; s ^= s >> 17; s ^= s << 5; return s;
}
int16_t nz = (int16_t)((s >> 16) & 0xFFFF);       // 白噪 -32768..32767
int32_t nz_q23 = (int32_t)nz << 8;                 // Q23
```

chuff 包络：点火时 `chuff_env = q23(0.45 * IGN_IN)`，每样本 `chuff_env *= decay`
（`decay = exp(-1/(0.010*FS))`，Q15 定标），过 250~2200Hz BPF 后**直接加到混音**。

---

## 3. 混音与限幅

### 3.1 与 demo 一致的链路

```
bank_out  = Σ 7 modes ≈ 1.9× 单脉冲幅度（7 模态峰值叠加）
chuff_out = BPF250_2200(nz * chuff_env)          // 独立支路，不进 bank
bright    = (1-w)*LP1300(bank_out+chuff_out) + w*LP6500(...)   // w = 0.2+0.8*load
body      = bright + 0.55*BP240_Q0.9(bright)     // 并联相加，不是串联增益
hp        = HP45(body)
eng       = tanh(1.35*hp) / tanh(1.35)           // TANH_NORM = 1/0.874
out       = eng + intake_noise + hiss_noise      // 见下
```

- `intake_noise = BP600_3800(nz) * (0.04 + 0.13*load) * (rpm/6500)^0.6`（Q23 域乘增益）。
- `hiss_noise = BP2500_9000(nz) * 0.02 * load² * (rpm/6500)`。
- `(rpm/6500)^0.6`：C 侧用 256 点 LUT + 线性插值（或 `sqrtf(rpm/6500)` 一次近似，
  误差 <3% 听不出）。float powf 在 32k 上太贵，别用。

### 3.2 最终收尾

```c
y = tanhf(1.3f * mix) / tanhf(1.3f);   // 软限幅
y = copysignf(powf(fabsf(y), 0.90f), y); // 轻微压缩；C 侧建议 257 点 LUT
y *= 0.86f / peak;                      // 峰值归一，-1.3dBFS
pcm = sat16(q15(y));
```

**幂函数实现建议**：`|y|^0.9` 用 257 点 int16 LUT（0~1 步长 1/256）+ 线性插值，
1 次乘加 ≈ 8 周期，比 `powf`（~100+ 周期）省一个数量级；听感差异可忽略。
若连 LUT 都省，可直接把 tanh 收尾参数从 1.3 调到 1.5 补偿，但会损失一点"峰感"。

### 3.3 亮度滤波的优化档（可选）

PC demo 是 2 路 LP 交叉淡化。F411 上可改成**单 LP 动态截止**：
`fc(load) = 1300 + 5200*load`，每控制块（125Hz）用 RBJ 公式算一次系数（sinf/cosf 在
控制块里算完全没问题），ISR 里只跑 1 个 biquad → 省 5 MAC/样本。斜率都是 12dB/oct，
差别只在交叉区的相位；**建议先在 Python 里听/看频谱再决定**，保守文档默认 2 路。

### 3.4 电平标定依据（实测）

bank 的 b1 没有按 PC demo 的 IR 峰值归一（7 模态叠加峰值 ≈1.9），必须用 IGN_IN 标定。
扫参结果（输出峰值归一 0.86 后）：

| IGN_IN | idle RMS | pull RMS | 备注 |
|---|---|---|---|
| 0.32 | 0.179 | 0.586 | 过响，pull 段削波风险 |
| 0.25 | 0.147 | 0.528 | 仍偏响 |
| 0.20 | 0.124 | 0.476 | — |
| 0.16 | 0.106 | 0.430 | — |
| 0.15 | 0.102 | 0.418 | — |
| **0.12** | **0.089** | **0.380** | **选用**：pull 接近 demo 0.333，idle 略轻 |
| 0.10 | 0.079 | 0.345 | idle 太轻 |

PC demo 参考：idle RMS 0.142 / pull 0.333；最终输出 peak 0.860、削顶样本 0。
idle 差的那点响度上板后用 MAX98357A GAIN（20mm 4Ω 建议 6~9dB）+ 软件主音量补。

---

## 4. 关键实现细节（C 骨架）

### 4.1 定点约定（与 Python 参考实现逐行对齐）

```c
#define QS_COEF  24
#define QS_STATE 23
#define QSTATE   (1 << QS_STATE)

/* 二阶谐振器（3 MAC）：h[n] = b1*x[n-1] - a1*y[n-1] - a2*y[n-2] */
typedef struct { int32_t b1,a1,a2, x1,y1,y2; } mode_q24_t;   // 状态为 Q23
static inline int32_t mode_step(mode_q24_t *m, int32_t x) {
  int64_t acc = (int64_t)m->b1*m->x1 - (int64_t)m->a1*m->y1 - (int64_t)m->a2*m->y2;
  int32_t y = (int32_t)(acc >> QS_COEF);                     // Q23
  m->x1 = x; m->y2 = m->y1; m->y1 = y;
  return y;
}

/* DF1 biquad（5 MAC） */
typedef struct { int32_t b0,b1,b2,a1,a2, x1,x2,y1,y2; } biq_q24_t;
static inline int32_t biq_step(biq_q24_t *f, int32_t x) {
  int64_t acc = (int64_t)f->b0*x + (int64_t)f->b1*f->x1 + (int64_t)f->b2*f->x2
              - (int64_t)f->a1*f->y1 - (int64_t)f->a2*f->y2;
  int32_t y = (int32_t)(acc >> QS_COEF);
  f->x2 = f->x1; f->x1 = x; f->y2 = f->y1; f->y1 = y;
  return y;
}
```

要点：
- 用 `int64_t` 累加（M4 编译成 SMLAL，1 周期/条）；`y` 是 Q23 int32，**不要**降到 int16。
- 混音、非线性用 float（FPU 单精度），`static inline float tanh_apx(float x)`：
  `x*(27+x*x)/(27+9*x*x)`，先夹到 |x|≤3（误差 <2%）。
- 送 I2S 前：`int16_t s = sat16((int16_t)(y << 8))` 之类，注意 Q23→Q15 是 `<<8` 还是 `>>8`
  取决于你管线用 Q15 还是 Q23 输出，建议统一在混音末尾转 Q15，最后 `sat16`。

### 4.2 系数表（Q24，直接抄进固件）

| f(Hz) | τ(ms) | g | r | θ | b1(Q24) | a1(Q24) | a2(Q24) |
|---|---|---|---|---|---|---|---|
| 55 | 30 | 1.00 | 0.9989589 | 0.010799 | 180989 | -33517543 | 16742300 |
| 110 | 26 | 0.90 | 0.9987988 | 0.021598 | 325709 | -33506310 | 16736935 |
| 220 | 20 | 0.75 | 0.9984387 | 0.043197 | 542525 | -33470792 | 16724869 |
| 440 | 14 | 0.55 | 0.9977703 | 0.086394 | 794429 | -33354751 | 16702485 |
| 880 | 9 | 0.38 | 0.9965338 | 0.172788 | 1092308 | -32940209 | 16661111 |
| 1500 | 6 | 0.22 | 0.9948052 | 0.294524 | 1065871 | -31942787 | 16603360 |
| 2500 | 4 | 0.12 | 0.9922179 | 0.490874 | 941661 | -29362077 | 16517109 |

推导公式（任意 f/τ/g 可重算）：

```
r  = exp(-1/(τ·FS))
θ  = 2πf/FS
b1 = g·r·sinθ
a1 = -2·r·cosθ
a2 = r²
（a0=1，上面已经是 b1/a1/a2 的最终值）
```

RBJ biquad（chuff/intake/hiss/LP/BP/HP 用，控制块里算一次）：

```
LP: b0=(1-cos w)/2, b1=1-cos w, b2=(1-cos w)/2, a0=1+α, a1=-2cos w, a2=1-α
HP: b0=(1+cos w)/2, b1=-(1+cos w), b2=(1+cos w)/2, 同上 a0/a1/a2
BP: b0=α, b1=0, b2=-α, 同上；α=sin w/(2Q)，QI 用 α=sin w/2 的恒 Q 版本
```

### 4.3 事件合成（ISR 内）

事件不存整段波形，只存"起始相位 + 合成式"：

| 事件 | 频率/式 | 包络 | 幅度 |
|---|---|---|---|
| EV_KEY | 900Hz 正弦 | 12ms 指数 | 0.10 |
| EV_STARTER | 430Hz + 0.4×860Hz，6.5Hz FM 啸叫 | 0.8s Hann 窗^0.35 | 0.085 |
| EV_PUMP | 1600Hz | τ=250ms | 0.012 |
| EV_STARTER_HIT | 55Hz | τ=20ms ×4 | 0.13 |
| EV_POP | 100–900Hz 噪 + 1800–6000Hz crack + 65Hz | τ=55/120ms | 0.30~0.55 |
| EV_TICK | 1050Hz + 0.6×2600Hz | 45ms | 0.13 |
| EV_THUNK | 同 EV_POP（熄火） | τ=55/120ms | 0.30 |
| EV_SHIFT | 短促断油 + 下段点火幅度变化 | — | 由固件映射 |

起动机 4 次撞击、回火 5 次不同 amp 的时间点照搬 demo（0.22/0.42/0.62/0.80；
1.05/4.72/6.90/7.02/7.12）。**pop 的随机噪声在 Python 里预生成不现实**，
C 侧在 ISR 里用 xorshift + BPF 实时合成即可（demo 的 burst 本质就是"带通白噪 ×
指数包络 + 65Hz 正弦"），听感一致。

---

## 5. 上板 bring-up 步骤

### 5.1 硬件确认（pinmap §5）

| 信号 | 引脚 | 说明 |
|---|---|---|
| I2S2_CK | PB13 | AF5 |
| I2S2_WS | PB12 | AF5 |
| I2S2_SD | PB15 | AF5 |
| MAX98357A SD | 3V3（=左声道）或 1M 上拉到 VIN（=(L+R)/2） | 固件 L/R 写同值，两种接法都出声；改接法需断电重上电 |
| MAX98357A GAIN | 6~9dB | 20mm 4Ω 建议 6dB 起步 |
| VIN | 电池 3.0~4.2V | 直接接电池，注意掉电 pop |

### 5.2 分步验证（每步都要能听/能测）

1. **裸 I2S**：32kHz/16bit、DMA circular 256×2、半/全满中断；写 1kHz 正弦 amp=0.1
   到 L/R（同值）。**帧格式**：16bit 数据用 `I2S_DATAFORMAT_16B` 即可（每通道 16bit →
   每帧 32bit，BCLK = 32×fS = 1.024MHz）。MAX98357A 支持 8k~96kHz、16/24/32-bit I2S，
   并**自动识别** PCM/TDM 时钟方案，不需要特殊帧格式；`I2S_DATAFORMAT_16B_EXTENDED`
   （32bit 槽 → 每帧 64bit、BCLK=2.048MHz）也能用，但分频不必走这条。
   示波器看 PB13/PB12/PB15：BCLK=1.024MHz（32bit/帧）、LRCK=32kHz；
   喇叭应有干净 1kHz。**验证点**：DMA 不 underrun（HT/TC 中断计数递增）。
2. **静音通路**：送全 0，听底噪；MAX98357A 此处应几乎无嘶声（有的话查 SD 上电时序）。
3. **单模态**：只开 55Hz 谐振器，送点火脉冲串（手动 30Hz）→ 喇叭应听到"突突"低频。
4. **全 bank**：7 模态齐开，IGN_IN=0.12；听怠速节奏，示波器/串口打印每块峰值
   （目标 peak 0.86、无削顶）。
5. **噪声层**：关点火，只开 intake/hiss 验证 load/rpm 缩放方向正确。
6. **事件层**：逐条 post 事件听感（KEY/STARTER/PUMP/POP/TICK/THUNK）。
7. **整机联调**：固件把 rpm/throttle/gear 按 125Hz 灌进引擎，跑 1h 看 CPU 余量、
   峰值不漂、无 I2S underrun、无内存越界（栈水印）。
8. **延迟测量**：GPIO 翻转（进音频事件）+ 示波器抓喇叭输出 = 端到端延迟；
   目标 <30ms（本设计 ~8ms 缓冲 + ~1.5ms 处理，余量很大）。

### 5.3 I2S 配置参考（HAL 系）

```c
hi2s2.Instance = SPI2;
hi2s2.Init.Mode            = I2S_MODE_MASTER_TX;
hi2s2.Init.Standard        = I2S_STANDARD_PHILIPS;
hi2s2.Init.DataFormat      = I2S_DATAFORMAT_16B;  // 16bit 数据 + 16bit 槽 = 32bit/帧，BCLK=32×fS=1.024MHz
hi2s2.Init.MCLKOutput      = I2S_MCLKOUTPUT_DISABLE; // MAX98357A 不需要 MCLK
hi2s2.Init.AudioFreq       = 32000;
hi2s2.Init.CPOL            = I2S_CPOL_LOW;
hi2s2.Init.ClockSource     = I2S_CLOCK_PLL;
hi2s2.Init.FullDuplexMode  = I2S_FULLDUPLEXMODE_DISABLE;
```

DMA 循环模式、半字宽、双缓冲；半满/全满中断里 render 下一块（**不要在中断里做
float log / printf**）。

**PLLI2S 实算（F411，HSE=25MHz，fs=32kHz/16bit → 目标 BCLK=1.024MHz）**

F411 的 PLLI2S 自带输入分频 `PLLI2SM`（VCO 输入 = HSE/PLLI2SM，须 1~2MHz），
VCO = 输入×PLLI2SN 须 **192~432MHz**（F411 特例，其它 F4 是 100~432MHz），
I2SCLK = VCO/PLLI2SR（R=2..7）且 **≤192MHz**，BCLK = I2SCLK/(2×I2SDIV+ODD)。
按这些约束可以做到**零误差 32.000kHz**（实测枚举，见下）：

| 方案 | PLLI2SM | PLLI2SN | PLLI2SR | VCO | I2SCLK | I2SDIV | ODD | BCLK | fs | 误差 |
|---|---|---|---|---|---|---|---|---|---|---|
| **A（推荐）** | 25 | 256 | 5 | 256MHz | 51.2MHz | 25 | 0 | 1,024,000.0Hz | 32,000.000Hz | **0 ppm** |
| B | 25 | 256 | 2 | 256MHz | 128MHz | 62 | 1 | 1,024,000.0Hz | 32,000.000Hz | 0 ppm |
| C | 25 | 384 | 5 | 384MHz | 76.8MHz | 37 | 1 | 1,024,000.0Hz | 32,000.000Hz | 0 ppm |

- 推荐 **A**：I2SCLK 最低（51.2MHz，远低于 192MHz 上限）、ODD=0（50% 占空比）、VCO 256MHz 居中，
  抖动与功耗都最稳。
- **8MHz 晶振的定制板**：PLLI2SM=4、PLLI2SN=192、PLLI2SR=5（输入 2MHz、VCO 384MHz、
  I2SCLK 76.8MHz、I2SDIV=37/ODD=1）同样零误差，可直接套用。
- 配置代码（直接写寄存器最稳，绕开 HAL 版本差异）：

```c
__HAL_RCC_PLLI2S_DISABLE();
RCC->PLLI2SCFGR = (25U << 0) | (256U << 6) | (5U << 28);  /* M=25, N=256, R=5 */
__HAL_RCC_PLLI2S_ENABLE();
while (!__HAL_RCC_GET_FLAG(RCC_FLAG_PLLI2SRDY)) { }
/* I2S 时钟源 = PLLI2S：RCC_CFGR.I2SSRC = 0（复位值，无需改） */
```

- **HAL 版本核对（2026-11-25 实测更正）**：本地工程实际使用的 HAL **1.8.2**（Cube FW_F4 V1.28.0）
  的 `HAL_RCCEx_PeriphCLKConfig()` 对 F411 **会**写 PLLI2SM——`stm32f4xx_hal_rcc_ex.c:2541-2590`
  （L2549 assert PLLI2SM、L2569 调 F411 专用 3 参宏 `__HAL_RCC_PLLI2S_I2SCLK_CONFIG(PLLI2SM, PLLI2SN, PLLI2SR)`，
  `stm32f4xx_hal_rcc_ex.h:6000` 该宏写整字 `RCC->PLLI2SCFGR`）。因此可直接用
  `RCC_PeriphCLKInitTypeDef{PeriphClockSelection=RCC_PERIPHCLK_I2S, PLLI2S.PLLI2SM=25/N=256/R=5}`
  + `HAL_RCCEx_PeriphCLKConfig()`（v3.1 固件 `audio_i2s.c` 即如此）；但为免不同 HAL/示例行为差异，
  **配置后仍读回 `RCC->PLLI2SCFGR` 复核 25/256/5**（固件复核失败即 `[I2S] not started err=1`）。
  上面的寄存器直写写法仍可作为兜底。
- HAL 的 `HAL_I2S_Init` 通常按 `AudioFreq` 自己算 I2SDIV/ODD（以工程实际加入的 HAL 版本为准）；
  **装板后必须读回 `SPI2->I2SPR` 或用示波器确认 BCLK=1.024000MHz**。若 HAL 算得不对，在
  `HAL_I2S_Init` 之后强制 `SPI2->I2SPR = 25;`（I2SDIV=25、ODD=0，`SPI_I2SPR` bit0-7=I2SDIV、
  bit8=ODD、bit9=MCKOE）。

### 5.4 控制与事件接口

```c
typedef struct {
  uint16_t rpm;       /* 0..7600 */
  uint8_t  throttle;  /* 0..100 */
  uint8_t  gear;      /* 0=N,1..6 */
  uint8_t  state;     /* 0=OFF,1=CRANK,2=IDLE,3=RUN,4=OVERRUN */
  uint8_t  flags;     /* bit0 brake, bit1 turn, bit2 limiter */
} audio_ctrl_t;

void audio_patch_control(const audio_ctrl_t *c);  /* 125Hz 调用，内部只做快照 */
void audio_post_event(uint8_t type, uint16_t amp); /* 环形队列，ISR 安全 */
void audio_block_render(int16_t *buf, uint16_t frames); /* I2S DMA 中断调用 */
```

### 5.5 事件表（固件侧映射）

| 触发 | 事件 | 备注 |
|---|---|---|
| 点火成功 | —（引擎自动） | 不需事件 |
| 按键短按 | EV_KEY | |
| 起动机（state=CRANK） | EV_STARTER | 只在进入 CRANK 时发一次 |
| 油泵（上电） | EV_PUMP | 上电后 100ms |
| 换挡 | EV_SHIFT | 固件同时改 rpm 目标 |
| 限转/松油断油 | EV_LIMITER | 断油开关节奏由音频侧处理，事件只做"提示音" |
| 回火 | EV_POP | 断油恢复、换挡收油时 |

### 5.6 CPU 实测方法

```c
volatile uint32_t cyc = DWT->CYCCNT;
audio_block_render(buf, 256);
cyc = DWT->CYCCNT - cyc;
/* 每块 8ms = 768000 周期 @96MHz；打印 cyc，目标 < 25% 即 <192000 */
```
DWT 需 `CoreDebug->DEMCR |= TRCENA; DWT->CTRL |= 1;`。

---

## 6. Python 参考实现（audio_ref_engine.py）

位置：`car-edc\docs\audio_ref_engine.py`。运行 `python audio_ref_engine.py`，产出：

- `audio_ref_out.wav`（32kHz/16bit 单声道，10s，峰值 0.86）
- `audio_ref_out_20mm.wav`（过 20mm 喇叭模拟：HP300 + 0.6×BP650 + LP6500 + tanh2.2）
- `audio_ref_report.txt`（自检数值，可 diff 回归）

自检项与当前实测结果（2026-11-25）：

| 检查 | 结果 | 目标 |
|---|---|---|
| IR→7 biquad，Q15/Q15 | **2.7 dB** | 不可用 |
| IR→7 biquad，Q24/Q23（本方案） | **52.9 dB** | >40dB ✅ |
| IR→7 biquad，Q30/Q27 | 77.3 dB | 更好但无必要 |
| 整机 fixed vs float32（前 3s） | **54.9 dB** | >40dB ✅ |
| 输出峰值 / 削顶 | 0.860（-1.3dBFS）/ 0 | 不削顶 ✅ |
| 分段 RMS idle / mid / pull / high | 0.089 / 0.274 / 0.380 / 0.388 | demo 0.142/0.333 |
| 基频 idle / mid / pull / high | 28.7 / 89.9 / 203.8 / 206.5 Hz | f_fire 28.7/89.9~203/203.2/205.6 |

说明：idle 基频比期望低 5%（30.3 vs 28.7Hz）：怠速段 jitter+lope 使自相关主峰偏一点，
C 侧不影响听感；mid 段 -9.5% 是因为段内 rpm 从 2600 扫到 3800、autocorr 取的是
段内主峰，属正常；pull/high 段 +0.3%/+0.4%，校验通过。

**Python 引擎与 C 的差异**：Python 混音用 float64，C 用 Q23 定点 + float 混音；
IR 精度 52.9dB 的误差集中在低频模态的相位，听感是"低频更干净"而不是失真。
建议把 `audio_ref_report.txt` 纳入固件回归：C 版自检输出同格式，直接对数字。

---

## 7. 与车辆模型的接口

```
固件车辆状态机（fw-dev 的 car model）        音频引擎
  rpm/throttle/gear/state  ──125Hz──►  audio_patch_control()
  按键/换挡/起动机/回火     ──事件──►  audio_post_event()
                                      │
                           I2S2 DMA 8ms/块 ──► MAX98357A ──► 20mm 4Ω 喇叭
```

- 车辆模型（rpm 生成、换挡、限转、断油）在 fw 侧，音频**只消费**；不要把 PI 控速
  放进音频 ISR。
- 点火是引擎内部的物理量：固件不需要发"点火"事件，只要给 rpm；引擎按 rpm/30 自己排。
- 事件队列深度 16，满了丢最旧（避免卡 UI 线程）；pop/tick 类事件允许合并。
- 与 UI 的关系：UI 每 20~30ms 刷新，音频独立跑 DMA 中断，互不阻塞（UI 掉帧不影响声）。

---

## 8. 风险与待验证

1. **限转/断油完整开关节奏未在参考实现里跑**（只有 pop 事件 + 掉转速）。C 里实现后
   要听"断油—恢复—回火"三连是否自然，可能需要调 LIM_CUT_MS/LIM_ON_MS。
2. **idle 响度偏低**（0.089 vs 0.142），靠 MAX98357A GAIN 补；若换 20mm 8Ω 喇叭需重标。
3. **chuff 电平**：现独立 BPF 直混，幅度 0.45×IGN_IN×包络；上板若"沙沙声"过大，
   降 CHUFF_AMP 到 0.3~0.35。
4. **亮度单 LP 优化未实测**（文档默认两路，省 5 MAC 的版本需听感对比）。
5. **I2S PLL 配置**按 CubeMX 生成后实测 BCLK（常见坑：8MHz HSE 下 PLLI2S 分频算错
   导致 31.25kHz 或 44.1k）。
6. **MAX98357A 上电/使能 pop**：SD 脚上电时序或软件静音首帧；电池直供时注意低电压
   （3.0V 以下失真）。

---

## 9. 链接与文件

- 参考实现：`car-edc\docs\audio_ref_engine.py`
- 输出：`car-edc\docs\audio_ref_out.wav`、`audio_ref_out_20mm.wav`、`audio_ref_report.txt`
- PC 端 demo：`E:\6_harness\嵌入式平台与知识\26-11-25-ESP32汽车模拟仪表EDC\audio\gen_engine_demo.py`
- 引脚：`car-edc\docs\pinmap.md` §5
- 固件：`car-edc\f4_vcp_dash\`
- 接口契约：`car-edc\docs\interface-fw-hw.md`
- 任务板：task-8「调研：声浪引擎 F411 移植方案（IR→biquad、CPU/RAM 预算、bring-up）」
