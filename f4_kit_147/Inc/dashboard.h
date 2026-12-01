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

#ifdef __cplusplus
}
#endif

#endif
