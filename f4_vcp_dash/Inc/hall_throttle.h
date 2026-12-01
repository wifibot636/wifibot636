/* hall_throttle.h -- 霍尔扳机预留接口（后续升级，默认关）
 *
 * 当前正式版（BOARD_FORMAL）维持 5 键按钮方案，不做拨杆/霍尔扳机；
 * 本模块为后续升级预留：
 *   BOARD_HALL_THROTTLE=0（默认，board_config.h）
 *       -> 不编译 ADC 代码、不初始化 PA4/PA5，VAL/FORMAL 行为完全不变；
 *   BOARD_HALL_THROTTLE=1（后续）
 *       -> Src\hall_throttle.c 初始化 PA4=ADC1_IN4 / PA5=ADC1_IN5 双霍尔
 *          扳机（ADC1 单次软件触发、12bit），提供原始值与百分比换算。
 *
 * 接线/标定前不要打开；打开后仍需把输出接到 FORMAL 的油门输入逻辑，
 * 并在 board_config.h 里给标定区间（HALL_RAW_MIN/MAX，见 .c）。
 */
#ifndef __HALL_THROTTLE_H
#define __HALL_THROTTLE_H

#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

/* 初始化 ADC1 + PA4/PA5（仅 BOARD_HALL_THROTTLE=1 时有实际动作）。
 * 返回 0=成功；1=HAL_ADC_Init 失败；2=校准失败；默认关时恒返回 0。 */
uint8_t HallThrottle_Init(void);

/* 读一路原始值（ch: 0=PA4/ADC1_IN4，1=PA5/ADC1_IN5），12bit 0..4095。
 * 默认关时恒返回 0。 */
uint16_t HallThrottle_ReadRaw(uint8_t ch);

/* 原始值 -> 油门百分比 0..100（默认标定 400..3600，可改 .c 的宏）。
 * 默认关时恒返回 0。 */
uint8_t HallThrottle_GetPercent(uint8_t ch);

#ifdef __cplusplus
}
#endif

#endif /* __HALL_THROTTLE_H */
