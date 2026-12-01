#ifndef __DASHBOARD_H__
#define __DASHBOARD_H__

#ifdef __cplusplus
extern "C" {
#endif

#include "lcd.h"

/* 初始化仪表盘：绘制静态表盘 + 开机扫表动画（约 1 秒，阻塞） */
void Dashboard_Init(lcd* plcd);

/* 主循环调用：约每 40ms 更新一帧（内部按 HAL_GetTick 限速） */
void Dashboard_Tick(void);

/* 声浪引擎（task-12）只读车辆状态快照：不外改模型，只给 audio_engine.c 用。
 * 字段单位：rpm 转/分、throttle %、speed_kmh 取整、state 0=OFF/1=RUN、
 * turn 0=off/1=left/2=right。可在任意主循环时刻调用。 */
typedef struct {
    uint16_t rpm;
    uint8_t  throttle;
    uint8_t  gear;
    uint8_t  speed_kmh;
    uint8_t  state;
    uint8_t  brake;
    uint8_t  turn;
} dash_audio_state_t;

void Dashboard_GetAudioState(dash_audio_state_t *out);

#ifdef __cplusplus
}
#endif

#endif
