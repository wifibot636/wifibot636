/* audio_i2s.c -- I2S2 声浪输出（v3.1 bring-up 骨架：可调正弦自检 + CDC 命令）
 *
 * 硬件（验证板飞线，见 docs\fw-i2s-bringup.md，依据 docs\audio-hardware-bom.md）：
 *   STM32F411 PB13 -> MAX98357A BCLK   (I2S2_CK, AF5)
 *              PB12 -> MAX98357A LRC   (I2S2_WS, AF5)
 *              PB15 -> MAX98357A DIN   (I2S2_SD, AF5)
 *   MAX98357A 模块 VIN=开发板 5V、GND 单点共地；GAIN 悬空=9dB（上电锁存，
 *   验证板先用 9dB 便于暴露底噪/削顶）；SD 三态决定输出声道：
 *     >1.4V 左声道 / 0.77~1.4V 右声道 / 0.16~0.77V (L+R)/2 / <0.16V 关断。
 *   验证板要 (L+R)/2：SD 经 1M/100k 分压到约 0.3V（或靠模块 1M 上拉 + 内部
 *   100k 下拉成约 0.45V）；不要直接接 3.3V（那是左声道，本固件 L/R 同值虽也能响）。
 *   喇叭跨接 OUT+/OUT-（BTL 差分），禁止任一端接 GND。改 GAIN/SD 需断电重上电。
 *
 * 码流：32kHz / 16bit 数据 / 16bit 标准帧（I2S_DATAFORMAT_16B, Philips）。
 *   一帧 = 2 声道 x 16bit = 32 BCLK。
 *
 * 时钟（PLLI2S -> I2SCLK，零误差；与 docs\audio-port-plan.md §5 实算表一致）：
 *   HSE 25MHz / PLLI2SM(25) = 1MHz VCO 输入
 *   VCO = 1MHz x PLLI2SN(256) = 256MHz      （F411 要求 PLLI2SN >= 192）
 *   I2SCLK = 256MHz / PLLI2SR(5) = 51.2MHz
 *   来源：RM0383 §6.3.2（PLLI2S 时钟树）、stm32f4xx_hal_rcc_ex.h 中
 *   RCC_PLLI2SInitTypeDef（PLLI2SM/N/R），HAL_RCCEx_PeriphCLKConfig() 配置。
 *   注意：HAL 1.8.2 的 F411 分支确实会写 PLLI2SM（stm32f4xx_hal_rcc_ex.c:2541-2590，
 *   经宏 __HAL_RCC_PLLI2S_I2SCLK_CONFIG 写整字 PLLI2SCFGR，见 rcc_ex.h:6000），
 *   但为免依赖 HAL 版本行为，下面配置后读回 PLLI2SCFGR 复核 25/256/5。
 *
 * 分频（HAL 1.8.2 stm32f4xx_hal_i2s.c:336-422，I2SPR 计算）：
 *   packetlength = 16bit 数据 -> 16；Philips 标准 -> x2 = 32
 *   tmp = (51.2MHz / 32 * 10 / 32000 + 5) / 10 = 50
 *   -> I2SDIV = 25，ODD = 0 -> 实际分频 = 2*25 = 50
 *   -> BCLK = 51.2MHz / 50 = 1,024,000Hz
 *   -> fS   = 1,024,000 / 32 = 32,000Hz（整数分频，无误差）
 *
 * DMA：DMA1 Stream4 Channel0（RM0383 请求映射：SPI2/I2S2_TX），循环模式。
 *   双缓冲：2 x 256 帧（每帧 L/R 各 1 个 int16 = 512 halfword/半缓冲，
 *   共 1024 halfword = 2KB）；半缓冲 = 256/32000 = 8ms。
 *   HT/TC 中断里重填对应半区（中断里只做整数表查表，无 printf/浮点）。
 *
 * 输出电平：正弦幅度 8192 = 0.25 FS = -12.04dBFS（峰值），
 *   数字 RMS = 8192/sqrt(2) ≈ 5793 = -15.05dBFS。
 *
 * 测试音（v3.1 日志修复版）：上电默认 1kHz 正弦；CDC 行命令
 *   `tone on` / `tone off` / `tone <20..8000>` 改频率/静音——相位累加器 + 128 点表，
 *   DMA 不停（静音时填 0），`i2s?` 打印统计，`boot?` 重打横幅。
 *   命令解析在 cli.c，本文件只提供 AudioI2S_SetTone()/LogStats()/Banner()。
 *
 * AUDIO_BRINGUP=0 时本文件只提供空实现（不占外设、不改任何时序）。
 */
