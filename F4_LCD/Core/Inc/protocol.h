/* USER CODE BEGIN Header */
/**
  ******************************************************************************
  * @file    protocol.h
  * @brief   USB 虚拟串口通讯协议（无校验位）
  *
  * 帧格式（请求，上位机 -> 单片机）:
  *   | 帧头 0xA5 0x5A | 命令 1B | 数据长度 1B | 数据 N B |
  *
  * 帧格式（响应，单片机 -> 上位机）:
  *   | 帧头 0xA5 0x5A | 命令 1B | 状态 1B | 数据长度 1B | 数据 N B |
  *
  * 命令定义:
  *   0x01 I2C 扫描   数据: 无                响应数据: 命中的器件地址列表
  *   0x02 寄存器写   数据: [器件地址][地址字节数][寄存器地址...][数据长度][数据...]
  *   0x03 寄存器读   数据: [器件地址][地址字节数][寄存器地址...][读长度]
  *   0x04 原始写     数据: [器件地址][数据...]
  *   0x05 原始读     数据: [器件地址][读长度]
  *   0xF0 心跳回显   数据: 任意              响应数据: 原样返回
  *
  * 状态码（响应帧第 4 字节）:
  *   0x00 OK   0x01 NACK   0x02 超时   0x03 参数错误   0x04 未知命令
  ******************************************************************************
  */
/* USER CODE END Header */

#ifndef __PROTOCOL_H__
#define __PROTOCOL_H__

#ifdef __cplusplus
extern "C" {
#endif

#include "main.h"

/* 帧结构 */
#define PROTO_HEAD0         0xA5
#define PROTO_HEAD1         0x5A
#define PROTO_MAX_DATA_LEN  256   /* 数据段最大长度 */

/* 命令码 */
#define PROTO_CMD_SCAN      0x01
#define PROTO_CMD_REG_WRITE 0x02
#define PROTO_CMD_REG_READ  0x03
#define PROTO_CMD_RAW_WRITE 0x04
#define PROTO_CMD_RAW_READ  0x05
#define PROTO_CMD_ECHO      0xF0

/* 状态码 */
#define PROTO_ST_OK         0x00
#define PROTO_ST_NACK       0x01
#define PROTO_ST_TIMEOUT    0x02
#define PROTO_ST_PARAM      0x03
#define PROTO_ST_UNKNOWN    0x04
#define PROTO_ST_BUSY       0x05

/**
  * @brief 协议初始化（清空解析状态）
  */
void Protocol_Init(void);

/**
  * @brief 喂入一个收到的字节（USB 回调中调用）
  */
void Protocol_PutByte(uint8_t b);

/**
  * @brief 主循环轮询：有完整帧则解析并执行命令、发响应
  */
void Protocol_Poll(void);

/**
  * @brief 发送一帧响应（内部使用；供上层或调试调用）
  * @param cmd:    回显命令码
  * @param status: 状态码
  * @param data:   响应数据（可为 NULL）
  * @param len:    响应数据长度
  */
void Protocol_SendResponse(uint8_t cmd, uint8_t status,
                           const uint8_t *data, uint16_t len);

#ifdef __cplusplus
}
#endif

#endif /* __PROTOCOL_H__ */
