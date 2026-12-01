/* encoder.c -- EC11 旋转编码器
 *
 * 接线（编码器模块丝印 GND VCC SCL SDA A B PUSH）：
 *   A   -> PA6 (TIM3_CH1)
 *   B   -> PA7 (TIM3_CH2)
 *   PUSH-> PB0 (按键，按下接地)
 *   C   -> GND（编码器公共端）
 *   VCC -> 3.3V
 *   SCL/SDA（板上 OLED）不接
 *
 * 思路：TIM3 编码器模式（TI1/TI2 四倍频）硬件计数，软件每 40ms 读一次差值，
 *       累计够 4 个计数算一格（EC11 常见一格 = 4 计数），不会丢脉冲。
 */
#include "encoder.h"
#include "main.h"

TIM_HandleTypeDef htim3;

static int16_t  s_last_cnt;
static int16_t  s_acc;
static uint32_t s_lock_until;  /* 输出一格后的锁定时间 */
static uint32_t s_last_move;   /* 最近一次有脉冲的时刻 */
static uint8_t  s_btn_raw = 1U;      /* 1 = 释放；0 = 按下 */
static uint8_t  s_btn_stable = 1U;
static uint32_t s_btn_t;

void Encoder_Init(void)
{
    GPIO_InitTypeDef       gpio = {0};
    TIM_Encoder_InitTypeDef enc = {0};

    __HAL_RCC_GPIOA_CLK_ENABLE();
    __HAL_RCC_GPIOB_CLK_ENABLE();
    __HAL_RCC_TIM3_CLK_ENABLE();

    /* PA6/PA7 = TIM3_CH1/CH2，上拉（编码器是开关对地） */
    gpio.Pin       = GPIO_PIN_6 | GPIO_PIN_7;
    gpio.Mode      = GPIO_MODE_AF_PP;
    gpio.Pull      = GPIO_PULLUP;
    gpio.Speed     = GPIO_SPEED_FREQ_VERY_HIGH;
    gpio.Alternate = GPIO_AF2_TIM3;
    HAL_GPIO_Init(GPIOA, &gpio);

    /* PB0 = PUSH，输入上拉 */
    gpio.Pin   = GPIO_PIN_0;
    gpio.Mode  = GPIO_MODE_INPUT;
    gpio.Pull  = GPIO_PULLUP;
    gpio.Speed = GPIO_SPEED_FREQ_LOW;
    HAL_GPIO_Init(GPIOB, &gpio);

    /* TIM3 编码器模式：TI1+TI2 四倍频 */
    htim3.Instance               = TIM3;
    htim3.Init.Prescaler         = 0;
    htim3.Init.CounterMode       = TIM_COUNTERMODE_UP;
    htim3.Init.Period            = 0xFFFFU;
    htim3.Init.ClockDivision     = TIM_CLOCKDIVISION_DIV1;
    htim3.Init.AutoReloadPreload = TIM_AUTORELOAD_PRELOAD_DISABLE;

    enc.EncoderMode  = TIM_ENCODERMODE_TI12;
    enc.IC1Polarity  = TIM_ICPOLARITY_RISING;
    enc.IC1Selection = TIM_ICSELECTION_DIRECTTI;
    enc.IC1Prescaler = TIM_ICPSC_DIV1;
    enc.IC1Filter    = 15U;
    enc.IC2Polarity  = TIM_ICPOLARITY_RISING;
    enc.IC2Selection = TIM_ICSELECTION_DIRECTTI;
    enc.IC2Prescaler = TIM_ICPSC_DIV1;
    enc.IC2Filter    = 15U;

    if (HAL_TIM_Encoder_Init(&htim3, &enc) != HAL_OK) {
        Error_Handler();
    }
    HAL_TIM_Encoder_Start(&htim3, TIM_CHANNEL_ALL);

    s_last_cnt = (int16_t)__HAL_TIM_GET_COUNTER(&htim3);
    s_btn_t    = HAL_GetTick();
    s_last_move = HAL_GetTick();
}

int8_t Encoder_ReadStep(void)
{
    int16_t  cur  = (int16_t)__HAL_TIM_GET_COUNTER(&htim3);
    int16_t  d    = (int16_t)(cur - s_last_cnt);
    int8_t   step = 0;
    uint32_t now  = HAL_GetTick();

    if (d != 0) {
        s_last_cnt = cur;
        /* 单次毛刺（计数跳太多）直接丢弃 */
        if (d > 24 || d < -24) {
            s_acc = 0;
            return 0;
        }
        s_last_move = now;
    } else {
        /* 长时间没有脉动：丢掉残余计数，避免低频噪声慢慢累加出假的一格 */
        if ((uint32_t)(now - s_last_move) > 250U) {
            s_acc = 0;
        }
        return 0;
    }

    /* 输出一格后 200ms 内忽略剩余抖动，避免一次旋转被算成多格 */
    if ((int32_t)(now - s_lock_until) < 0) {
        s_acc = 0;
        return 0;
    }

    /* 累计，够一格（4 计数）输出一步；一次最多一步，避免挡位乱跳 */
    s_acc = (int16_t)(s_acc + d);
    if (s_acc >= 4) {
        s_acc = 0;
        s_lock_until = HAL_GetTick() + 200U;
        step = 1;
    } else if (s_acc <= -4) {
        s_acc = 0;
        s_lock_until = HAL_GetTick() + 200U;
        step = -1;
    }
    return step;
}

void Encoder_Update(void)
{
    uint8_t  raw = (HAL_GPIO_ReadPin(GPIOB, GPIO_PIN_0) == GPIO_PIN_RESET) ? 0U : 1U;
    uint32_t now = HAL_GetTick();

    if (raw != s_btn_raw) {
        s_btn_raw = raw;
        s_btn_t   = now;
    } else if (((now - s_btn_t) >= 20U) && (s_btn_stable != raw)) {
        s_btn_stable = raw;
    }
}

uint8_t Encoder_ButtonDown(void)
{
    return (uint8_t)((s_btn_stable == 0U) ? 1U : 0U);
}
