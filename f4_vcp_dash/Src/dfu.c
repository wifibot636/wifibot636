/* dfu.c -- USB-DFU 升级入口（软跳 F411 内置 bootloader）
 *
 * 流程：
 *   1) CDC 收到 "DFU\r\n"（VCP_DataRx 已把整行存进 USB_USART_RX_BUF）或
 *      正式版 START 长按 2s（dashboard.c 调 DFU_Request）→ 置 pending；
 *   2) 主循环 DFU_Tick() 取 pending → 打印日志 → 停 USB、关中断、复位外设时钟
 *      → 设 MSP、跳系统存储器 0x1FFF0000（RM0383 存储器映射）；
 *   3) bootloader 重新枚举为 DFU 设备（0483:DF11），用 STM32_Programmer_CLI
 *      / CubeProgrammer 下载固件。
 *
 * 注意：
 *   - 只在主循环跳转，不在 USB 中断里跳；
 *   - 跳转前校验 bootloader 向量表（MSP 落在 SRAM、PC 落在系统存储器）；
 *   - DFU_ENABLE=0 时整个模块编成空（仅保留函数符号，方便调用点不用改）。
 */
#include "dfu.h"

#if (DFU_ENABLE != 0)

#include "main.h"
#include "usbd_cdc_if.h"
#include "stm32f4xx_hal_pcd.h"
#include <string.h>

/* usb_device.c 里的全局实例（CubeMX 的 usb_device.h 未声明该变量） */
extern USBD_HandleTypeDef hUsbDeviceFS;

static volatile uint8_t s_dfu_pending;
static const char          *s_dfu_reason = "?";

/* 校验系统 bootloader 向量表是否可信：MSP 应在 SRAM，PC 应在系统存储器 */
static uint8_t dfu_vector_ok(uint32_t sp, uint32_t pc)
{
    if ((sp < 0x20000000UL) || (sp > 0x20020000UL)) {
        return 0U;
    }
    if ((pc < DFU_BOOTLOADER_ADDR) || (pc > (DFU_BOOTLOADER_ADDR + 0x8000UL))) {
        return 0U;
    }
    return 1U;
}

/* 真正跳转：关中断 → 停 USB/外设 → 设 MSP → 跳 bootloader（不返回） */
static void dfu_jump(void)
{
    uint32_t sp;
    uint32_t pc;
    uint32_t i;

    usb_printf("[SYS] DFU: %s -> system bootloader @0x%08lX\r\n",
               s_dfu_reason, (unsigned long)DFU_BOOTLOADER_ADDR);
    HAL_Delay(60);                 /* 让 CDC 把最后一行日志发出去 */

    sp = *(volatile uint32_t *)DFU_BOOTLOADER_ADDR;
    pc = *(volatile uint32_t *)(DFU_BOOTLOADER_ADDR + 4U);
    if (dfu_vector_ok(sp, pc) == 0U) {
        usb_printf("[SYS] DFU: abort, invalid vector sp=0x%08lX pc=0x%08lX\r\n",
                   (unsigned long)sp, (unsigned long)pc);
        return;
    }

    /* 1) 停 USB：先 USBD_Stop，再释放 PCD，保证主机能重新枚举 bootloader */
    USBD_Stop(&hUsbDeviceFS);
    if (hUsbDeviceFS.pData != NULL) {
        (void)HAL_PCD_DeInit((PCD_HandleTypeDef *)hUsbDeviceFS.pData);
    }

    /* 2) 关中断、清 SysTick / NVIC，避免跳过去后旧中断向量乱入 */
    __disable_irq();
    SysTick->CTRL = 0U;
    SysTick->LOAD = 0U;
    SysTick->VAL  = 0U;
    SCB->ICSR = SCB_ICSR_PENDSTCLR_Msk;
    for (i = 0U; i < 8U; i++) {
        NVIC->ICER[i] = 0xFFFFFFFFU;
        NVIC->ICPR[i] = 0xFFFFFFFFU;
    }

    /* 3) 外设/时钟复位到 bootloader 期望的上电状态 */
    HAL_RCC_DeInit();
    HAL_DeInit();

    /* 4) 设 MSP 并跳 bootloader Reset_Handler */
    __set_MSP(sp);
    ((void (*)(void))pc)();

    while (1) {                    /* 正常不会回来 */
    }
}

void DFU_Request(const char *reason)
{
    s_dfu_reason  = (reason != NULL) ? reason : "?";
    s_dfu_pending = 1U;
}

void DFU_Tick(void)
{
    /* CDC 行命令解析已移到 cli.c（Cli_Tick()），这里只执行挂起的跳转请求：
     * DFU 命令 / 正式版 START 长按 2s 都经 DFU_Request() 置 pending。 */
    if (s_dfu_pending != 0U) {
        s_dfu_pending = 0U;
        dfu_jump();
    }
}

#else /* DFU_ENABLE == 0：保留空符号，调用点无需条件编译 */

void DFU_Request(const char *reason)
{
    (void)reason;
}

void DFU_Tick(void)
{
}

#endif /* DFU_ENABLE */
