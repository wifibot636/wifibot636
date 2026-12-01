/* USER CODE BEGIN Header */
/**
  ******************************************************************************
  * @file    gpio.c
  * @brief   This file provides code for the configuration
  *          of all used GPIO pins.
  ******************************************************************************
  * @attention
  *
  * Copyright (c) 2022 STMicroelectronics.
  * All rights reserved.
  *
  * This software is licensed under terms that can be found in the LICENSE file
  * in the root directory of this software component.
  * If no LICENSE file comes with this software, it is provided AS-IS.
  *
  ******************************************************************************
  */
/* USER CODE END Header */

/* Includes ------------------------------------------------------------------*/
#include "gpio.h"

/* USER CODE BEGIN 0 */

/* USER CODE END 0 */

/*----------------------------------------------------------------------------*/
/* Configure GPIO                                                             */
/*----------------------------------------------------------------------------*/
/* USER CODE BEGIN 1 */

/* USER CODE END 1 */

/** Configure pins as
        * Analog
        * Input
        * Output
        * EVENT_OUT
        * EXTI
        * Free pins are configured automatically as Analog (this feature is enabled through
        * the Code Generation settings)
*/
void MX_GPIO_Init(void)
{

  GPIO_InitTypeDef GPIO_InitStruct = {0};

  /* GPIO Ports Clock Enable */
  __HAL_RCC_GPIOC_CLK_ENABLE();
  __HAL_RCC_GPIOH_CLK_ENABLE();
  __HAL_RCC_GPIOA_CLK_ENABLE();
  __HAL_RCC_GPIOB_CLK_ENABLE();

  /*Configure GPIO pin Output Level */
  HAL_GPIO_WritePin(GPIOA, RED_Pin|GREEN_Pin|GPIO_PIN_5, GPIO_PIN_SET);

  /*Configure GPIO pin Output Level */
  HAL_GPIO_WritePin(LCD_CS_GPIO_Port, LCD_CS_Pin, GPIO_PIN_RESET);

  /*Configure GPIO pin Output Level */
  HAL_GPIO_WritePin(GPIOB, LCD_DC_Pin|LCD_RST_Pin|LCD_PWR_Pin, GPIO_PIN_RESET);

  /*Configure GPIO pin : PtPin */
  GPIO_InitStruct.Pin = KEY_Pin;
  GPIO_InitStruct.Mode = GPIO_MODE_INPUT;
  GPIO_InitStruct.Pull = GPIO_PULLUP;
  HAL_GPIO_Init(KEY_GPIO_Port, &GPIO_InitStruct);

  /*Configure GPIO pins : PC14 PC15 */
  GPIO_InitStruct.Pin = GPIO_PIN_14|GPIO_PIN_15;
  GPIO_InitStruct.Mode = GPIO_MODE_ANALOG;
  GPIO_InitStruct.Pull = GPIO_NOPULL;
  HAL_GPIO_Init(GPIOC, &GPIO_InitStruct);

  /*Configure GPIO pins : PAPin PAPin */
  GPIO_InitStruct.Pin = RED_Pin|GREEN_Pin;
  GPIO_InitStruct.Mode = GPIO_MODE_OUTPUT_PP;
  GPIO_InitStruct.Pull = GPIO_PULLUP;
  GPIO_InitStruct.Speed = GPIO_SPEED_FREQ_LOW;
  HAL_GPIO_Init(GPIOA, &GPIO_InitStruct);

  /*Configure GPIO pins : PA4 PA6 PA7 PA8 */
  GPIO_InitStruct.Pin = GPIO_PIN_4|GPIO_PIN_6|GPIO_PIN_7|GPIO_PIN_8;
  GPIO_InitStruct.Mode = GPIO_MODE_ANALOG;
  GPIO_InitStruct.Pull = GPIO_NOPULL;
  HAL_GPIO_Init(GPIOA, &GPIO_InitStruct);

  /*Configure GPIO pins : PA5 PAPin */
  GPIO_InitStruct.Pin = GPIO_PIN_5|LCD_CS_Pin;
  GPIO_InitStruct.Mode = GPIO_MODE_OUTPUT_PP;
  GPIO_InitStruct.Pull = GPIO_PULLUP;
  GPIO_InitStruct.Speed = GPIO_SPEED_FREQ_VERY_HIGH;
  HAL_GPIO_Init(GPIOA, &GPIO_InitStruct);

  /*Configure GPIO pins : PB0 PB1 PB2 PB10
                           PB12 PB13 PB14 PB15
                           PB8 PB9 */
  GPIO_InitStruct.Pin = GPIO_PIN_0|GPIO_PIN_1|GPIO_PIN_2|GPIO_PIN_10
                          |GPIO_PIN_12|GPIO_PIN_13|GPIO_PIN_14|GPIO_PIN_15
                          |GPIO_PIN_8|GPIO_PIN_9;
  GPIO_InitStruct.Mode = GPIO_MODE_ANALOG;
  GPIO_InitStruct.Pull = GPIO_NOPULL;
  HAL_GPIO_Init(GPIOB, &GPIO_InitStruct);

  /*Configure GPIO pins : PBPin PBPin PBPin */
  GPIO_InitStruct.Pin = LCD_DC_Pin|LCD_RST_Pin|LCD_PWR_Pin;
  GPIO_InitStruct.Mode = GPIO_MODE_OUTPUT_PP;
  GPIO_InitStruct.Pull = GPIO_PULLUP;
  GPIO_InitStruct.Speed = GPIO_SPEED_FREQ_VERY_HIGH;
  HAL_GPIO_Init(GPIOB, &GPIO_InitStruct);

}

