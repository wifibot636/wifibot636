/* input_buttons.h -- 正式版（BOARD_FORMAL）5 键输入：15ms 消抖 + 单击/长按事件
 *
 * 只在 BOARD_SELECT == BOARD_FORMAL 时参与编译（input_buttons.c 整体由
 * board_config.h 的板型宏包住；VALIDATION 构建为空 TU，不占 flash/ram）。
 *
 * 键位（docs\pinmap.md v0.2）：
 *   左转 PB2 / 右转 PB1 / 油门 PB10 / 刹车 PB14 / 点火 PC13 / 模式 PA8（可选）
 * 全部上拉输入，按下 = 低电平。
 *
 * 事件模型：
 *   - 单击（按下沿）立即产生 turn_left / turn_right / mode_click；
 *   - 点火键（START）短按在"松开时"产生 start_click（<1s），
 *     长按 1s / 2s 期间分别产生 start_long_skin / start_long_dfu（各一次），
 *     长按后松开不会再产生 start_click；
 *   - 油门/刹车为电平量，用 InputButtons_ThrottleHeld() / InputButtons_BrakeHeld()。
 */
#ifndef __INPUT_BUTTONS_H
#define __INPUT_BUTTONS_H

#include <stdint.h>

#define BTN_DEBOUNCE_MS    15U   /* 消抖窗口（与验证板 key_scan 一致） */
#define BTN_LONG_SKIN_MS   1000U /* START 长按 1s：待机切 VC/RS 皮肤 */
#define BTN_LONG_DFU_MS    2000U /* START 长按 2s：请求跳 USB-DFU bootloader */

typedef struct {
    uint8_t turn_left;       /* 左转键单击（落下沿） */
    uint8_t turn_right;      /* 右转键单击（落下沿） */
    uint8_t start_click;     /* 点火键短按（松开时产生，<1s） */
    uint8_t start_long_skin; /* 点火键长按 1s（只触发一次） */
    uint8_t start_long_dfu;  /* 点火键长按 2s（只触发一次） */
    uint8_t mode_click;      /* 模式键单击（可选键，未装恒 0） */
} btn_events_t;

/* 初始化按钮 GPIO（上拉输入）并采样初始电平；FORMAL 构建下由 Dashboard_Init 调用 */
void InputButtons_Init(void);

/* 每个 tick（约 40ms）调用一次：采样、消抖、更新单击/长按事件 */
void InputButtons_Update(uint32_t now);

/* 取走自上次调用以来累计的事件（调用后清零），适合 40ms 轮询 */
btn_events_t InputButtons_TakeEvents(void);

/* 消抖后的电平量：1 = 按住 */
uint8_t InputButtons_ThrottleHeld(void);
uint8_t InputButtons_BrakeHeld(void);
uint8_t InputButtons_StartHeld(void);

#endif /* __INPUT_BUTTONS_H */
