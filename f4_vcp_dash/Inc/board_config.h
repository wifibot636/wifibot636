/* board_config.h -- v3.0 双板配置（唯一事实源）
 *
 * 同一份固件代码支持两种硬件：
 *   BOARD_VALIDATION（默认）：现有 F411 开发板 + 杜邦线
 *       EC11 编码器 = 油门/转向灯，PC13 = 刹车 + 双击开关机
 *   BOARD_FORMAL：96x58 定制 PCB（v0.2 pinmap）
 *       5 个按钮：左转/油门/刹车/右转/点火；模式键可选；EC11 焊盘 DNP 不贴
 *
 * 选择方式：
 *   - 默认 VALIDATION（不传宏时不改变现有行为）
 *   - 正式版构建：make BOARD=formal（Makefile 会追加 -DBOARD_SELECT=2）
 *
 * 集中管理：板型开关、输入引脚映射、编码器/按钮是否启用、RGB LED 极性、
 * USB-DFU 编译开关。改引脚只改本文件，dashboard.c / input_buttons.c 引用宏。
 *
 * 引脚以 docs\pinmap.md v0.2 为准；硬件改线必须两边同步。
 */
#ifndef __BOARD_CONFIG_H
#define __BOARD_CONFIG_H

#include "main.h"        /* GPIO_PIN_x / GPIOx / HAL 类型 */

/* ------------------------------------------------------------------ */
/* 1. 板型选择                                                          */
/* ------------------------------------------------------------------ */
#define BOARD_VALIDATION 1
#define BOARD_FORMAL     2

#ifndef BOARD_SELECT
#define BOARD_SELECT      BOARD_VALIDATION
#endif

#if (BOARD_SELECT != BOARD_VALIDATION) && (BOARD_SELECT != BOARD_FORMAL)
#error "BOARD_SELECT 必须是 BOARD_VALIDATION(1) 或 BOARD_FORMAL(2)"
#endif

/* ------------------------------------------------------------------ */
/* 2. 板级能力开关                                                      */
/* ------------------------------------------------------------------ */
#if (BOARD_SELECT == BOARD_FORMAL)
  #define BOARD_NAME          "FORMAL"
  #define BOARD_HAS_ENCODER   0   /* EC11 DNP，不读编码器 */
  #define BOARD_HAS_BUTTONS   1   /* 5 键按钮输入 */
  #define BOARD_HAS_MODE_BUTTON 1 /* PA8 模式键（结构上可选；未装时按下恒高） */
#else
  #define BOARD_NAME          "VALIDATION"
  #define BOARD_HAS_ENCODER   1   /* EC11 编码器：转=转向灯，按=油门 */
  #define BOARD_HAS_BUTTONS   0   /* PC13 板载 KEY 直接由 dashboard.c 读 */
  #define BOARD_HAS_MODE_BUTTON 0
#endif

/* ------------------------------------------------------------------ */
/* 3. RGB LED 极性（共阳：低电平点亮）                                  */
/* ------------------------------------------------------------------ */
#define BOARD_LED_ON_LEVEL    GPIO_PIN_RESET
#define BOARD_LED_OFF_LEVEL   GPIO_PIN_SET

/* ------------------------------------------------------------------ */
/* 4. 输入映射（全部上拉输入，按下 = 低电平）                           */
/* ------------------------------------------------------------------ */
#define BOARD_BTN_PULL        GPIO_PULLUP
#define BOARD_BTN_ACTIVE_LEVEL GPIO_PIN_RESET   /* 读到 RESET 表示按下 */

#if (BOARD_SELECT == BOARD_FORMAL)
  /* 正式版 5 键 + 可选模式键（docs\pinmap.md v0.2 §2） */
  #define BTN_TURN_L_PORT   GPIOB
  #define BTN_TURN_L_PIN    GPIO_PIN_2
  #define BTN_TURN_R_PORT   GPIOB
  #define BTN_TURN_R_PIN    GPIO_PIN_1
  #define BTN_THROTTLE_PORT GPIOB
  #define BTN_THROTTLE_PIN  GPIO_PIN_10
  #define BTN_BRAKE_PORT    GPIOB
  #define BTN_BRAKE_PIN     GPIO_PIN_14
  #define BTN_START_PORT    GPIOC
  #define BTN_START_PIN     GPIO_PIN_13
  #define BTN_MODE_PORT     GPIOA
  #define BTN_MODE_PIN      GPIO_PIN_8
#else
  /* 验证板：只保留 PC13（刹车键）；编码器引脚由 encoder.c 初始化 */
  #define KEY_BRAKE_PORT    GPIOC
  #define KEY_BRAKE_PIN     GPIO_PIN_13
#endif

/* ------------------------------------------------------------------ */
/* 5. USB-DFU 升级入口编译开关                                          */
/*    1 = 编进固件（CDC 收 "DFU\r\n" / 正式版 START 长按 2s 可跳）；     */
/*    0 = 完全关闭（保险，回到纯应用固件）。正常测试不要发 DFU 命令。    */
/* ------------------------------------------------------------------ */
#ifndef DFU_ENABLE
#define DFU_ENABLE        1
#endif

