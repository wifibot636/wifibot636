/* USER CODE BEGIN Header */
/**
  ******************************************************************************
  * @file    protocol.c
  * @brief   USB 虚拟串口通讯协议实现（无校验位）
  *
  * 帧格式:
  *   请求: | 帧头 0xA5 0x5A | 命令 1B | 数据长度 1B | 数据 N B |
  *   响应: | 帧头 0xA5 0x5A | 命令 1B | 状态 1B | 数据长度 1B | 数据 N B |
  ******************************************************************************
  */
/* USER CODE END Header */

/* Includes ------------------------------------------------------------------*/
#include "protocol.h"
#include "i2c_bridge.h"
#include "usbd_cdc_if.h"

/* 解析状态机状态 */
typedef enum
{
  P_STATE_WAIT_HEAD0 = 0,   /* 等待帧头第 1 字节 0xA5 */
  P_STATE_WAIT_HEAD1,       /* 等待帧头第 2 字节 0x5A */
  P_STATE_WAIT_CMD,         /* 等待命令字节          */
  P_STATE_WAIT_LEN,         /* 等待数据长度字节      */
  P_STATE_WAIT_DATA         /* 接收数据              */
} Protocol_State;

/* 解析上下文 */
typedef struct
{
  Protocol_State state;
  uint8_t  cmd;
  uint16_t data_len;          /* 期望的数据长度 */
  uint16_t data_cnt;          /* 已收的数据字节数 */
  uint8_t  data[PROTO_MAX_DATA_LEN];
} Protocol_Context;

static Protocol_Context s_ctx;

/* 响应帧发送缓冲 */
static uint8_t s_tx_buf[2 + 1 + 1 + 1 + PROTO_MAX_DATA_LEN]; /* 帧头2+命令+状态+长度+数据 */

/**
  * @brief 协议初始化（重置解析状态）
  */
void Protocol_Init(void)
{
  s_ctx.state = P_STATE_WAIT_HEAD0;
  s_ctx.data_cnt = 0;
  s_ctx.data_len = 0;
}

/**
  * @brief 发送一帧响应
  */
void Protocol_SendResponse(uint8_t cmd, uint8_t status,
                           const uint8_t *data, uint16_t len)
{
  uint16_t i;
  uint16_t total;

  if (len > PROTO_MAX_DATA_LEN)
  {
    len = PROTO_MAX_DATA_LEN;
  }

  s_tx_buf[0] = PROTO_HEAD0;
  s_tx_buf[1] = PROTO_HEAD1;
  s_tx_buf[2] = cmd;
  s_tx_buf[3] = status;
  s_tx_buf[4] = (uint8_t)len;

  if ((data != NULL) && (len > 0))
  {
    for (i = 0; i < len; i++)
    {
      s_tx_buf[5 + i] = data[i];
    }
  }

  total = (uint16_t)(5 + len);
  CDC_TransmitBlocking_FS(s_tx_buf, total);
}

/* ---------------- 命令执行 ---------------- */

/**
  * @brief 执行已收齐的帧并发送响应
  */
