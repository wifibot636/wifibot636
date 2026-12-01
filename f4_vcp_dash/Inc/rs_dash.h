#ifndef RS_DASH_H
#define RS_DASH_H

#include <stdint.h>
#include "lcd.h"

/* RS 皮肤：奥迪 RS 风格“曲棍球棍”形转速带仪表。
 *   - 竖段：0..4000rpm（左下向上）
 *   - 横段：4000..8000rpm（拐角后向右，6300 之后为红区）
 *   - 中央大车速、右侧大挡位、顶部换挡灯
 */
typedef struct {
    uint16_t kmh;
    uint16_t rpm;
    uint8_t  gear;
    uint8_t  fuel;
    uint8_t  turn;
    uint8_t  blink;
    uint8_t  warn;
    uint8_t  brake;
    uint8_t  th_pct;
    uint32_t odo;
} rs_view_t;

void Rs_Init(lcd *plcd);          /* 只记录屏幕对象，不清屏 */
void Rs_Standby(void);            /* 灰暗待机页 */
void Rs_PowerOn(void);            /* 亮屏 + 指针扫表 */
void Rs_PowerOff(void);           /* 指针回落 + 擦成待机 */
void Rs_Tick(const rs_view_t *v, uint32_t now);
void Rs_OverlayTop(void);         /* 速度线覆盖后，重绘顶部装饰（换挡灯/转向/警告/徽标） */

#endif /* RS_DASH_H */
