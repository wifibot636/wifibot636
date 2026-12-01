/* audio_engine.h -- 声浪引擎（task-12 / v3.2）
 *
 * 把 docs\audio-port-plan.md + docs\audio_ref_engine.py 的参考实现移植到 F411：
 *   7 个并联二阶谐振器（Q24 系数 / Q23 状态 / int64 累加）模拟排气冲激响应
 *   + 点火脉冲串（f_fire = rpm/30，4 缸）+ chuff 气流噪声（独立 250~2200Hz BPF）
 *   + 进气/机械噪声（xorshift LFSR）+ 负载亮度（LP 交叉淡化）
 *   + 事件层（回火 pop / 转向滴答 / 启动 / 熄火）+ tanh 软限幅。
 *
 * 数据流（只读车辆模型，不改模型语义）：
 *   Dashboard_Tick() 每帧维护车辆状态
 *        │  main loop，AudioEngine_Poll() 内部限速 8ms
 *        ▼
 *   Dashboard_GetAudioState() ──► audio_ctrl_t 快照（rpm/thr/gear/state/brake/turn）
 *        │                         + 边沿检测派发事件（启动/熄火/换挡/回火/转向滴答）
 *        ▼
 *   I2S2 DMA 半/全满中断 ──► AudioEngine_Render(dst, 256) 逐样本合成
 *
 * 开关：只有 `make AUDIO=on ENGINE=on`（-DAUDIO_ENGINE=1）才编译进来；
 *   AUDIO_ENGINE=0 时本模块所有函数为空实现，I2S 仍输出 v3.1 的 1kHz 正弦自检，
 *   默认构建（AUDIO=off）与 v3.0/v3.1 行为完全一致。
 *
 * 定点约定（与 Python 参考实现一致）：系数 Q24、状态 Q23、int64 累加；
 *   y = (b1*x1 - a1*y1 - a2*y2) >> 24。混音/非线性用 FPU float32。
 */
#ifndef __AUDIO_ENGINE_H
#define __AUDIO_ENGINE_H

#include <stdint.h>

/* 车辆状态快照（125Hz 控制率；字段与 dashboard 只读接口一一对应） */
typedef struct {
    uint16_t rpm;        /* 0..7600 */
    uint8_t  throttle;   /* 0..100 (%) */
    uint8_t  gear;       /* 1..6 */
    uint8_t  speed_kmh;  /* 0..255 */
    uint8_t  state;      /* 0=OFF, 1=RUN */
    uint8_t  brake;      /* 0/1 */
    uint8_t  turn;       /* 0=off, 1=left, 2=right */
} audio_ctrl_t;

/* 事件类型（AudioEngine_PostEvent 的 type 参数） */
#define AUDIO_EV_KEY          1U   /* 按键 click：900Hz 12ms */
#define AUDIO_EV_STARTER      2U   /* 起动机啸叫：0.8s */
#define AUDIO_EV_STARTER_HIT  3U   /* 起动机 4 次撞击：55Hz τ20ms */
#define AUDIO_EV_PUMP         4U   /* 油泵：1600Hz τ250ms */
#define AUDIO_EV_POP          5U   /* 回火 pop：噪声 + 65Hz */
#define AUDIO_EV_TICK         6U   /* 转向滴答：1050+2600Hz 45ms */
#define AUDIO_EV_THUNK        7U   /* 熄火 thunk：同 pop */
#define AUDIO_EV_SHIFT        8U   /* 换挡：短断油（不发声） */
#define AUDIO_EV_BRAKE        9U   /* 刹车嘶声（ABS 式滤波噪声，200ms） */

/* 初始化引擎状态与系数（主循环、AudioI2S_Init 之后调用一次）。
 * AUDIO_ENGINE=0 时为空实现。 */
void AudioEngine_Init(uint32_t fs_hz);

/* 主循环调用：内部按 8ms 限速，读 Dashboard_GetAudioState() 更新快照、
 * 做边沿检测并派发事件。AUDIO_ENGINE=0 时为空实现。 */
void AudioEngine_Poll(void);

/* I2S DMA 半/全满中断调用：合成 frames 帧（立体声，L/R 同值）写入 dst。
 * 纯整数/float，无 printf/无阻塞。AUDIO_ENGINE=0 时输出静音。 */
void AudioEngine_Render(int16_t *dst, uint16_t frames);

/* 事件入队（ISR 安全，单生产者=主循环 / 单消费者=DMA 中断，环形深度 8）。
 * amp_q15 为相对幅度（0..32767），不同事件内部各有基准幅度。 */
void AudioEngine_PostEvent(uint8_t type, uint16_t amp_q15);

/* RACE 构建专用：由 race_demo 每帧直接喂车辆状态（替代 Dashboard_GetAudioState）。
 * 主循环上下文调用；喂过一次后 AudioEngine_Poll 才做边沿检测/事件派发。
 * 非 RACE 构建该函数为空实现。 */
void AudioEngine_SetInputs(const audio_ctrl_t *in);

/* 最近一次 Render 的 CPU 周期数（DWT->CYCCNT，96MHz 下 1 周期≈10.4ns）。 */
uint32_t AudioEngine_GetCpuCycles(void);

/* 打印 "[AUDIO] engine=1 fs=32000 block=256 peak=... rms=... cpu=...%"
 * （CDC 命令 `audio?`）。AUDIO_ENGINE=0 时打印未编译提示。 */
void AudioEngine_LogStats(void);

#endif /* __AUDIO_ENGINE_H */