#include "board_config.h"

#include <stdint.h>
#include "audio_i2s.h"
#include "audio_engine.h"
#include "usbd_cdc_if.h"

#if (AUDIO_BRINGUP != 0)

#include "main.h"
#include "stm32f4xx_hal.h"

#define AUDIO_FS_HZ            32000U     /* fS */
#define AUDIO_HALF_FRAMES      256U       /* 每个半缓冲的立体声帧数 */
#define AUDIO_HALF_HALFWORDS   (AUDIO_HALF_FRAMES * 2U)
#define AUDIO_TOTAL_HALFWORDS  (AUDIO_HALF_HALFWORDS * 2U)
#define AUDIO_SINE_POINTS      128U       /* 表长 128；1kHz 时每周期 32 样本 */
#define AUDIO_AMP_Q15          8192       /* 0.25 FS ≈ -12dBFS */
#define AUDIO_TONE_DEFAULT_HZ  1000U      /* tone on 默认频率 */
#define AUDIO_TONE_MIN_HZ      20U
#define AUDIO_TONE_MAX_HZ      8000U      /* < fS/2，留余量 */

I2S_HandleTypeDef hi2s2;
static DMA_HandleTypeDef hdma_i2s2_tx;
static int16_t s_audio_buf[AUDIO_TOTAL_HALFWORDS];
static volatile uint32_t s_audio_ht_cnt;
static volatile uint32_t s_audio_tc_cnt;
static uint8_t s_audio_started;
static uint8_t s_audio_logged;
static uint8_t s_audio_err;

/* v3.1 测试音：主循环 CLI 写、DMA 中断读；单 32 位字段读写天然原子。
 * AUDIO_ENGINE=1 时输出由声浪引擎接管，测试音状态/表不参与编译。 */
#if (AUDIO_ENGINE == 0)
static volatile uint8_t  s_tone_on = 1U;              /* 上电默认 1kHz 自检 */
static volatile uint32_t s_tone_freq = AUDIO_TONE_DEFAULT_HZ;
static volatile uint32_t s_tone_step = 0x08000000UL;  /* 1kHz = (1<<32)/32 */
static uint32_t          s_tone_phase;

/* 128 点正弦表（幅度 ±8192 = -12dBFS，索引 = phase>>25） */
static const int16_t s_sine_q15[AUDIO_SINE_POINTS] = {
         0,    402,    803,   1202,   1598,   1990,   2378,   2760,
      3135,   3503,   3862,   4212,   4551,   4880,   5197,   5501,
      5793,   6070,   6333,   6580,   6811,   7027,   7225,   7405,
      7568,   7713,   7839,   7946,   8035,   8103,   8153,   8182,
      8192,   8182,   8153,   8103,   8035,   7946,   7839,   7713,
      7568,   7405,   7225,   7027,   6811,   6580,   6333,   6070,
      5793,   5501,   5197,   4880,   4551,   4212,   3862,   3503,
      3135,   2760,   2378,   1990,   1598,   1202,    803,    402,
         0,   -402,   -803,  -1202,  -1598,  -1990,  -2378,  -2760,
     -3135,  -3503,  -3862,  -4212,  -4551,  -4880,  -5197,  -5501,
     -5793,  -6070,  -6333,  -6580,  -6811,  -7027,  -7225,  -7405,
     -7568,  -7713,  -7839,  -7946,  -8035,  -8103,  -8153,  -8182,
     -8192,  -8182,  -8153,  -8103,  -8035,  -7946,  -7839,  -7713,
     -7568,  -7405,  -7225,  -7027,  -6811,  -6580,  -6333,  -6070,
     -5793,  -5501,  -5197,  -4880,  -4551,  -4212,  -3862,  -3503,
     -3135,  -2760,  -2378,  -1990,  -1598,  -1202,   -803,   -402
};