/* ------------------------------------------------------------------ */
/* 6. 音频 bring-up（I2S2 + MAX98357A）                                 */
/*    AUDIO_BRINGUP=0（默认）：不初始化 I2S，车辆/换挡 40ms 主循环完全   */
/*    不受影响；=1：编入 1kHz 正弦自检（Src\audio_i2s.c），用           */
/*    build-gcc\Makefile 的 `AUDIO=on` 构建（输出 build_audio/）。      */
/*    接线验证通过前保持默认关。                                        */
/* ------------------------------------------------------------------ */
#ifndef AUDIO_BRINGUP
#define AUDIO_BRINGUP     0
#endif

/* ------------------------------------------------------------------ */
/* 7. 声浪引擎（task-12）                                               */
/*    AUDIO_ENGINE=0（默认）：I2S 只输出 1kHz 正弦自检（AUDIO_BRINGUP=1 */
/*    时），与 v3.1 行为完全一致；=1：用 Src\audio_engine.c 的 7 biquad  */
/*    声浪引擎替换正弦填充（需同时 AUDIO_BRINGUP=1）。                  */
/*    构建：build-gcc 里 `AUDIO=on ENGINE=on`（输出 build_audio_engine/  */
/*    等目录，不污染默认产物）。                                        */
/* ------------------------------------------------------------------ */
#ifndef AUDIO_ENGINE
#define AUDIO_ENGINE      0
#endif

/* ------------------------------------------------------------------ */
/* 8. 霍尔扳机预留（后续升级，默认关）                                  */
/*    BOARD_HALL_THROTTLE=0（默认）：Src\hall_throttle.c 不编译 ADC 代码、 */
/*    不初始化 PA4/PA5，VAL/FORMAL 行为与现在完全一致（零尺寸增量）。    */
/*    =1（后续升级）：PA4=ADC1_IN4 / PA5=ADC1_IN5 初始化桩 + 原始值/百分比 */
/*    接口；接线与标定完成后再接到 FORMAL 油门输入。                    */
/*                                                                     */
/*    背景：正式版维持 5 键按钮（左转/油门/刹车/右转/点火），拨杆和     */
/*    霍尔扳机列入后续升级；本开关只做预留，不影响当前构建。            */
/* ------------------------------------------------------------------ */
#ifndef BOARD_HALL_THROTTLE
#define BOARD_HALL_THROTTLE 0
#endif

/* ------------------------------------------------------------------ */
/* 9. 按键映射（v2d，DEV/FORMAL 两套 build 用宏区分，不再硬编码）        */
/*    DEV   （开发板 build）：油门=PC13（按住）、刹车=PB0（编码器按下）、 */
/*        转向=PA6/PA7，模式/VC-RS=PA8（未接时用长按刹车>=1s 切模式）；  */
/*        取消 PC13 双击待机，上电即工作。                              */
/*    FORMAL（V3 正式版 build）：油门=PB10、刹车=PB14、转向=PA6/PA7、    */
/*        点火=PC13、模式=PA8、PB0=预留 aux。                           */
/* ------------------------------------------------------------------ */
#define BOARD_KEYMAP_DEV     1
#define BOARD_KEYMAP_FORMAL  2

#if (BOARD_SELECT == BOARD_FORMAL)
  #define BOARD_KEYMAP        BOARD_KEYMAP_FORMAL
  #define BOARD_KEYMAP_NAME   "FORMAL"
  #define KM_THR_PORT         GPIOB
  #define KM_THR_PIN          GPIO_PIN_10
  #define KM_BRK_PORT         GPIOB
  #define KM_BRK_PIN          GPIO_PIN_14
  #define KM_MODE_PORT        GPIOA
  #define KM_MODE_PIN         GPIO_PIN_8
  #define KM_DEV_POWERUP_RUN  0
#else
  #define BOARD_KEYMAP        BOARD_KEYMAP_DEV
  #define BOARD_KEYMAP_NAME   "DEV"
  #define KM_THR_PORT         GPIOC
  #define KM_THR_PIN          GPIO_PIN_13
  #define KM_BRK_PORT         GPIOB
  #define KM_BRK_PIN          GPIO_PIN_0
  #define KM_MODE_PORT        GPIOA
  #define KM_MODE_PIN         GPIO_PIN_8
  #define KM_DEV_POWERUP_RUN  1
#endif

/* ------------------------------------------------------------------ */
/* 10. 编码器方向（v3 正式板 SW8 在最终置位里 rot180）                   */
/*    DEV  验证板：+1（保持现方向）                                     */
/*    FORMAL 正式板：-1 —— rot180 只交换 A/B 相位、盘心不动，所以只需在  */
/*    读 step 处乘符号取反；PCB 定稿后随 FORMAL 构建一起生效。          */
/* ------------------------------------------------------------------ */
#if (BOARD_SELECT == BOARD_FORMAL)
  #define ENC_DIR_SIGN  (-1)
#else
  #define ENC_DIR_SIGN  (+1)
#endif

#endif /* __BOARD_CONFIG_H */
