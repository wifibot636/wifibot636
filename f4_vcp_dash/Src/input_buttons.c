/* input_buttons.c -- 正式版（BOARD_FORMAL）5 键输入：15ms 消抖 + 单击/长按事件
 *
 * 实现要点：
 *   - 每个键独立消抖：原始电平变化后需稳定 BTN_DEBOUNCE_MS(15ms) 才更新稳定电平；
 *   - 左转/右转/模式键在"稳定按下沿"立即产生事件；
 *   - 点火键（START）分三级：短按（松开时 <1s）→ start_click；
 *                          按住 1s → start_long_skin；按住 2s → start_long_dfu；
 *     长按出过事件后，松开不再补发 start_click（避免长按后又开关机）；
 *   - 油门/刹车直接输出稳定电平，油门的加深/回落斜坡仍在 dashboard.c 里，
 *     与验证板编码器油门共用同一套 up_rate/dn_rate 参数。
 *
 * 仅在 BOARD_SELECT == BOARD_FORMAL 时编译；验证板构建为空 TU。
 */
#include "board_config.h"

#if (BOARD_SELECT == BOARD_FORMAL)

#include "input_buttons.h"
#include <string.h>

/* 键索引 */
enum {
    IDX_TURN_L = 0,
    IDX_TURN_R,
    IDX_THROTTLE,
    IDX_BRAKE,
    IDX_START,
#if (BOARD_HAS_MODE_BUTTON != 0)
    IDX_MODE,
#endif
    IDX_COUNT
};

static uint8_t  s_raw[IDX_COUNT];      /* 最近一次采样（未消抖） */
static uint8_t  s_stable[IDX_COUNT];   /* 消抖后的稳定电平：1 = 按住 */
static uint32_t s_raw_t[IDX_COUNT];    /* 原始电平最近一次变化时刻 */
static uint32_t s_down_t[IDX_COUNT];   /* 稳定按下时刻（长按计时用） */
static uint8_t  s_long_skin[IDX_COUNT];/* 1 = 本次按下已发过长按 1s 事件 */
static uint8_t  s_long_dfu[IDX_COUNT]; /* 1 = 本次按下已发过长按 2s 事件 */
static btn_events_t s_ev;              /* 自上次 TakeEvents 以来累计的事件 */

/* 读一个键：按下（低电平）= 1 */
static uint8_t btn_read(GPIO_TypeDef *port, uint16_t pin)
{
    return (uint8_t)((HAL_GPIO_ReadPin(port, pin) == BOARD_BTN_ACTIVE_LEVEL) ? 1U : 0U);
}

/* 单键消抖 + 边缘事件；idx 见上面的枚举 */
static void btn_scan_one(uint8_t idx, uint8_t raw, uint32_t now)
{
    if (raw != s_raw[idx]) {
        s_raw[idx]   = raw;
        s_raw_t[idx] = now;
        return;                              /* 等稳定 15ms 再采信 */
    }
    if ((uint32_t)(now - s_raw_t[idx]) < BTN_DEBOUNCE_MS) {
        return;
    }
    if (s_stable[idx] == raw) {
        return;                              /* 无变化 */
    }

    s_stable[idx] = raw;
    if (raw != 0U) {
        /* 稳定按下沿：转向/模式键立即出事件；START 只记时间 */
        s_down_t[idx]    = now;
        s_long_skin[idx] = 0U;
        s_long_dfu[idx]  = 0U;
        if (idx == IDX_TURN_L) {
            s_ev.turn_left = 1U;
        } else if (idx == IDX_TURN_R) {
            s_ev.turn_right = 1U;
        } else if (idx == IDX_MODE) {
            s_ev.mode_click = 1U;
        }
    } else {
        /* 稳定松开：START 短按才补"单击"，长按过的松开不算 */
        if (idx == IDX_START) {
            uint32_t held = (uint32_t)(now - s_down_t[idx]);
            if ((s_long_skin[idx] == 0U) && (s_long_dfu[idx] == 0U) &&
                (held < BTN_LONG_SKIN_MS)) {
                s_ev.start_click = 1U;
            }
        }
    }
}

