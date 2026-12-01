/* encoder.h -- EC11 旋转编码器（A/B 用 TIM3 硬件编码器模式，PUSH 用 PB0） */
#ifndef __ENCODER_H
#define __ENCODER_H

#include <stdint.h>

void    Encoder_Init(void);
int8_t  Encoder_ReadStep(void);   /* >0 顺时针一步；<0 逆时针一步；0 无 */
void    Encoder_Update(void);     /* 每个 tick 调一次：按键消抖采样 */
uint8_t Encoder_ButtonDown(void); /* 消抖后的稳定电平：1 = 按下 */

#endif /* __ENCODER_H */
