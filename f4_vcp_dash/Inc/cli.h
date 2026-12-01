/* cli.h -- USB CDC 行命令（v3.1）
 *
 * VCP_DataRx() 在 USB 中断里把整行收进 USB_USART_RX_BUF，行结束（\r\n）后
 * 置 USB_USART_RX_STA bit15。Cli_Tick() 在主循环里消费该行并分发命令，
 * 与 dashboard 40ms 帧节流互不影响。
 *
 * 命令（不区分大小写，行尾 \r\n）：
 *   DFU              请求跳 F411 系统 bootloader（= 旧 DFU_Tick 行为）
 *   tone on          打开正弦测试音（默认 1kHz / -12dBFS）
 *   tone off         静音（DMA 继续跑，输出 0）
 *   tone <20..8000>  打开正弦并指定频率 Hz（0 等同 off）
 *   i2s?             打印 "[I2S] stats started=.. fs=.. bclk=.. ht=.. tc=.."
 *   boot?            重打 [SYS] 板型横幅 + [I2S] start/bclk 行
 *
 * 注：行命令解析从 dfu.c 移到本模块，避免两处争抢 USB_USART_RX_STA。
 */
#ifndef __CLI_H
#define __CLI_H

#ifdef __cplusplus
extern "C" {
#endif

/* 初始化：清行缓冲与接收状态（Dashboard_Init 之后、主循环之前调用一次）。 */
void Cli_Init(void);

/* 主循环每次调用：有完整行则解析执行，无则立即返回。 */
void Cli_Tick(void);

#ifdef __cplusplus
}
#endif

#endif /* __CLI_H */
