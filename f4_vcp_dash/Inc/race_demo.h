/* race_demo.h -- 程序化赛车游戏 demo v0（task-18）
 *
 * 仅 RACE=on 构建（-DRACE_DEMO）时由 main.c 调用；默认构建不编入任何调用，
 * 产物名/目录不变（见 build-gcc/Makefile 的 RACE 块）。
 */
#ifndef __RACE_DEMO_H
#define __RACE_DEMO_H

#include "lcd.h"

/* SPI3 预分频：APB1=48MHz
 *   RACE_SPI_PRESC 2 -> 24 Mbit/s（默认，先尝试；若花屏/丢包改回 4）
 *   RACE_SPI_PRESC 4 -> 12 Mbit/s（v3.x 仪表盘已验证的速率）
 * 改宏后重新构建即可回退，无需改其它代码。 */
#ifndef RACE_SPI_PRESC
#define RACE_SPI_PRESC 2
#endif

void Race_Init(lcd *plcd);
void Race_Loop(void);

#endif /* __RACE_DEMO_H */