#endif /* AUDIO_ENGINE == 0 */

/* 用整数正弦表填一段半缓冲：每帧 L/R 两声道同值；tone off 时填 0（DMA 不停）。
 * AUDIO_ENGINE=1 时改为调用声浪引擎逐样本合成（同样是 L/R 同值）。 */
static void audio_fill_half(int16_t *dst, uint32_t frames)
{
#if (AUDIO_ENGINE != 0)
    AudioEngine_Render(dst, (uint16_t)frames);
#else
    uint32_t i;
    uint32_t phase = s_tone_phase;
    uint32_t step  = s_tone_step;
    uint8_t  on    = s_tone_on;

    for (i = 0U; i < frames; i++)
    {
        int16_t v = 0;
        if (on != 0U)
        {
            v = s_sine_q15[(phase >> 25) & (AUDIO_SINE_POINTS - 1U)];
            phase += step;
        }
        dst[2U * i]      = v;   /* 左声道 */
        dst[2U * i + 1U] = v;   /* 右声道（20mm 单喇叭时两声道同相） */
    }
    s_tone_phase = phase;
#endif
}

/* PLLI2S -> I2SCLK = 51.2MHz（推导见文件头） */
static uint8_t audio_clock_config(void)
{
    RCC_PeriphCLKInitTypeDef clk = {0};

    clk.PeriphClockSelection = RCC_PERIPHCLK_I2S;
    clk.PLLI2S.PLLI2SM = 25U;    /* HSE 25MHz / 25 = 1MHz VCO 输入 */
    clk.PLLI2S.PLLI2SN = 256U;   /* VCO = 256MHz（F411 最小 192） */
    clk.PLLI2S.PLLI2SR = 5U;     /* I2SCLK = 51.2MHz */

    if (HAL_RCCEx_PeriphCLKConfig(&clk) != HAL_OK)
    {
        return 0U;
    }

    /* 读回复核（不盲信 HAL 版本行为）：PLLI2SM/N/R 必须是 25/256/5 */
    {
        uint32_t pll = RCC->PLLI2SCFGR;
        if ((((pll & RCC_PLLI2SCFGR_PLLI2SM) >> RCC_PLLI2SCFGR_PLLI2SM_Pos) != 25U) ||
            (((pll & RCC_PLLI2SCFGR_PLLI2SN) >> RCC_PLLI2SCFGR_PLLI2SN_Pos) != 256U) ||
            (((pll & RCC_PLLI2SCFGR_PLLI2SR) >> RCC_PLLI2SCFGR_PLLI2SR_Pos) != 5U))
        {
            return 0U;
        }
    }
    return 1U;
}

