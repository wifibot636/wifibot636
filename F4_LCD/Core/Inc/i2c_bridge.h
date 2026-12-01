/* USER CODE BEGIN Header */
/**
  ******************************************************************************
  * @file    i2c_bridge.h
  * @brief   I2C 测试桥接：器件扫描 + 任意长度寄存器地址读写
  *          供 USB 虚拟串口协议层调用
  ******************************************************************************
  */
/* USER CODE END Header */

#ifndef __I2C_BRIDGE_H__
#define __I2C_BRIDGE_H__

#ifdef __cplusplus
extern "C" {
#endif

#include "main.h"

/* I2C 操作结果状态 */
typedef enum
{
  I2C_BRIDGE_OK        = 0,  /* 操作成功                    */
  I2C_BRIDGE_NACK      = 1,  /* 从机 NACK（器件/寄存器不存在）*/
  I2C_BRIDGE_TIMEOUT   = 2,  /* 总线超时                    */
  I2C_BRIDGE_PARAM_ERR = 3,  /* 参数错误（长度超限等）        */
  I2C_BRIDGE_BUSY      = 4   /* I2C 忙                      */
} I2C_Bridge_Status;

/* 参数上限（可按需调整） */
#define I2C_BRIDGE_MAX_REG_LEN   16   /* 寄存器地址最大字节数（自定义个数）*/
#define I2C_BRIDGE_MAX_DATA_LEN  256  /* 单次读写最大数据字节数           */
#define I2C_BRIDGE_SCAN_TIMEOUT  2    /* 扫描单个地址超时 ms               */

/**
  * @brief  I2C 总线扫描：探测 0x01~0x7F 全部 7 位地址
  * @param  found:  输出，命中的器件地址数组
  * @param  max_n:  found 数组容量
  * @param  count:  输出，命中数量
  * @retval I2C_Bridge_Status
  */
I2C_Bridge_Status I2C_Bridge_Scan(uint8_t *found, uint8_t max_n, uint8_t *count);

/**
  * @brief  寄存器写：器件地址 + 自定义字节数寄存器地址 + 数据，一次事务完成
  * @param  dev_addr: 器件 7 位地址
  * @param  reg:      寄存器地址缓冲区（字节序由调用方决定，一般高字节在前）
  * @param  reg_len:  寄存器地址字节数（1~I2C_BRIDGE_MAX_REG_LEN）
  * @param  data:     待写数据
  * @param  len:      数据长度
  * @retval I2C_Bridge_Status
  */
I2C_Bridge_Status I2C_Bridge_RegWrite(uint8_t dev_addr, const uint8_t *reg,
                                      uint8_t reg_len, const uint8_t *data, uint16_t len);

/**
  * @brief  寄存器读：发寄存器地址（STOP），再重新 START 读数据
  * @param  dev_addr: 器件 7 位地址
  * @param  reg:      寄存器地址缓冲区
  * @param  reg_len:  寄存器地址字节数
  * @param  data:     输出读回数据
  * @param  len:      要读的字节数
  * @retval I2C_Bridge_Status
  */
I2C_Bridge_Status I2C_Bridge_RegRead(uint8_t dev_addr, const uint8_t *reg,
                                     uint8_t reg_len, uint8_t *data, uint16_t len);

/**
  * @brief  原始写：器件地址 + 数据（不带寄存器地址）
  */
I2C_Bridge_Status I2C_Bridge_RawWrite(uint8_t dev_addr, const uint8_t *data, uint16_t len);

/**
  * @brief  原始读：只发器件地址+读位，读回数据
  */
I2C_Bridge_Status I2C_Bridge_RawRead(uint8_t dev_addr, uint8_t *data, uint16_t len);

#ifdef __cplusplus
}
#endif

#endif /* __I2C_BRIDGE_H__ */
