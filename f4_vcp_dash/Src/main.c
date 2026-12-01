/* USER CODE BEGIN Header */
/**
  ******************************************************************************
  * @file           : main.c
  * @brief          : 1.47" LCD 汽车仪表盘 + USB CDC 日志
  *                    基线 = KIT SDK Virtual_Port_Com（USB CDC 确认可用）
  *                         + KIT SDK LCD_1.47inch（屏幕确认可点）
  ******************************************************************************
  */
/* USER CODE END Header */

/* Includes ------------------------------------------------------------------*/
#include "main.h"
#include "gpio.h"
#include "spi.h"
#include "usb_device.h"
#include "usbd_cdc_if.h"
#include "lcd.h"
#include "dashboard.h"
#include "board_config.h"
#include "dfu.h"
#include "audio_i2s.h"
#include "audio_engine.h"
#include "cli.h"
#include "hall_throttle.h"
#ifdef RACE_DEMO
#include "race_demo.h"
#endif

/* usb_device.c 里的全局实例（CubeMX 的 usb_device.h 未声明） */
extern USBD_HandleTypeDef hUsbDeviceFS;

/* Private define ------------------------------------------------------------*/

/* Private function prototypes -----------------------------------------------*/
void SystemClock_Config(void);

/* Private user code ---------------------------------------------------------*/
/* USER CODE BEGIN 0 */
static uint16_t line_buffer[320];

lcd_io lcd_io_desc = {
    .spi = &hspi3,
    .rst = {LCD_RST_GPIO_Port, LCD_RST_Pin, 0},
    .bl  = {LCD_PWR_GPIO_Port, LCD_PWR_Pin, 0},
    .cs  = {LCD_CS_GPIO_Port, LCD_CS_Pin, 0},
    .dc  = {LCD_DC_GPIO_Port, LCD_DC_Pin, 0},
    .te  = {0, 0, 0}
};

lcd lcd_desc = {
    .io = &lcd_io_desc,
    .line_buffer = line_buffer,
};

/* USER CODE END 0 */

/**
  * @brief  The application entry point.
  * @retval int
  */
int main(void)
{
    uint8_t  usb_ready = 0;

    HAL_Init();
    SystemClock_Config();

    MX_GPIO_Init();
    MX_SPI3_Init();

    /* 先把屏幕点亮：即使 USB 出问题也能看到仪表盘 */
    lcd_init_dev(&lcd_desc, LCD_1_47_INCH, LCD_ROTATE_90);
#ifdef RACE_DEMO
    Race_Init(&lcd_desc);          /* task-18：赛车 demo 替代仪表盘（RACE=on 构建） */
#else
    Dashboard_Init(&lcd_desc);
#endif

    /* USB CDC 虚拟串口，日志走 usb_printf() */
    MX_USB_DEVICE_Init();

    /* CDC 行命令解析（tone / i2s? / boot? / DFU），只清接收状态 */
    Cli_Init();

#if (BOARD_HALL_THROTTLE != 0)
    /* 预留：PA4/PA5 双霍尔扳机 ADC（默认关，空实现不影响时序） */
    (void)HallThrottle_Init();
#endif

    /* v3.1 声浪 bring-up：AUDIO_BRINGUP=0 时为空实现（不改时序）；
     * =1 时启动 I2S2 + DMA 输出 1kHz 正弦，DMA 中断里重填，主循环无感 */
    AudioI2S_Init();

    while (1)
    {
#ifdef RACE_DEMO
        Race_Loop();               /* 赛车 demo：输入轮询 + 30fps 横带渲染 */
#else
        Dashboard_Tick();
#endif
#if (AUDIO_ENGINE != 0)
        AudioEngine_Poll();  /* 8ms 限速：车辆快照 + 声浪事件派发（引擎关时不调用） */
#endif
        Cli_Tick();        /* CDC 行命令：tone / i2s? / boot? / DFU（设 pending） */
        DFU_Tick();        /* 有 pending 时在主循环里跳系统 bootloader */

        if ((usb_ready == 0U) && (hUsbDeviceFS.dev_state == USBD_STATE_CONFIGURED)) {
            usb_ready = 1U;
            usb_printf("\r\n[USB] CDC configured, log start\r\n");
            usb_printf("[SYS] board=%s keymap=%s build=v3.2\r\n", BOARD_NAME, BOARD_KEYMAP_NAME);
#ifdef RACE_DEMO
            usb_printf("[SYS] race demo v2d (RACE_DEMO) spi presc=%d keymap=%s\r\n",
                       (int)RACE_SPI_PRESC, BOARD_KEYMAP_NAME);
#endif
#if (AUDIO_ENGINE != 0)
            usb_printf("[SYS] audio engine v3.2 (AUDIO_ENGINE=1)\r\n");
#endif
            AudioI2S_LogStart();   /* [I2S] start fs=32000（宏关时无输出） */
        }
    }
}