/* HAL 弱函数覆盖：GPIO (PB12/13/15, AF5) + DMA1_Stream4 Ch0 + NVIC */
void HAL_I2S_MspInit(I2S_HandleTypeDef *hi2s)
{
    GPIO_InitTypeDef gpio = {0};

    if (hi2s->Instance != SPI2)
    {
        return;
    }

    __HAL_RCC_GPIOB_CLK_ENABLE();
    gpio.Pin       = GPIO_PIN_12 | GPIO_PIN_13 | GPIO_PIN_15;
    gpio.Mode      = GPIO_MODE_AF_PP;
    gpio.Pull      = GPIO_NOPULL;
    gpio.Speed     = GPIO_SPEED_FREQ_VERY_HIGH;
    gpio.Alternate = GPIO_AF5_SPI2;     /* RM0383 复用表：PB12/13/15 = I2S2 */
    HAL_GPIO_Init(GPIOB, &gpio);

    __HAL_RCC_SPI2_CLK_ENABLE();
    __HAL_RCC_DMA1_CLK_ENABLE();

    hdma_i2s2_tx.Instance                 = DMA1_Stream4;      /* SPI2/I2S2_TX */
    hdma_i2s2_tx.Init.Channel             = DMA_CHANNEL_0;
    hdma_i2s2_tx.Init.Direction           = DMA_MEMORY_TO_PERIPH;
    hdma_i2s2_tx.Init.PeriphInc           = DMA_PINC_DISABLE;
    hdma_i2s2_tx.Init.MemInc              = DMA_MINC_ENABLE;
    hdma_i2s2_tx.Init.PeriphDataAlignment = DMA_PDATAALIGN_HALFWORD;
    hdma_i2s2_tx.Init.MemDataAlignment    = DMA_MDATAALIGN_HALFWORD;
    hdma_i2s2_tx.Init.Mode                = DMA_CIRCULAR;
    hdma_i2s2_tx.Init.Priority            = DMA_PRIORITY_HIGH;
    hdma_i2s2_tx.Init.FIFOMode            = DMA_FIFOMODE_DISABLE;
    hdma_i2s2_tx.Init.MemBurst            = DMA_MBURST_SINGLE;
    hdma_i2s2_tx.Init.PeriphBurst         = DMA_PBURST_SINGLE;

    if (HAL_DMA_Init(&hdma_i2s2_tx) != HAL_OK)
    {
        s_audio_err = 2U;
        return;
    }
    __HAL_LINKDMA(hi2s, hdmatx, hdma_i2s2_tx);

    HAL_NVIC_SetPriority(DMA1_Stream4_IRQn, 5U, 0U);  /* 低于 SysTick(0) */
    HAL_NVIC_EnableIRQ(DMA1_Stream4_IRQn);
}

/* DMA 半满中断：DMA1 Stream4 向量在 startup_stm32f411xe.s 中是 weak，可覆盖 */
void DMA1_Stream4_IRQHandler(void)
{
    HAL_DMA_IRQHandler(&hdma_i2s2_tx);
}

/* 前半个缓冲播完：重填前一半 */
void HAL_I2S_TxHalfCpltCallback(I2S_HandleTypeDef *hi2s)
{
    if (hi2s->Instance == SPI2)
    {
        s_audio_ht_cnt++;
        audio_fill_half(&s_audio_buf[0], AUDIO_HALF_FRAMES);
    }
}

/* 后半个缓冲播完：重填后一半 */
void HAL_I2S_TxCpltCallback(I2S_HandleTypeDef *hi2s)
{
    if (hi2s->Instance == SPI2)
    {
        s_audio_tc_cnt++;
        audio_fill_half(&s_audio_buf[AUDIO_HALF_HALFWORDS], AUDIO_HALF_FRAMES);
    }
}

void AudioI2S_Init(void)
{
    if (s_audio_started != 0U)
    {
        return;
    }
    if (audio_clock_config() == 0U)
    {
        s_audio_err = 1U;
        return;
    }

    hi2s2.Instance                 = SPI2;
    hi2s2.Init.Mode                = I2S_MODE_MASTER_TX;
    hi2s2.Init.Standard            = I2S_STANDARD_PHILIPS;
    hi2s2.Init.DataFormat          = I2S_DATAFORMAT_16B;
    hi2s2.Init.MCLKOutput          = I2S_MCLKOUTPUT_DISABLE;
    hi2s2.Init.AudioFreq           = AUDIO_FS_HZ;
    hi2s2.Init.CPOL                = I2S_CPOL_LOW;
    hi2s2.Init.ClockSource         = I2S_CLOCK_PLL;
    hi2s2.Init.FullDuplexMode      = I2S_FULLDUPLEXMODE_DISABLE;

    if (HAL_I2S_Init(&hi2s2) != HAL_OK)
    {
        s_audio_err = 3U;
        return;
    }
    if (s_audio_err != 0U)      /* MspInit 里 DMA 初始化失败 */
    {
        return;
    }

#if (AUDIO_ENGINE != 0)
    /* 声浪引擎：初始化系数/状态/DWT（宏关时为空实现，不进来） */
    AudioEngine_Init(AUDIO_FS_HZ);
#endif

    audio_fill_half(&s_audio_buf[0], AUDIO_HALF_FRAMES);
    audio_fill_half(&s_audio_buf[AUDIO_HALF_HALFWORDS], AUDIO_HALF_FRAMES);

    if (HAL_I2S_Transmit_DMA(&hi2s2, (uint16_t *)s_audio_buf,
                             AUDIO_TOTAL_HALFWORDS) != HAL_OK)
    {
        s_audio_err = 4U;
        return;
    }
    s_audio_started = 1U;
}

