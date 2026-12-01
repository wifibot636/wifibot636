/* USER CODE BEGIN Header */
/**
  ******************************************************************************
  * @file    i2c_bridge.c
  * @brief   I2C 测试桥接实现
  *          注：本工程 HAL 库较老（无 Sequential/Mem 系列 API），
  *          寄存器读采用「发地址(STOP) + 重新START读」方式，
  *          兼容绝大多数 EEPROM/传感器；个别严格要求 restart 的芯片需另写寄存器级实现。
  ******************************************************************************
  */
/* USER CODE END Header */

/* Includes ------------------------------------------------------------------*/
#include <string.h>
#include "i2c_bridge.h"
#include "i2c.h"

/* 私有缓冲：寄存器读时先发寄存器地址 */
static uint8_t s_reg_buf[I2C_BRIDGE_MAX_REG_LEN];

/**
  * @brief 把 HAL 状态/错误转换为桥接状态
  *         TIMEOUT/BERR 时复位 I2C 外设清除 BUSY 标志，避免后续命令永久卡死
  *         （仅复位外设寄存器，不触碰 GPIO，不产生推挽对拉毛刺）
  */
static I2C_Bridge_Status map_hal_status(HAL_StatusTypeDef hal_st)
{
  uint32_t err;
  if (hal_st == HAL_OK)
  {
    return I2C_BRIDGE_OK;
  }

  err = HAL_I2C_GetError(&hi2c1);
  if (err & HAL_I2C_ERROR_AF)
  {
    return I2C_BRIDGE_NACK;         /* 从机无响应 */
  }
  if (err & (HAL_I2C_ERROR_TIMEOUT | HAL_I2C_ERROR_BERR))
  {
    /* 外设级恢复：复位后重新初始化，清 BUSY，保证后续命令可继续 */
    HAL_I2C_DeInit(&hi2c1);
    HAL_I2C_Init(&hi2c1);
    return I2C_BRIDGE_TIMEOUT;
  }
  return I2C_BRIDGE_TIMEOUT;
}

/**
  * @brief 简易微秒延时（96MHz 主频下粗略延时）
  */
static void i2c_delay_us(uint32_t us)
{
  volatile uint32_t cnt = us * 12;
  while (cnt--)
  {
    __NOP();
  }
}

/* ---------------- 软件 I2C（bit-bang）扫描支持 ---------------- */
/* 扫描期间 PB8=SCL、PB9=SDA 切为 GPIO 开漏输出，软件逐位驱动。
   优点：不依赖硬件 I2C 外设的 BUSY/STOP 状态机，从机时钟拉伸时
   通过"读回 SCL 电平"检测并超时跳过，不会死锁、不产生推挽对拉毛刺。 */

#define SW_I2C_HALF_PERIOD_US  5     /* 半周期，约 100kHz */
#define SW_I2C_STRETCH_TIMEOUT 1000  /* 时钟拉伸等待上限 us */

static void sw_scl_hi(void) { HAL_GPIO_WritePin(GPIOB, GPIO_PIN_8, GPIO_PIN_SET); }
static void sw_scl_lo(void) { HAL_GPIO_WritePin(GPIOB, GPIO_PIN_8, GPIO_PIN_RESET); }
static void sw_sda_hi(void) { HAL_GPIO_WritePin(GPIOB, GPIO_PIN_9, GPIO_PIN_SET); }
static void sw_sda_lo(void) { HAL_GPIO_WritePin(GPIOB, GPIO_PIN_9, GPIO_PIN_RESET); }

/**
  * @brief  SCL 置高并等待其真正变高（应对从机时钟拉伸拉低 SCL）
  * @retval 1=成功 0=超时（从机死锁拉低 SCL）
  */
static uint8_t sw_scl_hi_wait(void)
{
  uint32_t t = 0;
  sw_scl_hi();
  while (HAL_GPIO_ReadPin(GPIOB, GPIO_PIN_8) == GPIO_PIN_RESET)
  {
    if (++t > SW_I2C_STRETCH_TIMEOUT)
    {
      return 0;
    }
    i2c_delay_us(1);
  }
  return 1;
}

/**
  * @brief  软件发送 1 字节（MSB 在前）
  * @retval 1=成功 0=时钟拉伸超时
  */