void InputButtons_Init(void)
{
    GPIO_InitTypeDef g = {0};
    uint8_t i;
    uint32_t now;

    __HAL_RCC_GPIOA_CLK_ENABLE();
    __HAL_RCC_GPIOB_CLK_ENABLE();
    __HAL_RCC_GPIOC_CLK_ENABLE();

    g.Mode  = GPIO_MODE_INPUT;
    g.Pull  = BOARD_BTN_PULL;
    g.Speed = GPIO_SPEED_FREQ_LOW;

    g.Pin = BTN_TURN_L_PIN;   HAL_GPIO_Init(BTN_TURN_L_PORT,   &g);
    g.Pin = BTN_TURN_R_PIN;   HAL_GPIO_Init(BTN_TURN_R_PORT,   &g);
    g.Pin = BTN_THROTTLE_PIN; HAL_GPIO_Init(BTN_THROTTLE_PORT, &g);
    g.Pin = BTN_BRAKE_PIN;    HAL_GPIO_Init(BTN_BRAKE_PORT,    &g);
    g.Pin = BTN_START_PIN;    HAL_GPIO_Init(BTN_START_PORT,    &g);
#if (BOARD_HAS_MODE_BUTTON != 0)
    g.Pin = BTN_MODE_PIN;     HAL_GPIO_Init(BTN_MODE_PORT,     &g);
#endif

    /* 初始电平直接作为稳定电平：上电时按住的键不会误触发，松开后再按才生效 */
    s_raw[IDX_TURN_L]   = s_stable[IDX_TURN_L]   = btn_read(BTN_TURN_L_PORT,   BTN_TURN_L_PIN);
    s_raw[IDX_TURN_R]   = s_stable[IDX_TURN_R]   = btn_read(BTN_TURN_R_PORT,   BTN_TURN_R_PIN);
    s_raw[IDX_THROTTLE] = s_stable[IDX_THROTTLE] = btn_read(BTN_THROTTLE_PORT, BTN_THROTTLE_PIN);
    s_raw[IDX_BRAKE]    = s_stable[IDX_BRAKE]    = btn_read(BTN_BRAKE_PORT,    BTN_BRAKE_PIN);
    s_raw[IDX_START]    = s_stable[IDX_START]    = btn_read(BTN_START_PORT,    BTN_START_PIN);
#if (BOARD_HAS_MODE_BUTTON != 0)
    s_raw[IDX_MODE]     = s_stable[IDX_MODE]     = btn_read(BTN_MODE_PORT,     BTN_MODE_PIN);
#endif

    now = HAL_GetTick();
    for (i = 0U; i < (uint8_t)IDX_COUNT; i++) {
        s_raw_t[i]       = now;
        s_down_t[i]      = now;
        s_long_skin[i]   = 0U;
        s_long_dfu[i]    = 0U;
    }
    memset(&s_ev, 0, sizeof(s_ev));
}

void InputButtons_Update(uint32_t now)
{
    btn_scan_one(IDX_TURN_L,   btn_read(BTN_TURN_L_PORT,   BTN_TURN_L_PIN),   now);
    btn_scan_one(IDX_TURN_R,   btn_read(BTN_TURN_R_PORT,   BTN_TURN_R_PIN),   now);
    btn_scan_one(IDX_THROTTLE, btn_read(BTN_THROTTLE_PORT, BTN_THROTTLE_PIN), now);
    btn_scan_one(IDX_BRAKE,    btn_read(BTN_BRAKE_PORT,    BTN_BRAKE_PIN),    now);
    btn_scan_one(IDX_START,    btn_read(BTN_START_PORT,    BTN_START_PIN),    now);
#if (BOARD_HAS_MODE_BUTTON != 0)
    btn_scan_one(IDX_MODE,     btn_read(BTN_MODE_PORT,     BTN_MODE_PIN),     now);
#endif

    /* START 长按升级：1s 切皮肤（待机时由 dashboard 消费），2s 请求 DFU */
    if (s_stable[IDX_START] != 0U) {
        uint32_t held = (uint32_t)(now - s_down_t[IDX_START]);
        if ((s_long_skin[IDX_START] == 0U) && (held >= BTN_LONG_SKIN_MS)) {
            s_long_skin[IDX_START] = 1U;
            s_ev.start_long_skin   = 1U;
        }
        if ((s_long_dfu[IDX_START] == 0U) && (held >= BTN_LONG_DFU_MS)) {
            s_long_dfu[IDX_START] = 1U;
            s_ev.start_long_dfu   = 1U;
        }
    }
}

btn_events_t InputButtons_TakeEvents(void)
{
    btn_events_t ev = s_ev;
    memset(&s_ev, 0, sizeof(s_ev));
    return ev;
}

uint8_t InputButtons_ThrottleHeld(void)
{
    return s_stable[IDX_THROTTLE];
}

uint8_t InputButtons_BrakeHeld(void)
{
    return s_stable[IDX_BRAKE];
}

uint8_t InputButtons_StartHeld(void)
{
    return s_stable[IDX_START];
}

#endif /* BOARD_SELECT == BOARD_FORMAL */
