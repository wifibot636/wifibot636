/* dfu.h -- USB-DFU 升级入口（软跳 STM32F411 系统 bootloader）
 *
 * 触发方式（二选一，建议都保留）：
 *   1) USB CDC 虚拟串口收到 "DFU\r\n"（任意板型）；
 *   2) 正式版 BOARD_FORMAL：START 键长按 2s（input_buttons.c 上报事件）。
 *
 * 跳转地址依据 ST RM0383（STM32F411xC/xE）存储器映射：
 *   系统存储器（System memory，内置 bootloader）基址 0x1FFF0000，
 *   前 4 字节 = 初始 MSP，+4 = Reset_Handler。该 bootloader 支持 USB OTG FS
 *   DFU（VID:PID = 0483:DF11），可用 STM32_Programmer_CLI / CubeProgrammer 升级。
 *
 * 安全策略：DFU 请求只置标志，真正跳转由主循环 DFU_Tick() 执行（不在 USB
 * 中断里跳）。默认 DFU_ENABLE=1，但正常测试/上板验证时不要发送该命令。
 */
#ifndef __DFU_H
#define __DFU_H

#include <stdint.h>
#include "board_config.h"

#define DFU_BOOTLOADER_ADDR   0x1FFF0000UL   /* RM0383 §3.4 system memory base */
#define DFU_MAGIC_NONE        0U

/* 请求进入 DFU（主循环下一轮 DFU_Tick 执行跳转）；reason 只用于日志 */
void DFU_Request(const char *reason);

/* 主循环调用：解析 CDC 命令 + 处理挂起的 DFU 请求（会阻塞极短时间后跳转） */
void DFU_Tick(void);

#endif /* __DFU_H */