static uint8_t sw_i2c_send_byte(uint8_t byte)
{
  uint8_t i;
  for (i = 0; i < 8; i++)
  {
    if (byte & 0x80)
    {
      sw_sda_hi();
    }
    else
    {
      sw_sda_lo();
    }
    byte <<= 1;
    i2c_delay_us(SW_I2C_HALF_PERIOD_US);
    if (!sw_scl_hi_wait())
    {
      return 0;
    }
    i2c_delay_us(SW_I2C_HALF_PERIOD_US);
    sw_scl_lo();
  }
  return 1;
}

/**
  * @brief  软件读取 ACK 位（第 9 个时钟）
  * @retval 1=从机 ACK（SDA 被拉低） 0=NACK 或超时
  */
static uint8_t sw_i2c_get_ack(void)
{
  uint8_t ack;
  sw_sda_hi();   /* 释放 SDA，交给从机 */
  i2c_delay_us(SW_I2C_HALF_PERIOD_US);
  if (!sw_scl_hi_wait())
  {
    return 0;
  }
  i2c_delay_us(SW_I2C_HALF_PERIOD_US);
  ack = (HAL_GPIO_ReadPin(GPIOB, GPIO_PIN_9) == GPIO_PIN_RESET) ? 1U : 0U;
  sw_scl_lo();
  return ack;
}

/**
  * @brief  I2C 总线扫描（GPIO 软件 I2C 实现）
  *         扫描范围 0x08~0x77：跳过 0x00 广播地址、0x01~0x07 保留地址
  *         （保留地址可能触发从机异常响应导致总线死锁）、0x78~0x7F 保留/10位地址区。
  *         全程开漏驱动，时钟拉伸超时即跳过该地址，绝不阻塞、不产生毛刺。
  */
I2C_Bridge_Status I2C_Bridge_Scan(uint8_t *found, uint8_t max_n, uint8_t *count)
{
  GPIO_InitTypeDef gpio = {0};
  uint8_t addr;
  uint8_t n = 0;

  if ((found == NULL) || (count == NULL) || (max_n == 0))
  {
    return I2C_BRIDGE_PARAM_ERR;
  }

  /* 1. PB8/PB9 切为 GPIO 开漏输出（带内部上拉兜底，外部上拉优先） */
  __HAL_RCC_GPIOB_CLK_ENABLE();
  gpio.Pin = GPIO_PIN_8 | GPIO_PIN_9;
  gpio.Mode = GPIO_MODE_OUTPUT_OD;
  gpio.Pull = GPIO_PULLUP;
  gpio.Speed = GPIO_SPEED_FREQ_VERY_HIGH;
  HAL_GPIO_Init(GPIOB, &gpio);

  /* 总线空闲态 */
  sw_sda_hi();
  sw_scl_hi();
  i2c_delay_us(10);

  for (addr = 0x08; addr <= 0x77; addr++)
  {
    /* START 条件：SCL 高时 SDA 拉低 */
    sw_sda_lo();
    i2c_delay_us(SW_I2C_HALF_PERIOD_US);
    sw_scl_lo();
    i2c_delay_us(SW_I2C_HALF_PERIOD_US);

    /* 发送器件地址（写方向）并检测 ACK */
    if (sw_i2c_send_byte((uint8_t)(addr << 1)) && sw_i2c_get_ack())
    {
      if (n < max_n)
      {
        found[n++] = addr;
      }
      else
      {
        /* 已收集满，发 STOP 后结束 */
        sw_sda_lo();
        i2c_delay_us(SW_I2C_HALF_PERIOD_US);
        sw_scl_hi();
        i2c_delay_us(SW_I2C_HALF_PERIOD_US);
        sw_sda_hi();
        i2c_delay_us(SW_I2C_HALF_PERIOD_US);
        break;
      }
    }

    /* STOP 条件：SCL 高时 SDA 拉高 */
    sw_sda_lo();
    i2c_delay_us(SW_I2C_HALF_PERIOD_US);
    sw_scl_hi();
    i2c_delay_us(SW_I2C_HALF_PERIOD_US);
    sw_sda_hi();
    i2c_delay_us(SW_I2C_HALF_PERIOD_US);
  }

  /* 2. 恢复 I2C1 外设的 AF 开漏引脚配置（供后续硬件读写使用） */
  gpio.Pin = GPIO_PIN_8 | GPIO_PIN_9;
  gpio.Mode = GPIO_MODE_AF_OD;
  gpio.Pull = GPIO_NOPULL;
  gpio.Speed = GPIO_SPEED_FREQ_VERY_HIGH;
  gpio.Alternate = GPIO_AF4_I2C1;
  HAL_GPIO_Init(GPIOB, &gpio);

  *count = n;
  return I2C_BRIDGE_OK;
}