/* USER CODE BEGIN 2 */

/*------------------------KEY----------------------------*/

// 按键引脚定义
#define KEY_PORT    GPIOC
#define KEY_PIN     GPIO_PIN_13

// 按键参数配置（可根据实际调试调整）
#define DEBOUNCE_MS     20      // 消抖时间(ms)
#define DOUBLE_CLICK_MS 300     // 双击最大间隔时间(ms)
#define LONG_PRESS_MS   1000    // 长按判定时间(ms)

// 按键状态枚举
typedef enum {
    KEY_STATE_IDLE,          // 空闲状态
    KEY_STATE_PRESS_DETECT,  // 检测到按下（消抖中）
    KEY_STATE_PRESSED,       // 已按下（消抖完成）
    KEY_STATE_RELEASE_DETECT,// 检测到释放（消抖中）
    KEY_STATE_WAIT_DOUBLE    // 等待双击（第一次释放后）
} KeyState;

// 按键结构体
typedef struct {
    KeyState state;
    uint32_t press_time;     // 按下时间戳
    uint32_t release_time;   // 释放时间戳
    uint8_t click_count;     // 点击计数
    uint8_t long_press_triggered; // 长按触发标志
} KeyHandleTypeDef;

static KeyHandleTypeDef key = {
    .state = KEY_STATE_IDLE,
    .long_press_triggered = 0
};

/**
 * @brief  按键扫描函数
 * @retval 0:未按下 1:单击 2:双击 3:长按
 */
uint8_t key_scan(void) {
    uint8_t result = 0;
    // 上拉模式：按下时为低电平(0)，未按下为高电平(1)
    uint8_t current_level = HAL_GPIO_ReadPin(KEY_PORT, KEY_PIN);
    uint32_t current_time = HAL_GetTick();

    switch (key.state) {
        case KEY_STATE_IDLE:
            // 检测到按键按下（低电平），进入消抖
            if (current_level == 0) {
                key.press_time = current_time;
                key.state = KEY_STATE_PRESS_DETECT;
            }
            break;

        case KEY_STATE_PRESS_DETECT:
            // 按下消抖：持续低电平超过消抖时间
            if (current_level == 0) {
                if (current_time - key.press_time >= DEBOUNCE_MS) {
                    key.state = KEY_STATE_PRESSED;
                    key.long_press_triggered = 0; // 重置长按标志
                }
            } else {
                // 未通过消抖，视为误触
                key.state = KEY_STATE_IDLE;
            }
            break;

        case KEY_STATE_PRESSED:
            // 按键已按下，判断长按
            if (current_level == 0) {
                // 超过长按时间且未触发过
                if (current_time - key.press_time >= LONG_PRESS_MS && 
                    key.long_press_triggered == 0) {
                    result = 3; // 长按
                    key.long_press_triggered = 1;
                }
            } else {
                // 按键释放，进入释放消抖
                key.release_time = current_time;
                key.state = KEY_STATE_RELEASE_DETECT;
            }
            break;

        case KEY_STATE_RELEASE_DETECT:
            // 释放消抖：持续高电平超过消抖时间
            if (current_level == 1) {
                if (current_time - key.release_time >= DEBOUNCE_MS) {
                    // 未触发长按，才计入点击计数
                    if (key.long_press_triggered == 0) {
                        key.click_count++;
                        // 第一次点击后等待双击
                        key.state = KEY_STATE_WAIT_DOUBLE;
                        key.release_time = current_time; // 更新释放时间
                    } else {
                        // 长按后释放，回到空闲
                        key.click_count = 0;
                        key.state = KEY_STATE_IDLE;
                    }
                }
            } else {
                // 未通过消抖，回到按下状态
                key.state = KEY_STATE_PRESSED;
            }
            break;

        case KEY_STATE_WAIT_DOUBLE:
            // 等待第二次点击
            if (current_level == 0) {
                // 检测到第二次按下，进入消抖
                key.press_time = current_time;
                key.state = KEY_STATE_PRESS_DETECT;
            } else if (current_time - key.release_time >= DOUBLE_CLICK_MS) {
                // 超过双击间隔，判定为单击
                if (key.click_count == 1) {
                    result = 1; // 单击
                }
                key.click_count = 0;
                key.state = KEY_STATE_IDLE;
            }
            break;
    }

    // 处理双击判定（第二次释放后）
    if (key.click_count == 2 && key.state == KEY_STATE_WAIT_DOUBLE) {
        result = 2; // 双击
        key.click_count = 0;
        key.state = KEY_STATE_IDLE;
    }

    return result;
}

/* USER CODE END 2 */
