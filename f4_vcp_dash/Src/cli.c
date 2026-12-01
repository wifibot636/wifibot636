/* cli.c -- USB CDC 行命令解析（v3.1）
 *
 * 设计要点：
 *   - USB 中断（VCP_DataRx）只收整行到 USB_USART_RX_BUF 并置 STA bit15；
 *   - 本模块只在主循环 Cli_Tick() 里消费/清 STA，单线程解析，不做阻塞等待
 *     （usb_printf 自身是"有边界重试"，最多 20ms/条）；
 *   - 不碰 dashboard 的 40ms 帧节流，不影响 Dashboard_Tick 时序。
 *
 * 命令表见 Inc\cli.h。
 */
#include "cli.h"

#include "board_config.h"
#include "dfu.h"
#include "audio_i2s.h"
#include "audio_engine.h"
#include "usbd_cdc_if.h"

#include <string.h>

#define CLI_LINE_MAX      64U       /* 命令都很短，超长截断 */
#define CLI_TONE_DEF_HZ   1000U

static char     s_cli_line[CLI_LINE_MAX];
static uint32_t s_cli_tone_freq = CLI_TONE_DEF_HZ;

/* ------------------------------ 小工具 ------------------------------ */

static char cli_lower(char c)
{
    return ((c >= 'A') && (c <= 'Z')) ? (char)(c + ('a' - 'A')) : c;
}

static uint8_t cli_is_space(char c)
{
    return ((c == ' ') || (c == '\t')) ? 1U : 0U;
}

static uint8_t cli_ieq(const char *a, const char *b)
{
    while ((*a != '\0') && (*b != '\0'))
    {
        if (cli_lower(*a) != cli_lower(*b))
        {
            return 0U;
        }
        a++;
        b++;
    }
    return ((*a == '\0') && (*b == '\0')) ? 1U : 0U;
}

/* 十进制无符号整数（允许前后空格，拒绝其它字符/溢出） */
static uint8_t cli_parse_u32(const char *s, uint32_t *out)
{
    uint32_t v = 0U;
    uint8_t  any = 0U;

    while (cli_is_space(*s))
    {
        s++;
    }
    while ((*s >= '0') && (*s <= '9'))
    {
        v = (v * 10U) + (uint32_t)(*s - '0');
        any = 1U;
        s++;
        if (v > 100000UL)       /* 命令频率不会这么大，防溢出 */
        {
            return 0U;
        }
    }
    while (cli_is_space(*s))
    {
        s++;
    }
    if ((any == 0U) || (*s != '\0'))
    {
        return 0U;
    }
    *out = v;
    return 1U;
}

/* ------------------------------ 命令分发 ------------------------------ */

static void cli_cmd_tone(char *arg)
{
    uint32_t freq = s_cli_tone_freq;
    uint8_t  on   = 1U;
    uint8_t  applied;

    while (cli_is_space(*arg))
    {
        arg++;
    }

    if (cli_ieq(arg, "on"))
    {
        freq = s_cli_tone_freq;
        on   = 1U;
    }
    else if (cli_ieq(arg, "off"))
    {
        freq = 0U;
        on   = 0U;
    }
    else if (cli_parse_u32(arg, &freq) != 0U)
    {
        if (freq == 0U)
        {
            on = 0U;
        }
        else
        {
            if (freq < 20U)
            {
                freq = 20U;
            }
            if (freq > 8000U)
            {
                freq = 8000U;
            }
            s_cli_tone_freq = freq;
            on = 1U;
        }
    }
    else
    {
        usb_printf("[SYS] usage: tone on|off|<20..8000>\r\n");
        return;
    }

    applied = AudioI2S_SetTone(on, freq);
    if (applied != 0U)
    {
        if (on != 0U)
        {
            usb_printf("[I2S] tone on %lu Hz\r\n", (unsigned long)freq);
        }
        else
        {
            usb_printf("[I2S] tone off\r\n");
        }
    }
    /* applied==0 时音频模块（AUDIO_BRINGUP=0）自己已打印未启用提示 */
}

static void cli_exec(char *line)
{
    char *p = line;

    while (cli_is_space(*p))
    {
        p++;
    }
    if (*p == '\0')
    {
        return;
    }

    if (cli_ieq(p, "DFU"))
    {
        DFU_Request("CDC");        /* DFU_Tick() 在主循环里执行跳转并打印 */
        return;
    }
    if (cli_ieq(p, "i2s?"))
    {
        AudioI2S_LogStats();
        return;
    }
    if (cli_ieq(p, "pins?"))       /* 原始输入电平（1=高/未按，0=低/按下） */
    {
        usb_printf("[PIN] PC13(thr)=%u PB0(brk)=%u PA6=%u PA7=%u PA8=%u\r\n",
                   (unsigned)((HAL_GPIO_ReadPin(GPIOC, GPIO_PIN_13) == GPIO_PIN_SET) ? 1U : 0U),
                   (unsigned)((HAL_GPIO_ReadPin(GPIOB, GPIO_PIN_0)  == GPIO_PIN_SET) ? 1U : 0U),
                   (unsigned)((HAL_GPIO_ReadPin(GPIOA, GPIO_PIN_6)  == GPIO_PIN_SET) ? 1U : 0U),
                   (unsigned)((HAL_GPIO_ReadPin(GPIOA, GPIO_PIN_7)  == GPIO_PIN_SET) ? 1U : 0U),
                   (unsigned)((HAL_GPIO_ReadPin(GPIOA, GPIO_PIN_8)  == GPIO_PIN_SET) ? 1U : 0U));
        return;
    }
    if (cli_ieq(p, "boot?"))
    {
        usb_printf("[SYS] board=%s build=v3.1\r\n", BOARD_NAME);
        AudioI2S_Banner();
        return;
    }
    if ((cli_lower(p[0]) == 't') && (cli_lower(p[1]) == 'o') &&
        (cli_lower(p[2]) == 'n') && (cli_lower(p[3]) == 'e') &&
        (cli_is_space(p[4]) != 0U))
    {
        cli_cmd_tone(&p[4]);
        return;
    }
#if (AUDIO_ENGINE != 0)
    if (cli_ieq(p, "audio?"))
    {
        AudioEngine_LogStats();
        return;
    }
#endif

    usb_printf("[SYS] CDC cmd ignored: %s\r\n", p);
}

/* ------------------------------ 对外接口 ------------------------------ */

void Cli_Init(void)
{
    s_cli_line[0] = '\0';
    USB_USART_RX_STA = 0U;
}

void Cli_Tick(void)
{
    uint16_t sta;
    uint16_t len;

    sta = USB_USART_RX_STA;
    if ((sta & 0x8000U) == 0U)     /* 没有完整行 */
    {
        return;
    }

    len = (uint16_t)(sta & 0x3FFFU);
    if (len >= CLI_LINE_MAX)
    {
        len = CLI_LINE_MAX - 1U;   /* 超长截断，保证 0 结尾 */
    }
    memcpy(s_cli_line, USB_USART_RX_BUF, len);
    s_cli_line[len] = '\0';

    USB_USART_RX_STA = 0U;         /* 先消费，命令处理期间的下一行从头收 */
    cli_exec(s_cli_line);
}
