/* usb_printf.c -- newlib printf 重定向到 USB CDC（STM32F411 + USB OTG FS Device CDC）
 *
 * 用法：直接 printf("...")，输出走 USB 虚拟串口。
 * 未枚举/未连接时静默丢弃，不阻塞主循环。
 */
#include <stdint.h>

#include "stm32f4xx_hal.h"
#include "usb_device.h"
#include "usbd_cdc_if.h"

extern USBD_HandleTypeDef hUsbDeviceFS;

int _write(int file, char *ptr, int len)
{
    (void)file;

    if ((ptr == 0) || (len <= 0)) {
        return len;
    }

    if (hUsbDeviceFS.dev_state == USBD_STATE_CONFIGURED) {
        uint16_t n = (uint16_t)((len > 256) ? 256 : len);
        (void)CDC_Transmit_FS((uint8_t *)ptr, n);
    }

    return len;
}