/**
  * @brief  寄存器写：器件地址 + 寄存器地址(自定义长度) + 数据，一次事务
  */
I2C_Bridge_Status I2C_Bridge_RegWrite(uint8_t dev_addr, const uint8_t *reg,
                                      uint8_t reg_len, const uint8_t *data, uint16_t len)
{
  HAL_StatusTypeDef hal_st;
  uint8_t buf[I2C_BRIDGE_MAX_REG_LEN + I2C_BRIDGE_MAX_DATA_LEN];
  uint16_t i;

  if ((reg == NULL) || (data == NULL) ||
      (reg_len < 1) || (reg_len > I2C_BRIDGE_MAX_REG_LEN) ||
      (len < 1) || (len > I2C_BRIDGE_MAX_DATA_LEN))
  {
    return I2C_BRIDGE_PARAM_ERR;
  }

  /* 拼接：寄存器地址 + 数据 */
  for (i = 0; i < reg_len; i++)
  {
    buf[i] = reg[i];
  }
  for (i = 0; i < len; i++)
  {
    buf[reg_len + i] = data[i];
  }

  hal_st = HAL_I2C_Master_Transmit(&hi2c1, (uint16_t)(dev_addr << 1),
                                   buf, (uint16_t)(reg_len + len), 100);
  return map_hal_status(hal_st);
}

/**
  * @brief  寄存器读：发寄存器地址(STOP)，再重新 START 读数据
  */
I2C_Bridge_Status I2C_Bridge_RegRead(uint8_t dev_addr, const uint8_t *reg,
                                     uint8_t reg_len, uint8_t *data, uint16_t len)
{
  HAL_StatusTypeDef hal_st;

  if ((reg == NULL) || (data == NULL) ||
      (reg_len < 1) || (reg_len > I2C_BRIDGE_MAX_REG_LEN) ||
      (len < 1) || (len > I2C_BRIDGE_MAX_DATA_LEN))
  {
    return I2C_BRIDGE_PARAM_ERR;
  }

  /* 1) 发送寄存器地址（写方向，HAL 自动以 STOP 结束） */
  memcpy(s_reg_buf, reg, reg_len);
  hal_st = HAL_I2C_Master_Transmit(&hi2c1, (uint16_t)(dev_addr << 1),
                                   s_reg_buf, reg_len, 100);
  if (hal_st != HAL_OK)
  {
    return map_hal_status(hal_st);
  }

  /* 2) 重新 START 读数据 */
  hal_st = HAL_I2C_Master_Receive(&hi2c1, (uint16_t)(dev_addr << 1),
                                  data, len, 100);
  return map_hal_status(hal_st);
}

/**
  * @brief  原始写：器件地址 + 数据
  */
I2C_Bridge_Status I2C_Bridge_RawWrite(uint8_t dev_addr, const uint8_t *data, uint16_t len)
{
  HAL_StatusTypeDef hal_st;

  if ((data == NULL) || (len < 1) || (len > I2C_BRIDGE_MAX_DATA_LEN))
  {
    return I2C_BRIDGE_PARAM_ERR;
  }

  hal_st = HAL_I2C_Master_Transmit(&hi2c1, (uint16_t)(dev_addr << 1),
                                   (uint8_t *)data, len, 100);
  return map_hal_status(hal_st);
}

/**
  * @brief  原始读：只发器件地址+读位，读回数据
  */
I2C_Bridge_Status I2C_Bridge_RawRead(uint8_t dev_addr, uint8_t *data, uint16_t len)
{
  HAL_StatusTypeDef hal_st;

  if ((data == NULL) || (len < 1) || (len > I2C_BRIDGE_MAX_DATA_LEN))
  {
    return I2C_BRIDGE_PARAM_ERR;
  }

  hal_st = HAL_I2C_Master_Receive(&hi2c1, (uint16_t)(dev_addr << 1),
                                  data, len, 100);
  return map_hal_status(hal_st);
}
