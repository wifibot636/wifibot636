/* hall_throttle.c -- 霍尔扳机预留初始化桩（后续升级，默认关）
 *
 * BOARD_HALL_THROTTLE=0（board_config.h 默认）：整段 ADC 代码不编译，
 * 只提供空实现符号（VAL/FORMAL 现有构建零影响、零尺寸增量）。
 *
 * BOARD_HALL_THROTTLE=1（后续升级）：PA4=ADC1_IN4 / PA5=ADC1_IN5，
 * ADC1 单次软件触发、12bit、采样 84 周期；PA4/PA5 在 gpio.c 里原本是
 * Analog 模式，这里显式再配一次，避免依赖初始化顺序。
 * 注意：F411 的 ADC1 在 APB2(96MHz)/4 = 24MHz ≤ 36MHz 上限。
 */
#include "board_config.h"

#if (BOARD_HALL_THROTTLE != 0)

#include "main.h"
#include "hall_throttle.h"

/* ---- 引脚/通道（docs\pinmap.md v0.2 预留：PA4/PA5） ---- */
#define HALL_ADC              ADC1
#define HALL_GPIO_PORT        GPIOA
#define HALL_PIN_1            GPIO_PIN_4
#define HALL_PIN_2            GPIO_PIN_5
#define HALL_CH_1             ADC_CHANNEL_4
#define HALL_CH_2             ADC_CHANNEL_5

/* ---- 标定区间（raw 0..4095）：上板后按实际行程改 ---- */
#define HALL_RAW_MIN          400U
#define HALL_RAW_MAX          3600U

static ADC_HandleTypeDef s_hall_adc;

uint8_t HallThrottle_Init(void)
{
    GPIO_InitTypeDef gpio = {0};

    __HAL_RCC_GPIOA_CLK_ENABLE();
    __HAL_RCC_ADC1_CLK_ENABLE();

    gpio.Pin  = HALL_PIN_1 | HALL_PIN_2;
    gpio.Mode = GPIO_MODE_ANALOG;
    gpio.Pull = GPIO_NOPULL;
    HAL_GPIO_Init(HALL_GPIO_PORT, &gpio);

    s_hall_adc.Instance = HALL_ADC;
    s_hall_adc.Init.ClockPrescaler        = ADC_CLOCK_SYNC_PCLK_DIV4; /* 96/4=24MHz */
    s_hall_adc.Init.Resolution            = ADC_RESOLUTION_12B;
    s_hall_adc.Init.ScanConvMode          = DISABLE;
    s_hall_adc.Init.ContinuousConvMode    = DISABLE;
    s_hall_adc.Init.DiscontinuousConvMode = DISABLE;
    s_hall_adc.Init.NbrOfDiscConversion   = 0U;
    s_hall_adc.Init.ExternalTrigConvEdge  = ADC_EXTERNALTRIGCONVEDGE_NONE;
    s_hall_adc.Init.ExternalTrigConv      = ADC_SOFTWARE_START;
    s_hall_adc.Init.DataAlign             = ADC_DATAALIGN_RIGHT;
    s_hall_adc.Init.NbrOfConversion       = 1U;
    s_hall_adc.Init.DMAContinuousRequests = DISABLE;
    s_hall_adc.Init.EOCSelection          = ADC_EOC_SINGLE_CONV;

    if (HAL_ADC_Init(&s_hall_adc) != HAL_OK)
    {
        return 1U;
    }
    if (HAL_ADCEx_Calibration_Start(&s_hall_adc) != HAL_OK)
    {
        return 2U;
    }
    return 0U;
}

uint16_t HallThrottle_ReadRaw(uint8_t ch)
{
    ADC_ChannelConfTypeDef cfg = {0};
    uint16_t value = 0U;

    cfg.Channel      = (ch == 0U) ? HALL_CH_1 : HALL_CH_2;
    cfg.Rank         = 1U;
    cfg.SamplingTime = ADC_SAMPLETIME_84CYCLES;

    if (HAL_ADC_ConfigChannel(&s_hall_adc, &cfg) != HAL_OK)
    {
        return 0U;
    }
    if (HAL_ADC_Start(&s_hall_adc) != HAL_OK)
    {
        return 0U;
    }
    if (HAL_ADC_PollForConversion(&s_hall_adc, 2U) == HAL_OK)
    {
        value = (uint16_t)HAL_ADC_GetValue(&s_hall_adc);
    }
    (void)HAL_ADC_Stop(&s_hall_adc);
    return value;
}

uint8_t HallThrottle_GetPercent(uint8_t ch)
{
    uint16_t raw = HallThrottle_ReadRaw(ch);

    if (raw <= HALL_RAW_MIN) { return 0U; }
    if (raw >= HALL_RAW_MAX) { return 100U; }
    return (uint8_t)(((uint32_t)(raw - HALL_RAW_MIN) * 100U) / (HALL_RAW_MAX - HALL_RAW_MIN));
}

#else /* BOARD_HALL_THROTTLE == 0：默认关，空实现 */

#include "hall_throttle.h"

uint8_t HallThrottle_Init(void)              { return 0U; }
uint16_t HallThrottle_ReadRaw(uint8_t ch)    { (void)ch; return 0U; }
uint8_t HallThrottle_GetPercent(uint8_t ch)  { (void)ch; return 0U; }

#endif /* BOARD_HALL_THROTTLE != 0 */