/**
  * @brief System Clock Configuration: HSE 25MHz -> SYSCLK 96MHz / USB 48MHz
  * @retval None
  */
void SystemClock_Config(void)
{
  RCC_OscInitTypeDef RCC_OscInitStruct = {0};
  RCC_ClkInitTypeDef RCC_ClkInitStruct = {0};

  __HAL_RCC_PWR_CLK_ENABLE();
  __HAL_PWR_VOLTAGESCALING_CONFIG(PWR_REGULATOR_VOLTAGE_SCALE1);

  RCC_OscInitStruct.OscillatorType = RCC_OSCILLATORTYPE_HSE;
  RCC_OscInitStruct.HSEState = RCC_HSE_ON;
  RCC_OscInitStruct.PLL.PLLState = RCC_PLL_ON;
  RCC_OscInitStruct.PLL.PLLSource = RCC_PLLSOURCE_HSE;
  RCC_OscInitStruct.PLL.PLLM = 25;      /* 25MHz / 25 = 1MHz VCO 输入 */
  RCC_OscInitStruct.PLL.PLLN = 192;     /* x192 = 192MHz VCO */
  RCC_OscInitStruct.PLL.PLLP = RCC_PLLP_DIV2;  /* SYSCLK = 96MHz */
  RCC_OscInitStruct.PLL.PLLQ = 4;       /* USB 48MHz */
  if (HAL_RCC_OscConfig(&RCC_OscInitStruct) != HAL_OK)
  {
    Error_Handler();
  }

  RCC_ClkInitStruct.ClockType = RCC_CLOCKTYPE_HCLK|RCC_CLOCKTYPE_SYSCLK
                              |RCC_CLOCKTYPE_PCLK1|RCC_CLOCKTYPE_PCLK2;
  RCC_ClkInitStruct.SYSCLKSource = RCC_SYSCLKSOURCE_PLLCLK;
  RCC_ClkInitStruct.AHBCLKDivider = RCC_SYSCLK_DIV1;
  RCC_ClkInitStruct.APB1CLKDivider = RCC_HCLK_DIV2;
  RCC_ClkInitStruct.APB2CLKDivider = RCC_HCLK_DIV1;

  if (HAL_RCC_ClockConfig(&RCC_ClkInitStruct, FLASH_LATENCY_3) != HAL_OK)
  {
    Error_Handler();
  }
}

/**
  * @brief  This function is executed in case of error occurrence.
  * @retval None
  */
void Error_Handler(void)
{
  __disable_irq();
  while (1)
  {
  }
}

#ifdef  USE_FULL_ASSERT
/**
  * @brief  Reports the name of the source file and the source line number
  *         where the assert_param error has occurred.
  * @param  file: pointer to the source file name
  * @param  line: assert_param error line source number
  * @retval None
  */
void assert_failed(uint8_t *file, uint32_t line)
{
  (void)file;
  (void)line;
}
#endif /* USE_FULL_ASSERT */
