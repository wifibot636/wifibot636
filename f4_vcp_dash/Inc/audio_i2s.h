/* audio_i2s.h -- I2S2 声浪输出（v3.1 bring-up 骨架）
 *
 * 当前阶段（task-10）：只验证 I2S 链路 —— I2S2 主机发送 + DMA 双缓冲 +
 * 1kHz 正弦自检，AUDIO_BRINGUP 宏默认关闭，不接车辆模型。
 *
 * 后续（task-12）：在 DMA 半/全满回调里调用 audio_block_render()，
 * 替换正弦填充，把 rpm/throttle/gear/事件接进来。
 */
#ifndef __AUDIO_I2S_H
#define __AUDIO_I2S_H

#include <stdint.h>

/* 初始化 I2S2 + DMA 并启动 1kHz 正弦循环输出。
 * AUDIO_BRINGUP=0 时为空实现（不占外设、不改时序）。 */
void AudioI2S_Init(void);

/* USB CDC 枚举成功后调用一次：打印 [I2S] start fs=32000（及 DMA 计数）。
 * 只打印一次，可重复调用。 */
void AudioI2S_LogStart(void);

/* 1 = I2S 已启动并在循环搬运；0 = 未启用/初始化失败。 */
uint8_t AudioI2S_IsRunning(void);

/* ---- v3.1 CDC 行命令接口（cli.c 调用） ---- */

/* 设置测试正弦：on=1 打开、on=0 静音（DMA 继续跑，输出 0）；
 * freq_hz 有效范围 20~8000Hz，0 等同静音。
 * 返回 1=已生效，0=音频未编译/未启动（AUDIO_BRINGUP=0 时会打印未启用提示）。 */
uint8_t AudioI2S_SetTone(uint8_t on, uint32_t freq_hz);

/* 打印 "[I2S] stats started=%d fs=%lu bclk=%lu ht=%lu tc=%lu"（i2s? 命令）。 */
void AudioI2S_LogStats(void);

/* 重打 [I2S] start/bclk 横幅（boot? 命令；不受 LogStart 只打一次的限制）。 */
void AudioI2S_Banner(void);

#endif /* __AUDIO_I2S_H */