static void Process_Frame(void)
{
  uint8_t dev_addr;
  uint8_t reg_len;
  uint16_t len;
  uint8_t *p;
  static uint8_t resp[PROTO_MAX_DATA_LEN];
  I2C_Bridge_Status st;

  switch (s_ctx.cmd)
  {
    /* ---- 0x01 I2C 扫描 ---- */
    case PROTO_CMD_SCAN:
    {
      uint8_t count = 0;
      static uint8_t found[128];
      st = I2C_Bridge_Scan(found, 128, &count);
      if (st == I2C_BRIDGE_OK)
      {
        Protocol_SendResponse(s_ctx.cmd, PROTO_ST_OK, found, count);
      }
      else
      {
        Protocol_SendResponse(s_ctx.cmd, (uint8_t)st, NULL, 0);
      }
      break;
    }

    /* ---- 0x02 寄存器写 ----
       数据: [器件地址][地址字节数][寄存器地址...][数据长度][数据...] */
    case PROTO_CMD_REG_WRITE:
    {
      if (s_ctx.data_len < 4)   /* 至少: 器件地址+地址字节数+数据长度+1 字节数据 */
      {
        Protocol_SendResponse(s_ctx.cmd, PROTO_ST_PARAM, NULL, 0);
        break;
      }
      p = s_ctx.data;
      dev_addr = p[0];
      reg_len  = p[1];
      if ((reg_len < 1) || ((uint16_t)(3 + reg_len) > s_ctx.data_len))
      {
        Protocol_SendResponse(s_ctx.cmd, PROTO_ST_PARAM, NULL, 0);
        break;
      }
      len = p[2 + reg_len];           /* 数据长度 */
      if ((len == 0) || ((uint16_t)(3 + reg_len + len) != s_ctx.data_len))
      {
        Protocol_SendResponse(s_ctx.cmd, PROTO_ST_PARAM, NULL, 0);
        break;
      }
      st = I2C_Bridge_RegWrite(dev_addr, &p[2], reg_len, &p[3 + reg_len], len);
      Protocol_SendResponse(s_ctx.cmd, (uint8_t)st, NULL, 0);
      break;
    }

    /* ---- 0x03 寄存器读 ----
       数据: [器件地址][地址字节数][寄存器地址...][读长度] */
    case PROTO_CMD_REG_READ:
    {
      if (s_ctx.data_len < 4)
      {
        Protocol_SendResponse(s_ctx.cmd, PROTO_ST_PARAM, NULL, 0);
        break;
      }
      p = s_ctx.data;
      dev_addr = p[0];
      reg_len  = p[1];
      if ((reg_len < 1) || ((uint16_t)(3 + reg_len) != s_ctx.data_len))
      {
        Protocol_SendResponse(s_ctx.cmd, PROTO_ST_PARAM, NULL, 0);
        break;
      }
      len = p[2 + reg_len];           /* 读长度 */
      if ((len == 0) || (len > PROTO_MAX_DATA_LEN))
      {
        Protocol_SendResponse(s_ctx.cmd, PROTO_ST_PARAM, NULL, 0);
        break;
      }
      st = I2C_Bridge_RegRead(dev_addr, &p[2], reg_len, resp, len);
      if (st == I2C_BRIDGE_OK)
      {
        Protocol_SendResponse(s_ctx.cmd, PROTO_ST_OK, resp, len);
      }
      else
      {
        Protocol_SendResponse(s_ctx.cmd, (uint8_t)st, NULL, 0);
      }
      break;
    }

    /* ---- 0x04 原始写: [器件地址][数据...] ---- */
    case PROTO_CMD_RAW_WRITE:
    {
      if (s_ctx.data_len < 2)
      {
        Protocol_SendResponse(s_ctx.cmd, PROTO_ST_PARAM, NULL, 0);
        break;
      }
      dev_addr = s_ctx.data[0];
      st = I2C_Bridge_RawWrite(dev_addr, &s_ctx.data[1], s_ctx.data_len - 1);
      Protocol_SendResponse(s_ctx.cmd, (uint8_t)st, NULL, 0);
      break;
    }

    /* ---- 0x05 原始读: [器件地址][读长度] ---- */
    case PROTO_CMD_RAW_READ:
    {
      if (s_ctx.data_len != 2)
      {
        Protocol_SendResponse(s_ctx.cmd, PROTO_ST_PARAM, NULL, 0);
        break;
      }
      dev_addr = s_ctx.data[0];
      len = s_ctx.data[1];
      if ((len == 0) || (len > PROTO_MAX_DATA_LEN))
      {
        Protocol_SendResponse(s_ctx.cmd, PROTO_ST_PARAM, NULL, 0);
        break;
      }
      st = I2C_Bridge_RawRead(dev_addr, resp, len);
      if (st == I2C_BRIDGE_OK)
      {
        Protocol_SendResponse(s_ctx.cmd, PROTO_ST_OK, resp, len);
      }
      else
      {
        Protocol_SendResponse(s_ctx.cmd, (uint8_t)st, NULL, 0);
      }
      break;
    }

    /* ---- 0xF0 心跳回显 ---- */
    case PROTO_CMD_ECHO:
      Protocol_SendResponse(s_ctx.cmd, PROTO_ST_OK, s_ctx.data, s_ctx.data_len);
      break;

    default:
      Protocol_SendResponse(s_ctx.cmd, PROTO_ST_UNKNOWN, NULL, 0);
      break;
  }
}

/**
  * @brief 喂入一个收到的字节（USB 接收回调中调用）
  */
void Protocol_PutByte(uint8_t b)
{
  switch (s_ctx.state)
  {
    case P_STATE_WAIT_HEAD0:
      if (b == PROTO_HEAD0)
      {
        s_ctx.state = P_STATE_WAIT_HEAD1;
      }
      break;

    case P_STATE_WAIT_HEAD1:
      if (b == PROTO_HEAD1)
      {
        s_ctx.state = P_STATE_WAIT_CMD;
      }
      else if (b != PROTO_HEAD0)   /* 允许连续 0xA5 重同步 */
      {
        s_ctx.state = P_STATE_WAIT_HEAD0;
      }
      break;

    case P_STATE_WAIT_CMD:
      s_ctx.cmd = b;
      s_ctx.state = P_STATE_WAIT_LEN;
      break;

    case P_STATE_WAIT_LEN:
      s_ctx.data_len = b;
      s_ctx.data_cnt = 0;
      if (s_ctx.data_len == 0)
      {
        Process_Frame();          /* 无数据段，直接处理 */
        Protocol_Init();          /* 回到等待帧头 */
      }
      else if (s_ctx.data_len > PROTO_MAX_DATA_LEN)
      {
        Protocol_Init();          /* 长度非法，重新同步 */
      }
      else
      {
        s_ctx.state = P_STATE_WAIT_DATA;
      }
      break;

    case P_STATE_WAIT_DATA:
      s_ctx.data[s_ctx.data_cnt++] = b;
      if (s_ctx.data_cnt >= s_ctx.data_len)
      {
        Process_Frame();          /* 帧收齐，处理 */
        Protocol_Init();
      }
      break;

    default:
      Protocol_Init();
      break;
  }
}

/**
  * @brief 主循环轮询入口（保留接口；实际帧处理已在 PutByte 内联完成）
  */
void Protocol_Poll(void)
{
  /* 当前设计下无需额外处理 */
}