/* 打印 [I2S] start/bclk 横幅（LogStart 的一次性由 LogStart 控制） */
void AudioI2S_Banner(void)
{
    if (s_audio_started != 0U)
    {
        usb_printf("[I2S] start fs=32000\r\n");
        usb_printf("[I2S] bclk=1024000 16bit dma=2x256f ht=%lu tc=%lu\r\n",
                   (unsigned long)s_audio_ht_cnt, (unsigned long)s_audio_tc_cnt);
#if (AUDIO_ENGINE != 0)
        usb_printf("[I2S] engine=1 biquads=7\r\n");
#endif
    }
    else
    {
        usb_printf("[I2S] not started err=%u\r\n", (unsigned)s_audio_err);
    }
}

void AudioI2S_LogStart(void)
{
    if (s_audio_logged != 0U)
    {
        return;
    }
    s_audio_logged = 1U;
    AudioI2S_Banner();
}

/* tone on/off/<freq>：主循环 CLI 调用；DMA 继续跑，只改填充内容。
 * AUDIO_ENGINE=1 时输出由声浪引擎接管，tone 命令停用（保留提示）。 */
uint8_t AudioI2S_SetTone(uint8_t on, uint32_t freq_hz)
{
#if (AUDIO_ENGINE != 0)
    (void)on;
    (void)freq_hz;
    usb_printf("[I2S] engine mode: tone disabled\r\n");
    return 0U;
#else
    uint32_t step;

    if (s_audio_started == 0U)
    {
        return 0U;
    }
    if ((on == 0U) || (freq_hz == 0U))
    {
        s_tone_on = 0U;
        return 1U;
    }
    if (freq_hz < AUDIO_TONE_MIN_HZ)
    {
        freq_hz = AUDIO_TONE_MIN_HZ;
    }
    if (freq_hz > AUDIO_TONE_MAX_HZ)
    {
        freq_hz = AUDIO_TONE_MAX_HZ;
    }
    step = (uint32_t)(((uint64_t)freq_hz << 32) / (uint64_t)AUDIO_FS_HZ);
    s_tone_freq = freq_hz;
    s_tone_step = step;
    s_tone_on   = 1U;      /* 最后打开，避免 ISR 看到新步长/旧开关的半状态 */
    return 1U;
#endif
}

void AudioI2S_LogStats(void)
{
    usb_printf("[I2S] stats started=%d fs=%lu bclk=%lu ht=%lu tc=%lu\r\n",
               (int)((s_audio_started != 0U) ? 1 : 0),
               (unsigned long)AUDIO_FS_HZ,
               (unsigned long)1024000UL,
               (unsigned long)s_audio_ht_cnt,
               (unsigned long)s_audio_tc_cnt);
}

uint8_t AudioI2S_IsRunning(void)
{
    return (s_audio_started != 0U) ? 1U : 0U;
}

#else /* AUDIO_BRINGUP == 0：默认关，空实现 */

void AudioI2S_Init(void)
{
}

void AudioI2S_LogStart(void)
{
}

uint8_t AudioI2S_IsRunning(void)
{
    return 0U;
}

uint8_t AudioI2S_SetTone(uint8_t on, uint32_t freq_hz)
{
    (void)on;
    (void)freq_hz;
    usb_printf("[I2S] audio not built (AUDIO_BRINGUP=0)\r\n");
    return 0U;
}

void AudioI2S_LogStats(void)
{
    usb_printf("[I2S] audio not built (AUDIO_BRINGUP=0)\r\n");
}

void AudioI2S_Banner(void)
{
}

#endif /* AUDIO_BRINGUP */
