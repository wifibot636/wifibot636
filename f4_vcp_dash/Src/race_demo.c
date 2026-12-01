/* race_demo.c -- 程序化赛车游戏 demo v0（task-18）
 *
 * 画面：320x172 黄昏 A 风格（程序化，不存整帧图、不加外部 Flash）
 *   - 静态层（开机 1s 内逐带扫出，只画一次）：天空渐变 + 太阳光晕 + 两层远山
 *   - 动态层（每帧重画）：道路（透视 + 曲率偏移 + 虚线/路肩）、3 辆 AI 车、座舱 HUD
 * 渲染：按 8 行横带填 static uint16_t strip[320*8]，像素按 RGB565 先做 CSW
 *       字节交换，再 lcd_set_address + lcd_write_bulk（与 dashboard.c 的
 *       cv_flush 同口径），不分配整帧缓冲。
 * 输入：PA6/PA7 = 编码器 A/B（GPIO 正交轮询，避开 encoder.c 的 200ms 输出锁定），
 *       PB0 = 油门（按住接地）、PC13 = 刹车（按住接地）。
 * 玩法：油门加速 / 阻力 / 刹车减速；编码器 1 格 = 12° 转向，满舵 ±180°，
 *       平滑限速；转向改变横向位置，出路面/追尾会减速；HUD 5x7 数字 + rpm 条 + 换挡灯。
 *
 * 仅 RACE=on 时编入（-DRACE_DEMO）；默认构建不引用本文件任何符号。
 */

#include "main.h"

#ifdef RACE_DEMO

#include "spi.h"
#include "lcd.h"
#include "usbd_cdc_if.h"
#include "race_demo.h"
#include "board_config.h"
#include "audio_engine.h"

#include <math.h>
#include <string.h>

/* ---- 屏幕几何 -------------------------------------------------------------- */
#define RW            320
#define RH            172
#define HORIZON       64
#define ROAD_BOTTOM   118                        /* v1b：道路只画到 y=118，下面被仪表台覆盖 */
#define ROAD_ROWS     (ROAD_BOTTOM - HORIZON)    /* 54 行 */
#define PERS_ROWS     54.0f                      /* v1b：透视基准与可见路面行数一致 */
#define BAND_H        8
#define TITLE_MS      1000U

/* ---- v1d：帧率优化 / 性能统计 ---------------------------------------------- */
#define RACE_BOTTOM_ROWS   (RH - ROAD_BOTTOM)             /* 54 行仪表台静态区 */
#define RACE_CL_X0         28
#define RACE_CL_X1         291
#define RACE_CL_W          (RACE_CL_X1 - RACE_CL_X0 + 1)  /* 264 */
#define RACE_CL_Y0         122
#define RACE_CL_Y1         171
#define RACE_CL_H          (RACE_CL_Y1 - RACE_CL_Y0 + 1)  /* 50 */
#define RACE_OBJ_MAX       16
#define RACE_DYN_TOP       16U      /* v1e：动态区从 y=16 起（天空带允许画电线杆） */
#define RACE_POLE_SPACING  32.0f
#define RACE_POST_SPACING  15.0f
#define RACE_BUSH_SPACING  26.0f
#define RACE_GUARD_SPACING 34.0f
#define RACE_SEAM_SPACING  20.0f
#define RACE_SPEEDLINE_KMH 120.0f
#define RACE_SKY_BANDS     6        /* v1h：(HORIZON - RACE_DYN_TOP)/BAND_H = (64-16)/8 */

/* ---- 输入 / 车辆参数 ------------------------------------------------------- */
#define RACE_STEER_STEP_DEG   8           /* v2b：编码器 1 格 = 8°（点按累加） */
#define RACE_STEER_MAX_DEG    180
/* 需求“8~15 单位/秒平滑”：取 1 单位 = 1 格 = 12°，12 单位/秒 -> 144°/s */
#define RACE_STEER_SLEW_DPS   240.0f      /* v2b：实际角以 240°/s 追目标（12° 瞬时跳变太猛） */
#define RACE_ACCEL_MS2        9.0f
#define RACE_BRAKE_MS2        14.0f
#define RACE_MAX_SPEED_MS     55.0f       /* ≈198 km/h */
#define RACE_CAR_HALF_LIMIT   1.55f
#define RACE_FRAME_MS         30U         /* 渲染节流 ≈33fps 上限（实测受 SPI 带宽限制） */

/* ==== v2a：碰撞 / 出界 / 护栏 / 比赛状态（v2b 前的最小实现） =============== */
#define RACE_HIT_DIST_M        2.40f      /* v2e3：前向 <2.4m 才算撞（车身接触） */
#define RACE_HIT_LANE          0.30f      /* v2e3：横向 ±0.30 路宽才判重叠（擦身不算） */
#define RACE_HIT_COOL_MS       900U       /* v2e3：减速/日志全局冷却 900ms */
#define RACE_HIT_SPEED_MUL     0.86f      /* v2e3：推挤轻罚（-14%） */
#define RACE_HIT_REHIT_MS      2500U      /* v2e3：同一台 AI 2.5s 内不重复判撞 */
#define RACE_HIT_LANE_PUSH     0.15f      /* v2e3：撞后 AI 立即横移 0.15 路宽 */
#define RACE_HIT_SIDE_PUSH     0.05f      /* v2e3：侧撞双方各推 0.05 */
#define RACE_HIT_BOOST_MS      1200U      /* v2e3：AI 让开加速持续 1.2s */
#define RACE_HIT_BOOST_MS2     4.0f       /* v2e3：AI 让开加速 +4 m/s */
#define RACE_WALL_COOL_MS      500U
#define RACE_WALL_SPEED_MUL    0.72f
/* v2b：护栏防连撞 / 脱困辅助 */
#define RACE_WALL_RECOIL_X     1.20f      /* 撞后 x 置回 ±1.20（内侧） */
#define RACE_WALL_RECOIL_VMS   0.60f      /* 横向速度反向 -0.6 m/s 向内 */
#define RACE_WALL_ASSIST_MS    300U       /* 向心转向辅助时长 */
#define RACE_WALL_LOWSPD_KMH   25.0f      /* 低于该车速贴墙只减速不弹 */
#define RACE_OFF_RECOVER_X     0.95f      /* 回到路面判据 |x|<0.95 */
#define RACE_OFF_RECOVER_MS    500U       /* 持续 0.5s 才清出界标志 */
#define RACE_OFF_PULL_MIN_MS   0.60f      /* 出界持续向心辅助下限 m/s */
#define RACE_OFF_PULL_MAX_MS   0.90f      /* 出界持续向心辅助上限 m/s */
#define RACE_STEER_HISPD_KMH   120.0f     /* 高速转向增益折减阈值 */
#define RACE_STEER_HISPD_GAIN  0.60f      /* 高速横向增益 */
/* v2c：AI 性格（careful / aggressive / rubber-band） */
#define RACE_AI_CAREFUL        0U
#define RACE_AI_AGGRESSIVE     1U
#define RACE_AI_RUBBER         2U
#define RACE_AI_SPD_CAREFUL    16.0f      /* m/s 基准车速 */
#define RACE_AI_SPD_AGGRESSIVE 25.0f
#define RACE_AI_SPD_RUBBER     19.0f
#define RACE_AI_LANE_MIN_MS    2500U
#define RACE_AI_LANE_MAX_MS    5200U
/* v2e：AI 世界里程 / 平滑变道 / 车型 / 跟车 */
#define RACE_AI_LANE_VMAX      0.42f      /* 变道横向速度上限（路宽单位/s） */
#define RACE_AI_LANE_ACC       1.10f      /* 变道横向加速度上限（路宽单位/s^2） */
#define RACE_AI_SPAWN_MIN_M    250.0f     /* 玩家前方生成距离下限 m */
#define RACE_AI_SPAWN_RND_M    150.0f
#define RACE_AI_RECYCLE_M      (-40.0f)   /* 落后玩家该距离则回收 */
#define RACE_AI_CULL_M         100.0f     /* v2e2：视距画到 100m（与雾混，避免 45m 凭空冒车） */
#define RACE_AI_FOLLOW_M       9.0f       /* 跟车距离 */
#define RACE_AI_KIND_SEDAN     0U
#define RACE_AI_KIND_TRUCK     1U
/* v2e2：分车道速度带（内/中/外）与弱橡皮筋 */
#define RACE_AI_SPD_INNER_MIN  28.0f
#define RACE_AI_SPD_INNER_MAX  38.0f
#define RACE_AI_SPD_MID_MIN    22.0f
#define RACE_AI_SPD_MID_MAX    30.0f
#define RACE_AI_SPD_OUTER_MIN  18.0f
#define RACE_AI_SPD_OUTER_MAX  24.0f
#define RACE_AI_RUBBER_K       0.12f      /* 弱橡皮筋：目标速度最多 ±12% */
#define RACE_AI_APPROACH_M     25.0f      /* v2e3：玩家在 AI 后 25m 内 -> AI 主动让道 */
#define RACE_AI_BLOCK_M        10.0f      /* <10m 无路 -> BLOCKED */
#define RACE_AI_BLOCK_DECEL    4.0f       /* 被挡减速 m/s^2 */
/* v2e3 D：AI 目标速度 = clamp(系数 × 玩家速度, 18, 36)，保证 4~10m/s 超车差 */
#define RACE_AI_F_CAREFUL      0.92f
#define RACE_AI_F_AGGRESSIVE   0.94f
#define RACE_AI_F_RUBBER       0.96f
#define RACE_AI_SPD_MIN_MS     18.0f
#define RACE_AI_SPD_MAX_MS     42.0f
#define RACE_AI_AHEAD_F        1.00f      /* 落后时贴住玩家速度（弱橡皮筋），>120m 再提速追 */
#define RACE_AI_YIELD_SPEED_D  3.0f       /* 玩家接近速度 >3m/s 才让道 */
#define RACE_AI_YIELD_DECEL    2.0f       /* 两侧被堵：-2m/s² 让玩家从内侧过 */
/* v2e2：逐米曲率表 + 逐行曲率积分（1m int8，±0.85 -> ±85） */
#define RACE_CURVE_TAB_LEN     2048
#define RACE_CURVE_OFF_N       401        /* v2e3：0..400m 逐米曲率积分（针孔行距离用） */
#define RACE_CURVE_MAX_M       400.0f
#define RACE_CURVE_K           0.00005f   /* v2e3：tab(±85) -> 曲率 1/m */
/* v2e3 F：真实针孔投影（F=200px·m 焦距；眼高 1.30m；路半宽 5.40m；车 1.8×1.5m） */
#define RACE_PROJ_F            200.0f
#define RACE_EYE_H_M           1.30f
#define RACE_ROAD_HALF_M       5.40f
#define RACE_CAR_W_SEDAN_M     1.80f
#define RACE_CAR_H_SEDAN_M     1.50f
#define RACE_CAR_W_TRUCK_M     2.50f
#define RACE_CAR_H_TRUCK_M     2.60f
#define RACE_OBJ_CULL_M        120.0f     /* 物件可见距离 m */
#define RACE_OBJ_NEAR_M        4.4f       /* 物件近裁剪 m */
/* v2e5：AI 近场尺寸上限 / LOD / 近剔除 / 淡出 */
#define RACE_CAR_MAX_W_PX      112.0f     /* 屏幕车宽上限（约 1/3 屏宽） */
#define RACE_CAR_MAX_H_PX      52.0f      /* 屏幕车高上限 */
#define RACE_AI_NEAR_CULL_M    3.2f       /* <3.2m 直接不画（防贴脸占屏） */
#define RACE_CAR_FADE_M        5.5f       /* <5.5m 开始与路面淡出 */
#define RACE_CAR_LOD_NEAR_M    8.0f       /* <8m 加细节 */
#define RACE_CAR_LOD_FAR_M     25.0f      /* >25m 保持简化块 */
/* v2c：粒子（火花/胎烟，上限小，保证 draw_us 不上升） */
#define RACE_SPARK_MAX         12U
#define RACE_SMOKE_MAX         16U
/* v2e4：绝对里程名次 / 落后追赶 / 套圈判定 */
#define RACE_AI_CATCHUP_DIST   120.0f    /* 落后玩家 >120m 提速追赶 */
#define RACE_AI_CATCHUP_SPD_D  3.0f      /* 追赶目标 = 玩家速度 + 3 */
#define RACE_AI_CATCHUP_MAX    42.0f     /* 追赶速度上限 */
#define RACE_AI_LAP_GAP        1500.0f   /* 落后 >1500m 视为被套圈 */
#define RACE_AI_LAP_SPAWN      300.0f    /* 被套圈后回到玩家前方 300m */
/* v2e4：名次横幅滑入/停留/滑出（共 1250ms） */
#define RACE_BANNER_IN_MS      150U
#define RACE_BANNER_HOLD_MS    900U
#define RACE_BANNER_OUT_MS     200U
#define RACE_BANNER_MS         (RACE_BANNER_IN_MS + RACE_BANNER_HOLD_MS + RACE_BANNER_OUT_MS)
/* v2c：音效钩子（AUDIO_ENGINE=1 时接声浪引擎；否则空宏，零尺寸增量） */
#define RACE_AE_CRASH          1U
#define RACE_AE_OFFTRACK       2U
#define RACE_AE_FINISH         3U
#define RACE_AE_OVERTAKE       4U
#if (AUDIO_ENGINE != 0)
static void race_audio_hook_event(uint8_t ev)
{
    switch (ev)
    {
    case RACE_AE_CRASH:    AudioEngine_PostEvent(AUDIO_EV_POP,   30000U); break;
    case RACE_AE_OFFTRACK: AudioEngine_PostEvent(AUDIO_EV_POP,   24000U); break;
    case RACE_AE_FINISH:   AudioEngine_PostEvent(AUDIO_EV_THUNK, 26000U); break;
    case RACE_AE_OVERTAKE: AudioEngine_PostEvent(AUDIO_EV_TICK,  12000U); break;
    default: break;
    }
}
#define race_audio_hook_engine(rpm, kmh) ((void)0)
#else
#define race_audio_hook_engine(rpm, kmh) ((void)0)
#define race_audio_hook_event(ev)        ((void)0)
#endif
#define RACE_OFF_LIMIT_MS      2000U      /* 连续出界 >2s 触发一次惩罚 */
#define RACE_OFF_MAX_MS        30.0f      /* 草地限速 108km/h */
#define RACE_OFF_DRAG_MS2      4.5f       /* 草地额外阻力 */
#define RACE_OFF_GRIP          0.55f      /* 草地抓地/加速折减 */
#define RACE_OFF_PEN_MUL       0.85f      /* 出界惩罚减速 */
#define RACE_OFF_PULL_MS       800U       /* 惩罚回正拉拽时长（渐变不瞬移） */
#define RACE_ST_MENU           0U         /* v2b 状态机预留：MENU/COUNTDOWN/RACE/FINISH */
#define RACE_ST_COUNTDOWN      1U
#define RACE_ST_RACE           2U
#define RACE_ST_FINISH         3U

/* v2b：比赛流程 */
#define RACE_LAP_M             1500.0f    /* 每圈 1500m = 3 个 500m 检查点 */
#define RACE_CP_M              500.0f     /* 检查点间距 */
#define RACE_LAPS              3U         /* 3 圈制 */
#define RACE_CP_PER_LAP        3U
#define RACE_MENU_HOLD_MS      800U       /* MENU 长按点火键(PC13) 800ms 进入倒计时 */
#define RACE_COUNTDOWN_MS      3000U      /* 3-2-1 各 1s，随后 GO */
#define RACE_GO_MS             800U       /* GO 大字显示时长 */
#define RACE_POS_MAX           4U         /* 3 台 AI + 玩家 */

/* v2d：山丘层 / 相机横移 / 出界体感 / 转向自动回中 */
#define RACE_HILL_TOP          30         /* 山丘层顶端（y=30..HORIZON） */
#define RACE_HILL_OFF_Q        10         /* 山丘视差量化 px */
#define RACE_CENTER_IDLE_MS    700U       /* 手动转向松手 700ms 后开始回中 */
#define RACE_CENTER_DPS        90.0f      /* 回中速率 90°/s（控制手感层） */

/* ---- v1c 自动驾驶（默认开启，按键/编码器可手动接管） ---------------------- */
#ifndef RACE_AUTO_DRIVE
#define RACE_AUTO_DRIVE       1           /* 0=纯手动；1=上电自动演示 */
#endif
#define RACE_AUTO_VMIN_MS     25.0f       /* 目标车速下限 90 km/h */
#define RACE_AUTO_VMAX_MS     55.0f       /* 目标车速上限 198 km/h */
#define RACE_AUTO_THR_BAND_MS (3.0f / 3.6f)   /* 高出目标 3km/h 松油（防抖） */
#define RACE_AUTO_BRK_KMH     10.0f       /* 高出目标 10km/h 合成刹车 */
#define RACE_AUTO_ENC_IDLE_MS 3000U       /* 编码器 3s 内有动作即视为手动 */
#define RACE_AUTO_IDLE_MS     5000U       /* 手动后 5s 无输入回 auto */
#define RACE_AUTO_ENC_WIN_MS  500U        /* v2b：500ms 内 ≥2 格才接管 */
#define RACE_AUTO_ENC_MIN     2U          /* v2b：最小格数 */
#define RACE_AUTO_STEER_K     200.0f      /* 横向 P 增益：度/路宽单位 */

/* ---- RGB565 与 CSW 字节交换 ------------------------------------------------ */
#define RGB565(rgb) ((uint16_t)(((((uint32_t)(rgb) >> 19) & 0x1FU) << 11) | \
                                 ((((uint32_t)(rgb) >> 10) & 0x3FU) << 5)  | \
                                 ((((uint32_t)(rgb) >> 3)  & 0x1FU))))
#define CSW16(c) ((uint16_t)((((uint16_t)(c)) << 8) | (((uint16_t)(c)) >> 8)))
#define C(rgb)   CSW16(RGB565(rgb))

/* 纯 RGB565（用于混色）；带 CSW 的常量（用于直接写屏） */
static const uint16_t S_SKY_STOP[9] = {
    RGB565(0x0E1230), RGB565(0x1B2150), RGB565(0x3A2A5E),
    RGB565(0x6B3570), RGB565(0xB04A63), RGB565(0xE0674F),
    RGB565(0xF58A52), RGB565(0xFFB36B), RGB565(0xFFD9A0)
};
static const uint16_t P_SUN        = RGB565(0xFFF3D6);
static const uint16_t P_FOG        = RGB565(0xE08A6A);
static const uint16_t P_GRASS_FAR  = RGB565(0x2A3320);
static const uint16_t P_GRASS_NEAR = RGB565(0x4A5A3A);
static const uint16_t P_ROAD_FAR   = RGB565(0x33333B);
static const uint16_t P_ROAD_NEAR  = RGB565(0x3A3A42);
static const uint16_t P_SHOULDER_R = RGB565(0xC2543E);
static const uint16_t P_SHOULDER_W = RGB565(0xE4DAC6);

static const uint16_t C_MTN_FAR   = C(0x2A1F3E);
static const uint16_t C_MTN_NEAR  = C(0x3A2B4A);
static const uint16_t C_SUN_CSW   = C(0xFFF3D6);
static const uint16_t C_LINE      = C(0xE4DAC6);
static const uint16_t P_TAIL      = RGB565(0xFF2020);
static const uint16_t C_LED_OFF   = C(0x26262E);
static const uint16_t C_LED_GREEN = C(0x40E070);
static const uint16_t C_LED_AMBER = C(0xFFC030);
static const uint16_t C_LED_RED   = C(0xFF3030);
static const uint16_t P_CAR_BODY  = RGB565(0x191B21);  /* v1b：深色车身（P_ 为雾混用 RGB565） */
static const uint16_t P_CAR_WIN   = RGB565(0x343A46);  /* 后窗/顶棚 */
static const uint16_t C_CAR_SHAD  = C(0x0C0D10);   /* 车底阴影 */

/* ---- 座舱 A 配色（task-19；数值来自任务书 RGB） ----------------------------- */
static const uint16_t C_ROOF      = C(0x0C0D10);   /* 车顶内衬 (12,13,16) */
static const uint16_t C_ROOF_EDGE = C(0x1E1F25);   /* 车顶收边 (30,31,37) */
static const uint16_t C_APILLAR   = C(0x0A0B0E);   /* A 柱 (10,11,14) */
static const uint16_t C_APILLAR_H = C(0x2E3039);   /* A 柱内侧高光 (46,48,57) */
static const uint16_t C_MIRROR_O  = C(0x0E0F13);   /* 后视镜框 (14,15,19) */
static const uint16_t C_MIRROR_G  = C(0x202830);   /* 后视镜面 (32,40,48) */
static const uint16_t C_DASHBOARD = C(0x14151A);   /* 仪表台 (20,21,26) */
static const uint16_t C_DASH_TOP1 = C(0x34363F);   /* 台面顶沿亮 (52,54,63) */
static const uint16_t C_DASH_TOP2 = C(0x1E2027);   /* 台面顶沿暗 (30,32,39) */
static const uint16_t C_GLASS_F   = C(0x2E313A);   /* 仪表屏描边 (46,49,58) */
static const uint16_t C_PANEL     = C(0x0A0B0F);   /* 仪表集成屏底色 (10,11,15) */
static const uint16_t C_TACH_RING = C(0x545866);   /* 圆表外圈 (84,88,102) */
static const uint16_t C_TACH_WHITE= C(0xEEF0F6);   /* 表盘白 (238,240,246) */
static const uint16_t C_TACH_RED  = C(0xD83A2E);   /* 表盘红区 (216,58,46) */
static const uint16_t C_TICK_RED  = C(0xE03C30);   /* 红刻度 (224,60,48) */
static const uint16_t C_TICK_DIM  = C(0xD8DAE2);   /* 白刻度 */
static const uint16_t C_LABEL     = C(0x484C54);   /* 小字标签 (72,76,84) */
static const uint16_t C_STAR      = C(0xC8CCDA);   /* 黄昏天顶星星 */
static const uint16_t C_WHEEL     = C(0x18191F);   /* 方向盘 (24,25,31) */
static const uint16_t C_WHEEL_HI  = C(0x282A34);   /* 方向盘内高光 (40,42,52) */

/* v1d/v1e：路边参照物 / 路面接缝 / 速度线 */
static const uint16_t C_POLE      = C(0x2A2C33);   /* 电线杆柱身（暗色剪影，衬托夕阳） */
static const uint16_t C_POLE_ARM  = C(0x3A3D46);   /* 电线杆横担 */
static const uint16_t C_POST      = C(0xF0ECE0);   /* 反光柱白段（v1e 提亮） */
static const uint16_t C_POST_RED  = C(0xE0483C);   /* 反光柱红段（v1e 提亮） */
static const uint16_t C_BUSH      = C(0x2C3626);   /* 灌木 */
static const uint16_t C_GUARD     = C(0x6A7078);   /* 护栏横梁/立柱（v1e 提亮） */
static const uint16_t C_SEAM      = C(0x101014);   /* 路面横向接缝（v1e 加深） */
static const uint16_t C_SPEEDLINE = C(0xE8E8F0);   /* 高速近场速度线 */
static const uint16_t C_DUST      = C(0x8A7048);   /* v2a：出界尘土粒子 */
static const uint16_t C_DUST2     = C(0xC0A26A);   /* v2a：尘土亮斑 */
static const uint16_t C_VEIL      = C(0x14151B);   /* v2c：文字底框（深色实心底带） */
static const uint16_t C_SPARK     = C(0xFFE08A);   /* v2c：火花（亮黄） */
static const uint16_t C_SPARK2    = C(0xFF7030);   /* v2c：火花（橙红） */
static const uint16_t C_SMOKE     = C(0xA8A8B0);   /* v2c：漂移胎烟 */
static const uint16_t C_SMOKE2    = C(0x6E6E78);   /* v2c：胎烟暗部 */
static const uint16_t C_CLOUD     = C(0xE8A98A);   /* v2c：云带（黄昏暖色） */
static const uint16_t C_HILL_FAR  = C(0x3A2E4A);   /* v2d：远景山丘（雾化暗紫） */
static const uint16_t C_HILL_NEAR = C(0x4A3A52);   /* v2d：近景山丘（暗紫褐） */
static const uint16_t C_DIRT      = C(0x6A5438);   /* v2d：出界土路/裸土 */

/* ---- 5x7 数字字模（每行 5 位，bit4 在左） --------------------------------- */
static const uint8_t FONT5X7[10][7] = {
    {0x0E, 0x11, 0x13, 0x15, 0x19, 0x11, 0x0E}, /* 0 */
    {0x04, 0x0C, 0x04, 0x04, 0x04, 0x04, 0x0E}, /* 1 */
    {0x0E, 0x11, 0x01, 0x02, 0x04, 0x08, 0x1F}, /* 2 */
    {0x1F, 0x02, 0x04, 0x02, 0x01, 0x11, 0x0E}, /* 3 */
    {0x02, 0x06, 0x0A, 0x12, 0x1F, 0x02, 0x02}, /* 4 */
    {0x1F, 0x10, 0x1E, 0x01, 0x01, 0x11, 0x0E}, /* 5 */
    {0x06, 0x08, 0x10, 0x1E, 0x11, 0x11, 0x0E}, /* 6 */
    {0x1F, 0x01, 0x02, 0x04, 0x08, 0x08, 0x08}, /* 7 */
    {0x0E, 0x11, 0x11, 0x0E, 0x11, 0x11, 0x0E}, /* 8 */
    {0x0E, 0x11, 0x11, 0x0F, 0x01, 0x02, 0x0C}  /* 9 */
};

/* ---- 3x5 小字模（座舱仪表的 RPM / km/h / GEAR 标签） ----------------------- */
#define SMALL_R 0
#define SMALL_P 1
#define SMALL_M 2
#define SMALL_K 3
#define SMALL_m 4
#define SMALL_S 5   /* '/' */
#define SMALL_H 6
#define SMALL_G 7
#define SMALL_E 8
#define SMALL_A 9
#define SMALL_SP 10
static const uint8_t FONT3X5[11][5] = {
    {6, 5, 6, 5, 5},   /* R */
    {6, 5, 6, 4, 4},   /* P */
    {5, 7, 7, 5, 5},   /* M */
    {4, 5, 6, 5, 5},   /* k */
    {5, 7, 7, 5, 5},   /* m */
    {1, 1, 2, 4, 4},   /* / */
    {4, 4, 6, 5, 5},   /* h */
    {6, 4, 5, 5, 3},   /* G */
    {7, 4, 6, 4, 7},   /* E */
    {2, 5, 7, 5, 5},   /* A */
    {0, 0, 0, 0, 0}    /* 空格 */
};

static const uint16_t SHIFT_LED_RPM[7] = { 3600, 4000, 4400, 4800, 5200, 5600, 6000 };
static const float    RACE_CAR_LANES[3] = { -0.62f, 0.06f, 0.55f };

/* ---- 状态 ------------------------------------------------------------------ */
static lcd *s_lcd;

/* 8 行横带缓冲：320*8 像素，已做 CSW */
static uint16_t s_strip[RW * BAND_H];

/* v1d：仪表台静态区缓存（y=118..171 全宽）。每帧 memcpy 回填，避免重画座舱/圆表 */
static uint16_t s_bottom_bg[RACE_BOTTOM_ROWS][RW];

/* v1d：路边参照物（世界坐标滚动，环形复用，<= RACE_OBJ_MAX 个） */
enum { OBJ_POLE = 0, OBJ_POST, OBJ_BUSH, OBJ_SEAM, OBJ_GUARD };
typedef struct {
    uint8_t type;
    uint8_t side;      /* 0=左 1=右 */
    float   dist;      /* 前方距离 m */
} road_obj_t;
static road_obj_t s_objs[RACE_OBJ_MAX];
static uint8_t    s_obj_n;

/* v1e：天际带脏区（本带对象实际写入的 x 范围；无对象则跳过推屏） */
static int s_dirty_x0 = RW;
static int s_dirty_x1 = -1;
/* v1h：每条天空带上一次的脏区；推屏用 本帧∪上一帧 的并集，
 * 否则对象移走后，旧位置不会被当前脏区覆盖 -> 屏上留下规则竖条残影。 */
static int s_sky_prev_x0[RACE_SKY_BANDS] = {RW, RW, RW, RW, RW, RW};
static int s_sky_prev_x1[RACE_SKY_BANDS] = {-1, -1, -1, -1, -1, -1};

/* v1d：性能统计（DWT） */
static uint8_t  s_spi_ok;          /* 最后一次 HAL_SPI_Init 返回值 */
static uint32_t s_prof_cnt;        /* 动态帧序号（前 3 帧打剖析） */
static uint32_t s_prof_frames;     /* 本秒帧数 */
static uint32_t s_prof_draw_cyc;   /* 本秒累计绘制周期 */
static uint32_t s_prof_spi_cyc;    /* 本秒累计 SPI 周期 */
static uint32_t s_prof_px;         /* 本秒累计写入像素 */
static uint32_t s_prof_bands;      /* 本秒累计横带数 */
static uint32_t s_prof_err;        /* 本秒 SPI 错误码次数 */
static uint32_t s_prof_max_ms;     /* 本秒最大帧间隔 ms（算 min fps） */
static uint32_t s_prof_wait_cyc;    /* v1f：本秒累计 DMA 等待周期 */

/* ==== v1f：SPI DMA 双缓冲 + 启动自检 ================================= */
static uint16_t s_dma_buf[2][RW * BAND_H];   /* 2 x 5120B ping-pong */
static DMA_HandleTypeDef hdma_spi3_tx;
static volatile uint8_t s_dma_done;
static volatile uint8_t s_dma_err;
static uint8_t s_dma_ready;
static uint8_t s_diag_printed;
static struct {
    uint32_t hclk, pclk1, pclk2, ram;
    uint16_t cr1;
    uint8_t presc, spi_ok;
    uint32_t us_blk4096, us_blk640, us_blk528, us_dma4096, us_blk4096_p4;
} s_diag;

static void race_dma_init(void);
static void race_spi_selftest(void);
/* v2b：前向声明（race_update 早于定义调用） */
static void race_game_update(float dt);
static void race_state_step(uint32_t now);
/* v2c：粒子/AI 随机数前向声明 */
static uint16_t race_rand16(void);
static void race_spark_burst(int cx, int cy, int n);
static void race_smoke_puff(int cx, int cy, int outward);
static void race_particles_update(float dt);
static void race_particles_draw(int y0, int rows);
static void race_particles_reset(void);

/* 静态层（开机只算/画一次） */
static uint16_t s_sky_plain[HORIZON];
static uint16_t s_sky_csw[HORIZON];
static uint8_t  s_mtn_far[RW];
static uint8_t  s_mtn_near[RW];

/* 动态行参数（每帧刷新，86 行） */
static uint16_t s_row_grass[ROAD_ROWS];
static uint16_t s_row_road[ROAD_ROWS];
static uint16_t s_row_shoulder[ROAD_ROWS];
static int16_t  s_row_center[ROAD_ROWS];
static int16_t  s_row_halfw[ROAD_ROWS];
static uint8_t  s_row_dash[ROAD_ROWS];

/* 输入 */
static uint8_t  s_enc_prev;       /* (A<<1)|B 上一拍 */
static int16_t  s_enc_acc;        /* 正交累计（4 计数=1 格） */
static int16_t  s_enc_steps;      /* 格数，±15 */
static int32_t  s_steer_target;   /* 度 */
static float    s_steer_s;        /* 平滑后的转向角（度） */
static uint8_t  s_thr_held;
static uint8_t  s_brk_held;

/* v1c 自动驾驶 / 手动接管 */
static uint8_t  s_auto;           /* 1=auto 演示，0=手动 */
static uint8_t  s_thr_eff;        /* 本帧生效油门（auto 合成或手动原始） */
static uint8_t  s_brk_eff;        /* 本帧生效刹车 */
#if (RACE_AUTO_DRIVE != 0)
static uint8_t  s_auto_thr;       /* auto 合成油门标志（供日志/调试） */
static float    s_auto_vt;       /* v2f4：自动目标车速（低通后，m/s） */
static float    s_pedal_frac;    /* v2f4：当前实际油门 0..1（供声浪/换挡/物理） */
static uint32_t s_input_t0;       /* 最近一次手动输入时刻 */
static uint32_t s_enc_move_t;     /* 最近编码器转动时刻 */
static int16_t  s_enc_last_steps; /* 上一帧编码器格数 */
#endif

/* 车辆 */
static float    s_speed_ms;
static float    s_car_x;          /* -1..1 在路面内 */
static float    s_dist_m;
static float    s_curve;          /* -0.9..0.9 */
/* v2e：分段曲率/路宽/AI 世界里程 */
static float    s_curve_f;        /* 低通后的曲率（无突变） */
static float    s_track_w;        /* 路宽系数 0.92~1.06 */
static float    s_track_w_tgt;
static float    s_track_w_next;   /* 下一次路宽变化里程 m */
static float    s_track_seg_start;
static float    s_track_seg_len;
static float    s_track_to;       /* 本段目标曲率 */
static float    s_hill_off_f;     /* 山丘视差低通 */
/* v2e2：逐米曲率表 + 逐行积分偏移 + AI 行为状态 */
static int8_t   s_curve_tab[RACE_CURVE_TAB_LEN];
static float    s_curve_off_tab[RACE_CURVE_OFF_N];
static uint8_t  s_car_gear_state[3];   /* 0=cruise 1=approach 2=blocked */
static int8_t   s_car_signal[3];       /* -1/0/+1 打灯方向 */
/* v2e3：每台 AI 的撞车去重 / 撞后加速让开 / 超车提示计时 */
static uint32_t s_car_hit_t[3];
static uint32_t s_car_boost_ms[3];
static uint32_t s_overtake_hint_ms;

/* AI 车 */
typedef struct {
    float world;                  /* v2e：世界绝对里程 m */
    float dist;                   /* 相对玩家距离 m（每帧由 world - s_dist_m 得到） */
    float lane;                   /* 横向 -0.7..0.7（路宽单位） */
    float lane_tgt;               /* v2e：目标横向（平滑逼近，不再瞬移） */
    float lane_v;                 /* v2e：横向速度（路宽单位/s） */
    float speed;                  /* m/s */
    float base_speed;             /* v2c：性格基准车速 m/s */
    uint32_t lane_t;              /* v2c：下次变道时刻 ms */
    uint8_t persona;              /* v2c：0=careful 1=aggressive 2=rubber */
    uint8_t kind;                 /* v2e：0=sedan 1=truck */
    uint8_t  laps;                 /* v2e4：被玩家套圈次数 */
    uint8_t  lapped;               /* v2e4：1=已被套圈（不参与名次/超车） */
} ai_car_t;
static ai_car_t s_cars[3];
static uint8_t  s_car_respawn;
static int16_t  s_car_x0[3], s_car_x1[3], s_car_ytop[3], s_car_ybot[3];

/* HUD 值 */
static uint16_t s_hud_speed;
static uint8_t  s_hud_gear;
static int16_t  s_hud_steer;
static uint16_t s_hud_rpm;

/* v2a：碰撞 / 出界 / 抖动 / 比赛状态 */
static uint32_t s_hit_n;            /* 撞击次数 */
static uint32_t s_wall_n;           /* 护栏碰撞次数 */
static uint32_t s_off_n;            /* 出界次数（每次进入草地 +1） */
static uint32_t s_hit_last_ms;
static uint32_t s_wall_last_ms;
static uint32_t s_off_t0;           /* 本次出界起始时刻 */
static uint32_t s_off_ms;           /* 连续出界时长 */
static uint32_t s_pen_pull_ms;      /* 回正拉拽剩余 ms */
static uint8_t  s_off;              /* 1=当前在草地 */
static uint8_t  s_off_pen_done;     /* 本次出界已触发惩罚（一次一罚） */
static uint32_t s_off_pen_n;        /* v2b：本局累计出界罚款次数 offn= */
static uint32_t s_off_recover_ms;   /* v2b：回路面持续计时（|x|<0.95） */
static uint32_t s_wall_assist_ms;   /* v2b：撞墙后向心辅助剩余 ms */
static float    s_lat_v;            /* v2b：横向速度估计（m/s，正=向右） */
static uint8_t  s_enc_ev_n;         /* v2b：500ms 窗口内编码器格数 */
static uint32_t s_enc_ev_t;         /* v2b：最近一格时刻 */
static uint32_t s_shake_ms;         /* 屏幕/转向抖动剩余 ms */
static int16_t  s_view_dx;          /* 世界层水平抖动偏移 px（座舱不动） */
static uint16_t s_dust_seed;        /* 尘土粒子 LFSR 种子 */
/* v2c：火花 / 漂移胎烟（HUD 层粒子，上限小） */
typedef struct {
    uint8_t  life;                 /* 剩余 ms，0=空闲 */
    uint8_t  ttl;
    int16_t  x, y;
    int8_t   vx, vy;
} race_pfx_t;
static race_pfx_t s_sparks[RACE_SPARK_MAX];
static race_pfx_t s_smoke[RACE_SMOKE_MAX];
static uint8_t  s_spark_next;
static uint8_t  s_smoke_next;
static uint16_t s_pfx_seed = 0x1D2BU;
static uint16_t s_smoke_t;
/* v2c：天空云带视差 / 名次横幅 / 结果页分段 */
static uint8_t  s_cloud_h[512];
static int      s_cloud_off;
static int      s_cloud_prev_off;
static uint8_t  s_cloud_dirty_now;    /* v2c：本帧云带是否需要整宽刷新 */
/* v2d：山丘视差层 / 转向回中 / 草地纹理 */
static uint8_t  s_hill_h_f[512];
static uint8_t  s_hill_h_n[512];
static int      s_hill_off;
static int      s_hill_prev_off;
static uint8_t  s_hill_dirty_now;
static uint32_t s_enc_idle_t;         /* 最近编码器格数变化时刻 */
static int16_t  s_enc_idle_last;
static uint16_t s_grass_dark_csw;
static uint16_t s_dirt_csw;
static uint8_t  s_banner_kind;
static uint32_t s_banner_t0;
static uint8_t  s_pos_prev;
static uint32_t s_lap_t[3];
static uint8_t  s_state;            /* v2b 状态机占位：本版恒 RACE */
static uint16_t s_lap;              /* v2b 前占位 0 */
static uint16_t s_cp;               /* 当前圈已过检查点数 0..3 */
/* v2b：比赛流程/计时/名次 */
static uint32_t s_race_t0;          /* RACE 状态开始时刻 */
static uint32_t s_lap_t0;           /* 本圈开始时刻 */
static uint32_t s_lap_ms;           /* 本圈用时 */
static uint32_t s_best_lap;         /* 最佳圈 ms（0=无） */
static uint32_t s_total_ms;         /* FINISH 总时间 */
static float    s_race_dist;        /* 总里程 m */
static float    s_lap_dist;         /* 本圈里程 m */
static uint8_t  s_cd_step;          /* 倒计时阶段：0..3（3/2/1/GO） */
static uint32_t s_cd_t0;            /* 倒计时开始时刻 */
static uint32_t s_menu_hold_t0;     /* MENU 长按起点 */
static uint8_t  s_menu_wait_release;/* FINISH 回 MENU 后需先松键 */
static uint8_t  s_prev_thr, s_prev_brk;
static uint8_t  s_car_ahead[3];     /* 上一帧 AI 是否在玩家前方（算超车） */
static uint8_t  s_car_lapped[3];    /* v2e4：AI 是否已被套圈 */
static uint32_t s_pass_n;           /* 超车次数 */
static uint32_t s_pass_by_n;        /* v2e4：被超次数 */
static uint8_t  s_pos;              /* 当前名次 1..4 */

/* 时间 / 帧率 / 标题 */
static uint8_t  s_started;
static uint32_t s_title_t0;
static uint8_t  s_title_band;
static uint32_t s_last_frame;
static uint32_t s_frame_cnt;
static uint32_t s_log_t0;
static const char *s_spi_label = "24M";

/* ---- 小工具 ---------------------------------------------------------------- */
static inline uint16_t mix565(uint16_t a, uint16_t b, uint16_t w)
{
    /* w=0 -> a，w=255 -> b（逐通道线性，重量化到 5/6/5） */
    if (w == 0U) return a;
    if (w >= 255U) return b;
    {
        uint32_t ar = (a >> 11) & 0x1FU, ag = (a >> 5) & 0x3FU, ab = a & 0x1FU;
        uint32_t br = (b >> 11) & 0x1FU, bg = (b >> 5) & 0x3FU, bb = b & 0x1FU;
        uint32_t r = (ar * (255U - w) + br * w) / 255U;
        uint32_t g = (ag * (255U - w) + bg * w) / 255U;
        uint32_t bl = (ab * (255U - w) + bb * w) / 255U;
        return (uint16_t)((r << 11) | (g << 5) | bl);
    }
}

static inline int clampi(int v, int lo, int hi)
{
    if (v < lo) return lo;
    if (v > hi) return hi;
    return v;
}

/* ---- 硬件初始化 ------------------------------------------------------------ */
static void race_spi_fast_init(void)
{
    /* APB1 = 48MHz：presc=2 -> 24Mbit/s，presc=4 -> 12Mbit/s */
#if (RACE_SPI_PRESC == 2)
    hspi3.Init.BaudRatePrescaler = SPI_BAUDRATEPRESCALER_2;
    s_spi_label = "24M";
#elif (RACE_SPI_PRESC == 4)
    hspi3.Init.BaudRatePrescaler = SPI_BAUDRATEPRESCALER_4;
    s_spi_label = "12M";
#else
#error "RACE_SPI_PRESC 只能是 2（24Mbit）或 4（12Mbit）"
#endif
    s_spi_ok = (uint8_t)HAL_SPI_Init(&hspi3);
    if (s_spi_ok != (uint8_t)HAL_OK) {
        Error_Handler();
    }
    race_dma_init();   /* v1f：SPI3_TX = DMA1 Stream5 Channel0 */
}

static void race_gpio_init(void)
{
    GPIO_InitTypeDef gpio = {0};

    __HAL_RCC_GPIOA_CLK_ENABLE();
    __HAL_RCC_GPIOB_CLK_ENABLE();
    __HAL_RCC_GPIOC_CLK_ENABLE();

    /* PA6/PA7 = 编码器 A/B，上拉输入（MX_GPIO_Init 里是 Analog） */
    gpio.Pin   = GPIO_PIN_6 | GPIO_PIN_7;
    gpio.Mode  = GPIO_MODE_INPUT;
    gpio.Pull  = GPIO_PULLUP;
    gpio.Speed = GPIO_SPEED_FREQ_LOW;
    HAL_GPIO_Init(GPIOA, &gpio);

    /* PB0 = 油门按钮（按下接地） */
    /* v2d：按键映射来自 board_config.h（DEV: PC13 油门 / PB0 刹车；
     *      FORMAL: PB10 油门 / PB14 刹车）。PA8 模式键两边都初始化。 */
    gpio.Pin = KM_THR_PIN;
    HAL_GPIO_Init(KM_THR_PORT, &gpio);
    gpio.Pin = KM_BRK_PIN;
    HAL_GPIO_Init(KM_BRK_PORT, &gpio);
    gpio.Pin = KM_MODE_PIN;
    HAL_GPIO_Init(KM_MODE_PORT, &gpio);

    /* PC13 = 刹车按钮（按下接地） */
    gpio.Pin = GPIO_PIN_13;
    HAL_GPIO_Init(GPIOC, &gpio);

    s_enc_prev = (uint8_t)(((HAL_GPIO_ReadPin(GPIOA, GPIO_PIN_6) == GPIO_PIN_SET) ? 2U : 0U) |
                           ((HAL_GPIO_ReadPin(GPIOA, GPIO_PIN_7) == GPIO_PIN_SET) ? 1U : 0U));
}

/* ---- 静态层构建 ------------------------------------------------------------ */
/* v2c：1~2 层可横移云带（预计算高度表，运行时按视差偏移取样） */
static void race_build_clouds(void)
{
    int x;
    for (x = 0; x < 512; x++) {
        float xx = (float)x;
        float h = 9.0f + 5.0f * sinf(xx * 0.031f) + 4.0f * sinf(xx * 0.017f + 1.7f) +
                  3.0f * sinf(xx * 0.071f + 0.4f);
        s_cloud_h[x] = (uint8_t)clampi((int)h, 0, 22);
    }
}

/* 黄昏天顶固定星星（参考图风格，确定性位置） */
#define STAR_COUNT 14U
static const uint16_t s_star_x[STAR_COUNT] = {36, 58, 80, 104, 128, 150, 176, 200, 224, 248, 272, 296, 66, 210};
static const uint8_t s_star_y[STAR_COUNT] = {12, 26,  8,  20,   6,  30,  14,  24,   9,  28,  16,  22, 34,  35};
/* v1h：星星按行预分组（每行最多 2 颗），race_draw_sky_row 不再逐像素扫 14 颗 */
static uint16_t s_star_row_x[HORIZON][2];
static uint8_t  s_star_row_n[HORIZON];

static void race_build_sky(void)
{
    int y;

    for (y = 0; y < HORIZON; y++) {
        float p = (float)y * (8.0f / (float)(HORIZON - 1));
        int   i = (int)p;
        uint16_t f;
        if (i >= 8) { i = 7; f = 255U; }
        else { f = (uint16_t)(int)((p - (float)i) * 255.0f); }
        {
            uint16_t plain = mix565(S_SKY_STOP[i], S_SKY_STOP[i + 1], f);
            /* v2c：夜色调（轻微压暗偏紫）+ 上下暗角 */
            int dx = y - HORIZON / 2;
            uint16_t vig = (uint16_t)clampi((dx * dx * 420) / (HORIZON * HORIZON), 0, 120);
            plain = mix565(plain, C(0x120E1A), 26);
            plain = mix565(plain, C(0x000000), vig);
            s_sky_plain[y] = plain;
            s_sky_csw[y]   = CSW16(plain);
        }
    }
    race_build_clouds();

    /* v2d：两层山丘高度（位于远山之后/天空之前），视差偏移采样 */
    {
        int i;
        for (i = 0; i < 512; i++) {
            float xx = (float)i;
            float hf = 17.0f + 9.0f * sinf(xx * 0.019f) + 6.0f * sinf(xx * 0.0073f + 1.1f) +
                       3.0f * sinf(xx * 0.041f + 2.4f);
            float hn = 10.0f + 6.0f * sinf(xx * 0.027f + 0.8f) + 4.0f * sinf(xx * 0.011f + 2.9f) +
                       2.0f * sinf(xx * 0.063f + 0.3f);
            s_hill_h_f[i] = (uint8_t)clampi((int)hf, 6, 34);
            s_hill_h_n[i] = (uint8_t)clampi((int)hn, 4, 20);
        }
        s_grass_dark_csw = CSW16(mix565(P_GRASS_NEAR, RGB565(0x1A2414), 110));
        s_dirt_csw = C_DIRT;
    }

    /* 两层远山剪影高度（固定伪随机：多正弦叠加，确定性） */
    for (y = 0; y < RW; y++) {
        float xx = (float)y;
        float hf = 9.0f + 6.0f * sinf(xx * 0.045f) + 4.0f * sinf(xx * 0.017f + 1.3f) +
                   2.0f * sinf(xx * 0.110f + 0.7f);
        float hn = 5.0f + 4.0f * sinf(xx * 0.032f + 2.2f) + 2.5f * sinf(xx * 0.009f + 0.9f) +
                   1.5f * sinf(xx * 0.083f + 2.8f);
        s_mtn_far[y]  = (uint8_t)clampi((int)hf, 3, 24);
        s_mtn_near[y] = (uint8_t)clampi((int)hn, 2, 18);
    }

    /* v1h：星星按行预分组 */
    for (y = 0; y < HORIZON; y++) s_star_row_n[y] = 0U;
    for (y = 0; y < (int)STAR_COUNT; y++) {
        uint8_t yy = s_star_y[y];
        if (s_star_row_n[yy] < 2U) {
            s_star_row_x[yy][s_star_row_n[yy]] = s_star_x[y];
            s_star_row_n[yy]++;
        }
    }
}

/* ---- 输入轮询（每次 Race_Loop / 每条横带后调用） --------------------------- */
static void race_poll_inputs(void)
{
    static const int8_t QTAB[16] = {
         0, -1,  1,  0,
         1,  0,  0, -1,
        -1,  0,  0,  1,
         0,  1, -1,  0
    };
    uint8_t a = (HAL_GPIO_ReadPin(GPIOA, GPIO_PIN_6) == GPIO_PIN_SET) ? 1U : 0U;
    uint8_t b = (HAL_GPIO_ReadPin(GPIOA, GPIO_PIN_7) == GPIO_PIN_SET) ? 1U : 0U;
    uint8_t cur = (uint8_t)((a << 1) | b);
    uint8_t idx = (uint8_t)((s_enc_prev << 2) | cur);

    s_enc_prev = cur;
    /* v3：FORMAL 板 SW8 rot180 会交换 A/B 相位，按 board_config 的 ENC_DIR_SIGN 取反；
     * DEV 验证板为 +1，等效原逻辑。 */
    s_enc_acc = (int16_t)(s_enc_acc + (int16_t)(QTAB[idx] * ENC_DIR_SIGN));
    while (s_enc_acc >= 4) {
        s_enc_acc = (int16_t)(s_enc_acc - 4);
        if (s_enc_steps < 15) s_enc_steps++;
    }
    while (s_enc_acc <= -4) {
        s_enc_acc = (int16_t)(s_enc_acc + 4);
        if (s_enc_steps > -15) s_enc_steps--;
    }
    s_steer_target = (int32_t)s_enc_steps * RACE_STEER_STEP_DEG;

    /* v2d：油门/刹车按 keymap（DEV: PC13/PB0；FORMAL: PB10/PB14），全部上拉按下=低 */
    /* v2f：油门/刹车 20ms 去抖——接线接触不良/开关抖动时不再逐帧跳变 */
    {
        static uint8_t  thr_last = 1U, thr_st = 1U, brk_last = 1U, brk_st = 1U, inited = 0U;
        static uint32_t thr_t, brk_t;
        uint32_t tnow = HAL_GetTick();
        uint8_t  raw_t = (HAL_GPIO_ReadPin(KM_THR_PORT, KM_THR_PIN) == GPIO_PIN_RESET) ? 1U : 0U;
        uint8_t  raw_b = (HAL_GPIO_ReadPin(KM_BRK_PORT, KM_BRK_PIN) == GPIO_PIN_RESET) ? 1U : 0U;

        if (inited == 0U)
        {
            /* v2f2：第一次直接用实测电平，避免上电瞬间把"已按住的刹车"当成松开 */
            thr_last = raw_t; thr_st = raw_t;
            brk_last = raw_b; brk_st = raw_b;
            inited = 1U;
        }
        else
        {
            if (raw_t != thr_last) { thr_last = raw_t; thr_t = tnow; }
            else if ((uint32_t)(tnow - thr_t) >= 50U) { thr_st = raw_t; }

            if (raw_b != brk_last) { brk_last = raw_b; brk_t = tnow; }
            else if ((uint32_t)(tnow - brk_t) >= 50U) { brk_st = raw_b; }
        }

        s_thr_held = thr_st;
        s_brk_held = brk_st;

        /* v2f3：刹车钮接触不良时可能长期拉低，车就永远起不来。
         * 停车状态下连续"按住">6s 视为卡住，强制松开；等下次真正松开再恢复。 */
        {
            static uint32_t brk_t0 = 0U;
            static uint8_t  brk_force = 0U;
            if (s_brk_held == 0U)
            {
                brk_t0 = 0U;
                brk_force = 0U;
            }
            else if (brk_t0 == 0U)
            {
                brk_t0 = tnow;
            }
            else if ((brk_force == 0U) && (s_speed_ms < 0.5f) &&
                     ((uint32_t)(tnow - brk_t0) >= 6000U))
            {
                brk_force = 1U;
                usb_printf("[KEY] brake stuck >6s, force release\r\n");
            }
            if (brk_force != 0U) s_brk_held = 0U;
        }
    }
    /* v2d：手动转向自动回中——记录编码器最近动作时刻 */
    if (s_enc_steps != s_enc_idle_last) {
        s_enc_idle_last = s_enc_steps;
        s_enc_idle_t = HAL_GetTick();
    }
}

/* ---- v2e2：赛道曲率表（直道 80~160m / 弯道 缓入40+保持80~120+缓出40，反 S 由直道隔开） ---- */
static void race_curve_tab_build(void)
{
    static uint16_t seed = 0x2F17U;
    int pos = 0;
    seed = 0x2F17U;
    while (pos < RACE_CURVE_TAB_LEN) {
        int len, m, hold, sign;
        float amp;
        len = 80 + (int)(seed % 81U);
        for (m = 0; m < len && pos < RACE_CURVE_TAB_LEN; m++) s_curve_tab[pos++] = 0;
        seed = (uint16_t)(seed * 25173U + 13849U);
        {
            uint16_t r = seed % 3U;
            amp = (r == 0U) ? 0.30f : ((r == 1U) ? 0.55f : 0.85f);
        }
        sign = ((seed & 0x0100U) != 0U) ? 1 : -1;
        hold = 80 + (int)((seed >> 5) % 41U);
        for (m = 0; m < 40 && pos < RACE_CURVE_TAB_LEN; m++) {
            float k = amp * (float)m / 40.0f * (float)sign;
            s_curve_tab[pos++] = (int8_t)(k * 100.0f);
        }
        for (m = 0; m < hold && pos < RACE_CURVE_TAB_LEN; m++) {
            s_curve_tab[pos++] = (int8_t)(amp * (float)sign * 100.0f);
        }
        for (m = 0; m < 40 && pos < RACE_CURVE_TAB_LEN; m++) {
            float k = amp * (1.0f - (float)m / 40.0f) * (float)sign;
            s_curve_tab[pos++] = (int8_t)(k * 100.0f);
        }
        seed = (uint16_t)(seed * 25173U + 13849U);
    }
}

static float race_curve_at(float d)
{
    int i;
    if (d <= 0.0f) return 0.0f;
    i = (int)((s_dist_m + d)) % RACE_CURVE_TAB_LEN;
    return (float)s_curve_tab[i] * 0.01f;
}

static float race_curve_off(float d)
{
    int   i;
    float f;
    if (d <= 0.0f) return 0.0f;
    if (d >= (float)(RACE_CURVE_OFF_N - 1)) return s_curve_off_tab[RACE_CURVE_OFF_N - 1];
    i = (int)d;
    f = d - (float)i;
    return s_curve_off_tab[i] * (1.0f - f) + s_curve_off_tab[i + 1] * f;
}

/* ---- 动态行参数（每帧重算；v2e2：逐行曲率积分 + 世界距离条纹） ------------ */
static void race_prep_rows(void)
{
    int i;
    float slope = 0.0f;
    float xo = 0.0f;

    /* v2e3：按 1m 积分曲率表，得到相对玩家的横向偏移（米），供针孔投影使用 */
    for (i = 0; i < RACE_CURVE_OFF_N; i++) {
        float k = (float)s_curve_tab[(int)((s_dist_m + (float)i)) % RACE_CURVE_TAB_LEN] * RACE_CURVE_K;
        slope += k;
        xo += slope;
        s_curve_off_tab[i] = xo;
    }

    for (i = 0; i < ROAD_ROWS; i++) {
        float t = (float)i / PERS_ROWS;
        float dy = (i < 1) ? 1.0f : (float)i;              /* 行高差（像素） */
        float drow = RACE_PROJ_F * RACE_EYE_H_M / dy;       /* v2e3 针孔：行世界距离 m */
        float hw, offpx, pos, cam;
        int   center, halfw;
        uint16_t tw, grass, road, sh;

        if (drow > RACE_CURVE_MAX_M) drow = RACE_CURVE_MAX_M;
        hw = RACE_PROJ_F * RACE_ROAD_HALF_M / drow * s_track_w;
        offpx = RACE_PROJ_F * race_curve_off(drow) / drow;
        cam = RACE_PROJ_F * (s_car_x * RACE_ROAD_HALF_M) / drow;   /* 相机横移（针孔） */
        center = 160 + (int)offpx +
                 (int)((float)s_view_dx * (1.0f - t) * (1.0f - t) - cam);
        halfw = (int)(hw + 0.5f);
        pos = s_dist_m + drow;

        s_row_center[i] = (int16_t)clampi(center, 0, RW - 1);
        s_row_halfw[i]  = (int16_t)clampi(halfw, 1, RW);
        /* v2e2：条纹按世界距离（路肩 5m 周期、中线 4m 周期 2m 划），不再按 1/z 奇偶 */
        s_row_dash[i]   = (uint8_t)(((int)pos % 4) < 2);

        tw = (uint16_t)(int)(t * 255.0f);
        grass = mix565(P_GRASS_FAR, P_GRASS_NEAR, tw);
        road  = mix565(P_ROAD_FAR, P_ROAD_NEAR, tw);
        sh    = (((int)(pos / 5.0f)) & 1) ? P_SHOULDER_W : P_SHOULDER_R;

        /* v2c：夜色调 + 指数距离雾（地平线附近更浓） */
        grass = mix565(grass, C(0x0E0C14), 22);
        road  = mix565(road, C(0x0E0C14), 22);
        sh    = mix565(sh, C(0x0E0C14), 20);
        if (i < 20) {
            float k2 = 1.0f - (float)i / 20.0f;
            uint16_t fw = (uint16_t)(int)(k2 * k2 * 235.0f);
            grass = mix565(grass, P_FOG, fw);
            road  = mix565(road, P_FOG, fw);
            sh    = mix565(sh, P_FOG, fw);
        }
        s_row_grass[i]    = CSW16(grass);
        s_row_road[i]     = CSW16(road);
        s_row_shoulder[i] = CSW16(sh);
    }
}

/* ---- v2e：赛道分段曲率 / 路宽（平滑滤波，最小半径由幅值+渐变保证） ---------- */
static float race_clamp01(float v)
{
    if (v < 0.0f) return 0.0f;
    if (v > 1.0f) return 1.0f;
    return v;
}

static float race_smooth01(float u)
{
    u = race_clamp01(u);
    return u * u * (3.0f - 2.0f * u);
}

static void race_track_reset(void)
{
    int ai;
    race_curve_tab_build();
    for (ai = 0; ai < 3; ai++) {
        s_car_gear_state[ai] = 0U;
        s_car_signal[ai] = 0;
        s_car_hit_t[ai] = 0U;
        s_car_boost_ms[ai] = 0U;
    }
    s_overtake_hint_ms = 0U;
    s_curve     = 0.0f;
    s_curve_f   = 0.0f;
    s_track_w     = 1.0f;
    s_track_w_tgt = 1.0f;
    s_track_w_next = 300.0f;
    s_track_seg_start = 0.0f;
    s_track_seg_len   = 200.0f;
    s_track_to        = 0.0f;
    s_hill_off_f      = 0.0f;
    s_hill_off        = 0;
}

/* 分段：直道/弯道交替，弯道 40m 渐入渐出 + 低通 -> 不会出现突然 S 弯，隐含最小半径 */
static void race_track_update(float dt)
{
    float u, a, b, target, k;

    if (s_dist_m >= (s_track_seg_start + s_track_seg_len)) {
        uint16_t r;
        s_track_seg_start += s_track_seg_len;
        r = race_rand16();
        if (fabsf(s_track_to) > 0.05f) {
            /* 弯道之后先给一段直道 */
            s_track_to = 0.0f;
            s_track_seg_len = 150.0f + (float)(r % 140U);
        } else if ((r % 10U) < 4U) {
            s_track_to = 0.0f;
            s_track_seg_len = 120.0f + (float)(r % 160U);
        } else {
            float amp = 0.38f + (float)((r >> 1) % 30U) * 0.011f;
            s_track_to = ((r & 1U) != 0U) ? amp : -amp;
            s_track_seg_len = 120.0f + (float)((r >> 4) % 100U);
        }
    }

    u = (s_dist_m - s_track_seg_start) / s_track_seg_len;
    a = race_clamp01(u / 0.25f);
    b = race_clamp01((1.0f - u) / 0.25f);
    target = s_track_to * race_smooth01(a) * race_smooth01(b);
    k = (dt * 3.0f > 1.0f) ? 1.0f : dt * 3.0f;
    s_curve_f += (target - s_curve_f) * k;
    s_curve = s_curve_f;

    /* 路宽缓慢变化（0.92~1.06，每 250~500m 换一个目标，0.5/s 缓变） */
    if (s_dist_m >= s_track_w_next) {
        uint16_t r = race_rand16();
        s_track_w_tgt = 0.92f + (float)(r % 15U) * (0.14f / 14.0f);
        s_track_w_next = s_dist_m + 250.0f + (float)((r >> 4) % 250U);
    }
    k = (dt * 0.5f > 1.0f) ? 1.0f : dt * 0.5f;
    s_track_w += (s_track_w_tgt - s_track_w) * k;
}

/* ---- v2e：AI 车（世界里程 + 平滑变道 + 车型/跟车） -------------------------- */
static void race_cars_place(uint8_t i)
{
    float base;
    float lane;
    uint8_t tries;

    base = s_dist_m + RACE_AI_SPAWN_MIN_M +
           (float)i * 70.0f + (float)(race_rand16() % 60U);

    /* v2e3 E：至少一条空车道——优先离玩家较远的车道；
       玩家车道 ±0.35 且前方 60m 内已有 1 台则不再放入该车道。 */
    lane = RACE_CAR_LANES[(uint8_t)((2U + i) % 3U)];
    for (tries = 0U; tries < 3U; tries++) {
        uint8_t j;
        uint8_t ok = 1U;
        uint8_t in_band = 0U;
        if (fabsf(lane - s_car_x) < 0.35f) {
            for (j = 0U; j < 3U; j++) {
                if (j == i) continue;
                if ((s_cars[j].dist > 0.0f) && (s_cars[j].dist < 60.0f) &&
                    (fabsf(s_cars[j].lane - s_car_x) < 0.35f)) in_band++;
            }
            if (in_band >= 1U) ok = 0U;
        }
        for (j = 0U; j < 3U; j++) {
            if (j == i) continue;
            if ((fabsf(s_cars[j].world - base) < 30.0f) &&
                (fabsf(s_cars[j].lane - lane) < 0.30f)) { ok = 0U; break; }
        }
        if (ok != 0U) break;
        lane = RACE_CAR_LANES[(uint8_t)((i + tries + 1U) % 3U)];
    }
    if (fabsf(lane - s_car_x) < 0.30f) {
        lane = (s_car_x >= 0.0f) ? -0.62f : 0.62f;   /* 兜底：不在玩家正前方生成 */
    }

    s_cars[i].world    = base;
    s_cars[i].dist     = base - s_dist_m;
    s_cars[i].lane     = lane;
    s_cars[i].lane_tgt = lane;
    s_cars[i].lane_v   = 0.0f;
    s_cars[i].kind = (uint8_t)((i == 1U) ? RACE_AI_KIND_TRUCK : RACE_AI_KIND_SEDAN);
    {
        float lo, hi, v;
        if (lane < -0.30f)      { lo = RACE_AI_SPD_INNER_MIN; hi = RACE_AI_SPD_INNER_MAX; }
        else if (lane <= 0.30f) { lo = RACE_AI_SPD_MID_MIN;   hi = RACE_AI_SPD_MID_MAX; }
        else                    { lo = RACE_AI_SPD_OUTER_MIN; hi = RACE_AI_SPD_OUTER_MAX; }
        v = lo + (hi - lo) * ((float)(race_rand16() % 101U) / 100.0f);
        if (s_cars[i].kind == RACE_AI_KIND_TRUCK) v *= 0.88f;
        s_cars[i].base_speed = v;
        s_cars[i].speed = v;
    }
    s_cars[i].lane_t = HAL_GetTick() + RACE_AI_LANE_MIN_MS +
                       (uint32_t)(race_rand16() % 2600U);
}

static void race_cars_update(float dt)
{
    int i;
    uint32_t now = HAL_GetTick();
    float pv = s_speed_ms;

    for (i = 0; i < 3; i++) {
        float v_tgt;

        /* v2e3 D：目标速度相对玩家（clamp 0.70~0.88×玩家, 18~36 m/s） */
        {
            float f;
            if (s_cars[i].persona == RACE_AI_CAREFUL)         f = RACE_AI_F_CAREFUL;
            else if (s_cars[i].persona == RACE_AI_AGGRESSIVE) f = RACE_AI_F_AGGRESSIVE;
            else                                              f = RACE_AI_F_RUBBER;
            if (s_cars[i].kind == RACE_AI_KIND_TRUCK) f -= 0.08f;
            v_tgt = pv * f;
            if (v_tgt < RACE_AI_SPD_MIN_MS) v_tgt = RACE_AI_SPD_MIN_MS;
            if (v_tgt > RACE_AI_SPD_MAX_MS) v_tgt = RACE_AI_SPD_MAX_MS;
            if (s_cars[i].dist < 0.0f) v_tgt = pv * RACE_AI_AHEAD_F;   /* AI 落后：弱橡皮筋 */
            if (s_car_boost_ms[i] != 0U) v_tgt += RACE_HIT_BOOST_MS2;  /* 撞后让开 */
            if (v_tgt > 40.0f) v_tgt = 40.0f;
        }

        /* P0-3：同车道前车 <25m -> 打灯变道；<10m 无路 -> BLOCKED 减速 4m/s² */
        {
            uint8_t j;
            float gap = 999.0f;
            s_car_gear_state[i] = 0U;
            for (j = 0U; j < 3U; j++) {
                if (j == i) continue;
                if ((s_cars[j].dist > s_cars[i].dist) &&
                    (fabsf(s_cars[j].lane - s_cars[i].lane) < 0.30f)) {
                    float g = s_cars[j].dist - s_cars[i].dist;
                    if (g < gap) gap = g;
                }
            }
            if (gap < RACE_AI_APPROACH_M) {
                s_car_gear_state[i] = 1U;
                s_cars[i].lane_tgt = (s_cars[i].lane >= 0.0f) ? -0.62f : 0.62f;
                s_cars[i].lane_t = now + RACE_AI_LANE_MIN_MS;
                if (gap < RACE_AI_BLOCK_M) {
                    s_car_gear_state[i] = 2U;
                    v_tgt = s_cars[i].speed - RACE_AI_BLOCK_DECEL * dt;
                    if (v_tgt < 8.0f) v_tgt = 8.0f;
                }
            }
        }
        /* v2e3 C：玩家在 AI 后方 25m 内且接近 >3m/s -> 选空间大的一侧让道；
           两侧都堵 -> 减速 2m/s² 让玩家从内侧过。 */
        {
            uint8_t yielding = 0U;
            if ((s_cars[i].dist > 0.0f) && (s_cars[i].dist < RACE_AI_APPROACH_M) &&
                ((pv - s_cars[i].speed) > RACE_AI_YIELD_SPEED_D)) {
                float col_l = (s_car_x < 0.20f) ? 1.0f : 0.0f;   /* 左侧空间 */
                float col_r = (s_car_x > -0.20f) ? 1.0f : 0.0f;  /* 右侧空间 */
                uint8_t j;
                for (j = 0U; j < 3U; j++) {
                    if (j == i) continue;
                    if (fabsf(s_cars[j].dist - s_cars[i].dist) < 30.0f) {
                        if (fabsf(s_cars[j].lane + 0.62f) < 0.30f) col_l = 0.0f;
                        if (fabsf(s_cars[j].lane - 0.62f) < 0.30f) col_r = 0.0f;
                    }
                }
                if ((col_l == 0.0f) && (col_r == 0.0f)) {
                    v_tgt -= RACE_AI_YIELD_DECEL;
                    if (v_tgt < 8.0f) v_tgt = 8.0f;
                } else {
                    s_cars[i].lane_tgt = (s_car_x >= 0.0f) ? -0.62f : 0.62f;
                    s_cars[i].lane_t = now + 1200U;   /* 玩家接近期间不回玩家车道 */
                    yielding = 1U;
                }
            }
            if (s_car_gear_state[i] == 1U) {
                s_car_signal[i] = (int8_t)((s_cars[i].lane_tgt >= 0.0f) ? 1 : -1);
            } else if (yielding != 0U) {
                s_car_signal[i] = (int8_t)((s_cars[i].lane_tgt >= 0.0f) ? 1 : -1);
            } else {
                s_car_signal[i] = 0;
            }
        }

        /* v2e4：落后 >120m 提速追赶（目标=玩家+3，上限 42），直到落后 <25m */
        if ((s_cars[i].lapped == 0U) && (s_cars[i].dist < -RACE_AI_CATCHUP_DIST)) {
            v_tgt = pv + RACE_AI_CATCHUP_SPD_D;
            if (v_tgt > RACE_AI_CATCHUP_MAX) v_tgt = RACE_AI_CATCHUP_MAX;
            if (v_tgt < 8.0f) v_tgt = 8.0f;
        }
        /* 跟车：同车道前车 9m 内不超车 */
        {
            uint8_t j;
            for (j = 0U; j < 3U; j++) {
                if (j == i) continue;
                if ((s_cars[j].dist > s_cars[i].dist) &&
                    ((s_cars[j].dist - s_cars[i].dist) < RACE_AI_FOLLOW_M) &&
                    (fabsf(s_cars[j].lane - s_cars[i].lane) < 0.25f)) {
                    if (v_tgt > s_cars[j].speed) v_tgt = s_cars[j].speed;
                }
            }
        }
        {
            float adv = v_tgt - s_cars[i].speed;
            if (adv > 3.0f * dt) adv = 3.0f * dt;
            if (adv < -4.0f * dt) adv = -4.0f * dt;
            s_cars[i].speed += adv;
            if (s_cars[i].speed < 8.0f) s_cars[i].speed = 8.0f;
        }

        /* 平滑变道：目标横向 + 横向速度/加速度限幅（不再 0 帧瞬移） */
        if (now >= s_cars[i].lane_t) {
            uint8_t r = (uint8_t)(race_rand16() % 3U);
            if (s_cars[i].persona == RACE_AI_AGGRESSIVE) {
                s_cars[i].lane_tgt = RACE_CAR_LANES[r];
            } else if (s_cars[i].persona == RACE_AI_RUBBER) {
                s_cars[i].lane_tgt = (s_car_x > 0.25f) ? 0.45f :
                                     ((s_car_x < -0.25f) ? -0.45f : 0.06f);
            } else {
                s_cars[i].lane_tgt = (s_cars[i].lane >= 0.0f) ? 0.62f : -0.62f;
            }
            s_cars[i].lane_t = now + RACE_AI_LANE_MIN_MS +
                               (uint32_t)(race_rand16() % 2600U);
        }
        {
            float dx = s_cars[i].lane_tgt - s_cars[i].lane;
            float v_want = dx * 1.6f;
            float dv;
            if (v_want > RACE_AI_LANE_VMAX) v_want = RACE_AI_LANE_VMAX;
            if (v_want < -RACE_AI_LANE_VMAX) v_want = -RACE_AI_LANE_VMAX;
            dv = v_want - s_cars[i].lane_v;
            if (dv > RACE_AI_LANE_ACC * dt) dv = RACE_AI_LANE_ACC * dt;
            if (dv < -RACE_AI_LANE_ACC * dt) dv = -RACE_AI_LANE_ACC * dt;
            s_cars[i].lane_v += dv;
            s_cars[i].lane += s_cars[i].lane_v * dt;
            if (s_cars[i].lane > 0.70f) { s_cars[i].lane = 0.70f; s_cars[i].lane_v = 0.0f; }
            if (s_cars[i].lane < -0.70f) { s_cars[i].lane = -0.70f; s_cars[i].lane_v = 0.0f; }
        }

        /* 世界里程 -> 相对距离；落后 40m 回收，重新在玩家前方 250~400m 生成 */
        s_cars[i].world += s_cars[i].speed * dt;
        s_cars[i].dist = s_cars[i].world - s_dist_m;
        if (s_car_boost_ms[i] != 0U) {
            uint32_t el = (uint32_t)(dt * 1000.0f);
            if (el == 0U) el = 1U;
            s_car_boost_ms[i] = (s_car_boost_ms[i] > el) ? (s_car_boost_ms[i] - el) : 0U;
        }
        /* v2e4：不再瞬移到玩家前方。落后 >1500m（被套圈）才重新放到前方 300m，
         * 标记 LAP 后该车不参与名次/超车计数；正常 3 圈内 AI 0.92~1.00×玩家速度不会被套圈。 */
        if ((s_cars[i].lapped == 0U) && (s_cars[i].dist < -RACE_AI_LAP_GAP)) {
            s_car_respawn++;
            race_cars_place((uint8_t)i);
            s_cars[i].laps++;
            s_cars[i].lapped = 1U;
            s_car_lapped[i] = 1U;
            s_cars[i].world = s_race_dist + RACE_AI_LAP_SPAWN;
            s_cars[i].dist = s_cars[i].world - s_dist_m;
            s_car_boost_ms[i] = 0U;
            usb_printf("[RACE] lap car=%u laps=%u rel=%d\r\n",
                       (unsigned)i, (unsigned)s_cars[i].laps,
                       (int)(s_cars[i].dist * 10.0f));
        }

        /* v2e3 A/B：真实车身判据 + 推挤（不瞬移世界位置、不重罚玩家） */
        {
            float lane_d = s_cars[i].lane - s_car_x;
            float ad = (lane_d < 0.0f) ? -lane_d : lane_d;
            if ((s_cars[i].dist > -1.0f) && (s_cars[i].dist < RACE_HIT_DIST_M) &&
                (ad < RACE_HIT_LANE) &&
                ((uint32_t)(now - s_car_hit_t[i]) >= RACE_HIT_REHIT_MS)) {
                float away = (s_cars[i].lane >= s_car_x) ? 1.0f : -1.0f;
                s_car_hit_t[i] = now;
                s_hit_n++;
                s_speed_ms *= RACE_HIT_SPEED_MUL;      /* -14% 轻罚 */
                s_shake_ms = 220U;
                {
                    int cxp = ((int)s_car_x0[i] + (int)s_car_x1[i]) / 2;
                    race_spark_burst(cxp, (int)s_car_ybot[i] - 2, 8);
                }
                race_audio_hook_event(RACE_AE_CRASH);
                if ((uint32_t)(now - s_hit_last_ms) >= RACE_HIT_COOL_MS) {
                    s_hit_last_ms = now;
                    usb_printf("[RACE] hit car=%u gap=%d lane=%d spd=%u\r\n",
                               (unsigned)i, (int)(s_cars[i].dist * 10.0f),
                               (int)(lane_d * 100.0f),
                               (unsigned)(s_speed_ms * 3.6f + 0.5f));
                }
                /* 推挤：AI 横移让开 + 加速 1.2s，不瞬移 world；侧撞双方各推一点 */
                s_cars[i].lane += away * RACE_HIT_LANE_PUSH;
                if (s_cars[i].lane > 0.70f)  s_cars[i].lane = 0.70f;
                if (s_cars[i].lane < -0.70f) s_cars[i].lane = -0.70f;
                s_cars[i].lane_v = away * 0.20f;
                s_cars[i].lane_tgt = (away > 0.0f) ? 0.70f : -0.70f;
                s_car_boost_ms[i] = RACE_HIT_BOOST_MS;
                if (s_cars[i].speed < 34.0f) s_cars[i].speed += 2.0f;
                if (s_cars[i].dist < 0.0f) {
                    float sd = (s_car_x >= s_cars[i].lane) ? 1.0f : -1.0f;
                    s_car_x += sd * RACE_HIT_SIDE_PUSH;
                    s_cars[i].lane -= sd * RACE_HIT_SIDE_PUSH;
                }
            }
        }

        /* v2e3 F：真实针孔投影（F=200、眼高 1.3m、车 1.8×1.5m / 卡车 2.5×2.6m） */
        {
            float d = s_cars[i].dist;
            float yc, t, hw, offpx, w, xc, cam;
            int   x0, x1, ybot, ytop, h;

            if ((d > RACE_AI_CULL_M) || (d < RACE_AI_NEAR_CULL_M)) {
                s_car_x0[i] = s_car_x1[i] = -2;
                s_car_ytop[i] = s_car_ybot[i] = (int16_t)HORIZON;
                continue;
            }
            if (d < 0.60f) d = 0.60f;
            yc = (float)HORIZON + RACE_PROJ_F * RACE_EYE_H_M / d;
            t  = (yc - (float)HORIZON) / PERS_ROWS;
            if (t > 1.0f) t = 1.0f;
            hw = RACE_PROJ_F * RACE_ROAD_HALF_M / d * s_track_w;
            offpx = RACE_PROJ_F * race_curve_off(d) / d;
            cam = RACE_PROJ_F * (s_car_x * RACE_ROAD_HALF_M) / d;
            w = RACE_PROJ_F * ((s_cars[i].kind == RACE_AI_KIND_TRUCK) ?
                               RACE_CAR_W_TRUCK_M : RACE_CAR_W_SEDAN_M) / d;
            if (w > RACE_CAR_MAX_W_PX) w = RACE_CAR_MAX_W_PX;   /* v2e5 尺寸上限 */
            xc = 160.0f + offpx + s_cars[i].lane * hw +
                 ((float)s_view_dx * (1.0f - t) * (1.0f - t)) - cam;
            x0 = (int)(xc - w * 0.5f);
            x1 = (int)(xc + w * 0.5f);
            ybot = (int)yc;
            h = (int)(RACE_PROJ_F * ((s_cars[i].kind == RACE_AI_KIND_TRUCK) ?
                                     RACE_CAR_H_TRUCK_M : RACE_CAR_H_SEDAN_M) / d);
            if (h < 3) h = 3;
            if ((float)h > RACE_CAR_MAX_H_PX) h = (int)RACE_CAR_MAX_H_PX; /* v2e5 */
            if (ybot > ROAD_BOTTOM - 1) ybot = ROAD_BOTTOM - 1;
            ytop = ybot - h;
            if (ytop < HORIZON) ytop = HORIZON;

            s_car_x0[i]   = (int16_t)clampi(x0, -2, RW);
            s_car_x1[i]   = (int16_t)clampi(x1, -2, RW);
            s_car_ytop[i] = (int16_t)clampi(ytop, HORIZON, ROAD_BOTTOM - 1);
            s_car_ybot[i] = (int16_t)clampi(ybot, HORIZON, ROAD_BOTTOM - 1);
        }
        /* v2e3 G：超车窗口提示（玩家在 AI 后 10~25m 且差速 >2m/s） */
        if ((s_cars[i].dist > 10.0f) && (s_cars[i].dist < 25.0f) &&
            ((pv - s_cars[i].speed) > 2.0f)) {
            s_overtake_hint_ms = now + 400U;
        }
    }
}

/* ---- 车辆/HUD 更新 --------------------------------------------------------- */
/* v2f：换挡模型与仪表盘同源（2.0T + 6MT，速比/主减速/轮胎半径取自 dashboard.c）
 *  - 挡位由"轮速×速比×终传"算出的发动机转速决定，不再按 km/h 查表；
 *  - 升挡点 2000(松油)~6200(全油)，降挡点 1000~3200，刹车再提前 500；
 *  - 升挡要求车速 > 目标挡降挡阈值 + 3 km/h（形成死区），换挡最小驻留 800ms。 */
#define RG_FINAL      4.10f
#define RG_WHEEL_R    0.31f
#define RG_UP0        2000.0f
#define RG_UP1        4200.0f
#define RG_DN0        1000.0f
#define RG_DN1        2200.0f
#define RG_DNB        500.0f
#define RG_DWELL_MS   800U
#define RG_HYST_KMH   3.0f
#define RG_IDLE_RPM   900.0f
static const float RG_RATIO[6] = { 3.545f, 1.913f, 1.286f, 0.969f, 0.816f, 0.673f };
static const float RG_DN_KMH[7] = { 0.0f, 0.0f, 10.0f, 24.0f, 36.0f, 48.0f, 58.0f };
static uint8_t  s_gear_cur = 1U;
static uint32_t s_gear_t0;

static void race_hud_update(void)
{
    static float th_s = 0.0f;      /* v2f2：油门低通（~250ms），否则 0/1 跳变会让挡位来回跳 */
    float kmh = s_speed_ms * 3.6f;
    float th_raw = s_pedal_frac;
    float br  = (s_brk_eff != 0U) ? 1.0f : 0.0f;
    float wheel_rpm, rpm, up, dn, up_min;
    uint32_t now = HAL_GetTick();
    uint8_t  g   = s_gear_cur;

    th_s += (th_raw - th_s) * 0.12f;
    if (th_s < 0.0f) th_s = 0.0f;
    if (th_s > 1.0f) th_s = 1.0f;

    if (kmh > 999.0f) kmh = 999.0f;
    s_hud_speed = (uint16_t)(kmh + 0.5f);

    wheel_rpm = (s_speed_ms / (2.0f * 3.14159265f * RG_WHEEL_R)) * 60.0f;
    rpm = wheel_rpm * RG_RATIO[g - 1U] * RG_FINAL;

    if ((s_state == RACE_ST_RACE) && ((uint32_t)(now - s_gear_t0) >= RG_DWELL_MS))
    {
        up     = RG_UP0 + RG_UP1 * th_s;
        dn     = RG_DN0 + RG_DN1 * th_s - RG_DNB * br;
        up_min = (g < 6U) ? (RG_DN_KMH[g + 1U] + RG_HYST_KMH) : 0.0f;

        if ((g < 6U) && (br < 0.5f) && (kmh >= up_min) && (rpm > up))
        {
            g++;
            s_gear_t0 = now;
        }
        else if ((g > 1U) && ((kmh < RG_DN_KMH[g]) || (rpm < dn)))
        {
            g--;
            s_gear_t0 = now;
        }
        s_gear_cur = g;
    }

    rpm = wheel_rpm * RG_RATIO[g - 1U] * RG_FINAL;
    if (rpm < RG_IDLE_RPM) rpm = RG_IDLE_RPM;
    if (rpm > 7000.0f) rpm = 7000.0f;

    s_hud_rpm   = (uint16_t)(rpm + 0.5f);
    s_hud_gear  = g;
    s_hud_steer = (int16_t)((s_steer_s < 0.0f) ? (s_steer_s - 0.5f) : (s_steer_s + 0.5f));
}

#if (RACE_AUTO_DRIVE != 0)
/* ---- 自动驾驶 / 手动接管状态机（v1c） --------------------------------------- */
static void race_auto_update(uint32_t now)
{
    uint8_t input = 0U;
    const char *why = "btn";

    /* v2b：PB0/PC13 按下直接接管 */
    if ((s_thr_held != 0U) || (s_brk_held != 0U)) {
        input = 1U;
        why = "btn";
    }

    /* v2d：任一转向输入（编码器任意一格）立即接管（原 500ms≥2 格太钝） */
    if (s_enc_steps != s_enc_last_steps) {
        s_enc_last_steps = s_enc_steps;
        s_enc_ev_n = 1U;
        s_enc_ev_t = now;
        s_enc_move_t = now;
        s_input_t0 = now;
        input = 1U;
        why = "enc";
    }

    if (input != 0U) s_input_t0 = now;

    if ((input != 0U) && (s_auto != 0U)) {
        s_auto = 0U;
        s_auto_thr = 0U;
        s_enc_ev_n = 0U;
        usb_printf("[RACE] takeover manual why=%s\r\n", why);
    } else if ((s_auto == 0U) && ((uint32_t)(now - s_input_t0) >= RACE_AUTO_IDLE_MS)) {
        s_auto = 1U;
        s_auto_thr = 0U;
        s_enc_ev_n = 0U;
        usb_printf("[RACE] takeover auto\r\n");
    }
}
#endif

static void race_update(float dt)
{
    float tgt;
    float d, maxd;
    float acc;
    float pedal;          /* v2f4：连续油门 0..1（自动=PI，手动=0/1） */
    uint8_t brk;

    /* v2b：MENU/COUNTDOWN/FINISH 冻结车辆（无速度、无碰撞/赛程） */
    if (s_state != RACE_ST_RACE) {
        s_thr_eff = 0U;
        s_brk_eff = 0U;
        s_speed_ms = 0.0f;
        s_off = 0U;
        s_off_ms = 0U;
        s_pen_pull_ms = 0U;
        s_shake_ms = 0U;
        s_view_dx = 0;
        race_cars_update(0.0f);
        race_hud_update();
        return;
    }

#if (RACE_AUTO_DRIVE != 0)
    if (s_auto != 0U) {
        /* 自动驾驶：目标车速随弯道曲率下降；横向 P 控制追 -s_curve*0.9 */
        float x_tgt = -s_curve * 0.9f;
        float st;
        float vt = 52.0f - 65.0f * fabsf(s_curve) + 3.0f * sinf(s_dist_m * 0.008f);

        if (vt < 24.0f) vt = 24.0f;
        if (vt > 55.0f) vt = 55.0f;
        s_auto_vt += (vt - s_auto_vt) * 0.10f;      /* v2f4: ~300ms low-pass */

        {
            float err = s_auto_vt - s_speed_ms;
            pedal = err * 0.40f;                     /* 2.5 m/s error -> full pedal */
            if (pedal < 0.0f) pedal = 0.0f;
            if (pedal > 1.0f) pedal = 1.0f;
            brk = (err < -2.2f) ? 1U : 0U;
            s_auto_thr = (pedal > 0.05f) ? 1U : 0U;
        }

        st = (x_tgt - s_car_x) * RACE_AUTO_STEER_K;
        if (st > (float)RACE_STEER_MAX_DEG) st = (float)RACE_STEER_MAX_DEG;
        if (st < -(float)RACE_STEER_MAX_DEG) st = -(float)RACE_STEER_MAX_DEG;
        tgt = st;
    } else
#endif
    {
        pedal = (s_thr_held != 0U) ? 1.0f : 0.0f;
        brk = s_brk_held;
        /* v2d：转向目标自动回中（松手 >=700ms 后 90°/s 回 0，并同步格数）。
         * 控制手感层：不改抓地/拉力/限速，只避免"车永远打方向"。 */
        if ((uint32_t)(HAL_GetTick() - s_enc_idle_t) >= RACE_CENTER_IDLE_MS) {
            int32_t step = (int32_t)(RACE_CENTER_DPS * dt + 0.5f);
            if (step < 1) step = 1;
            if (s_steer_target > 0) {
                s_steer_target -= step;
                if (s_steer_target < 0) s_steer_target = 0;
            } else if (s_steer_target < 0) {
                s_steer_target += step;
                if (s_steer_target > 0) s_steer_target = 0;
            }
            s_enc_steps = (int16_t)(s_steer_target / RACE_STEER_STEP_DEG);
            s_enc_last_steps = s_enc_steps;   /* 回中不算玩家输入 */
        }
        tgt = (float)s_steer_target;
    }
    if (pedal < 0.0f) pedal = 0.0f;
    if (pedal > 1.0f) pedal = 1.0f;
    s_pedal_frac = pedal;
    s_thr_eff = (pedal > 0.05f) ? 1U : 0U;
    s_brk_eff = brk;

    /* 转向限速平滑 */
    d = tgt - s_steer_s;
    maxd = RACE_STEER_SLEW_DPS * dt;
    if (d > maxd) d = maxd;
    else if (d < -maxd) d = -maxd;
    s_steer_s += d;

    /* 纵向：油门 / 刹车 / 阻力 */
    acc = 0.0f;
    if (pedal > 0.0f) acc += RACE_ACCEL_MS2 * pedal * ((s_off != 0U) ? RACE_OFF_GRIP : 1.0f);
    if (brk != 0U) acc -= RACE_BRAKE_MS2;
    acc -= (0.5f + 0.0035f * s_speed_ms * s_speed_ms * (1.0f - 0.45f * pedal));
    s_speed_ms += acc * dt;
    if (s_speed_ms < 0.0f) s_speed_ms = 0.0f;
    if (s_speed_ms > RACE_MAX_SPEED_MS) s_speed_ms = RACE_MAX_SPEED_MS;

    /* 横向：转向 + 弯道离心（v2b：>120km/h 横向增益 0.6） */
    {
        float lat_gain = ((s_speed_ms * 3.6f) > RACE_STEER_HISPD_KMH) ? RACE_STEER_HISPD_GAIN : 1.0f;
        float lat_v = (s_steer_s / 180.0f) * (s_speed_ms / 18.0f) * 1.10f * lat_gain *
                      ((s_off != 0U) ? RACE_OFF_GRIP : 1.0f);
        lat_v -= s_curve * (s_speed_ms / 45.0f) * 0.55f;
        s_lat_v = lat_v;
        s_car_x += lat_v * dt;
        if (fabsf(s_car_x) > RACE_CAR_HALF_LIMIT) {
            s_car_x = (s_car_x < 0.0f) ? -RACE_CAR_HALF_LIMIT : RACE_CAR_HALF_LIMIT;
        }
    }
    /* ---- v2b：护栏防连撞：仅"横向速度朝墙外 + 穿越阈值"时判一次 ---------- */
    if (fabsf(s_car_x) >= (RACE_CAR_HALF_LIMIT - 0.001f)) {
        uint32_t tnow = HAL_GetTick();
        int side = (s_car_x > 0.0f) ? 1 : -1;
        int moving_out = ((side > 0) && (s_lat_v > 0.02f)) ||
                         ((side < 0) && (s_lat_v < -0.02f));

        if ((s_speed_ms * 3.6f) < RACE_WALL_LOWSPD_KMH) {
            /* 低速保护：贴墙只减速/回正，不判碰撞、不弹 */
            s_car_x = (float)side * (RACE_CAR_HALF_LIMIT - 0.04f);
            s_speed_ms *= 0.995f;
            s_wall_assist_ms = RACE_WALL_ASSIST_MS;
        } else if (moving_out && ((uint32_t)(tnow - s_wall_last_ms) >= RACE_WALL_COOL_MS)) {
            s_wall_last_ms = tnow;
            s_wall_n++;
            s_speed_ms *= RACE_WALL_SPEED_MUL;
            s_car_x = (float)side * RACE_WALL_RECOIL_X;       /* 置回内侧 */
            s_lat_v = (float)(-side) * RACE_WALL_RECOIL_VMS;  /* 横向速度反向向内 */
            s_wall_assist_ms = RACE_WALL_ASSIST_MS;
            s_shake_ms = 240U;
            race_spark_burst(160 + side * 110, ROAD_BOTTOM - 6, 10);
            race_audio_hook_event(RACE_AE_CRASH);
            usb_printf("[RACE] wall side=%d spd=%u n=%lu\r\n", side,
                       (unsigned)(s_speed_ms * 3.6f + 0.5f),
                       (unsigned long)s_wall_n);
        }
    }
    /* 撞墙后 300ms 向心转向辅助 */
    if (s_wall_assist_ms > 0U) {
        uint32_t wd = (uint32_t)(dt * 1000.0f);
        if (wd > s_wall_assist_ms) wd = s_wall_assist_ms;
        s_wall_assist_ms -= wd;
        s_car_x -= ((s_car_x > 0.0f) ? 1.0f : -1.0f) * 0.8f * dt;
    }

    /* ---- v2b：出界（草地）判定：阻力/限速/一次一罚 + 持续脱困辅助 ---------- */
    if (fabsf(s_car_x) > 1.0f) {
        uint32_t tnow = HAL_GetTick();
        int side = (s_car_x > 0.0f) ? 1 : -1;
        if (s_off == 0U) {
            s_off = 1U;
            s_off_t0 = tnow;
            s_off_pen_done = 0U;
            s_off_recover_ms = 0U;
            s_off_n++;
        }
        s_off_ms = (uint32_t)(tnow - s_off_t0);
        s_speed_ms -= RACE_OFF_DRAG_MS2 * dt;
        if (s_speed_ms > RACE_OFF_MAX_MS) {
            s_speed_ms -= 8.0f * dt;
            if (s_speed_ms < RACE_OFF_MAX_MS) s_speed_ms = RACE_OFF_MAX_MS;
        }
        if (s_speed_ms < 0.0f) s_speed_ms = 0.0f;
        if ((s_off_ms > RACE_OFF_LIMIT_MS) && (s_off_pen_done == 0U)) {
            s_off_pen_done = 1U;            /* 本次出界只罚一次，直到回路面并稳定 0.5s */
            s_off_pen_n++;
            s_speed_ms *= RACE_OFF_PEN_MUL;
            s_pen_pull_ms = RACE_OFF_PULL_MS;
            s_shake_ms = 320U;
            race_smoke_puff(160, ROAD_BOTTOM - 10, 0);
            race_smoke_puff(150, ROAD_BOTTOM - 8, -1);
            race_smoke_puff(172, ROAD_BOTTOM - 9, 1);
            race_audio_hook_event(RACE_AE_OFFTRACK);
            usb_printf("[RACE] offpen t=%lums spd=%u offn=%lu\r\n",
                       (unsigned long)s_off_ms,
                       (unsigned)(s_speed_ms * 3.6f + 0.5f),
                       (unsigned long)s_off_pen_n);
        }
        /* v2b：出界期间持续向路心辅助（速度越快越强 0.6~0.9 m/s） */
        {
            float pull = RACE_OFF_PULL_MIN_MS +
                (RACE_OFF_PULL_MAX_MS - RACE_OFF_PULL_MIN_MS) *
                ((s_speed_ms > 50.0f) ? 1.0f : (s_speed_ms / 50.0f));
            s_car_x -= (float)side * pull * dt;
        }
    } else {
        if (fabsf(s_car_x) < RACE_OFF_RECOVER_X) {
            s_off_recover_ms += (uint32_t)(dt * 1000.0f);
        } else {
            s_off_recover_ms = 0U;
        }
        if (s_off_recover_ms >= RACE_OFF_RECOVER_MS) {
            s_off = 0U;
            s_off_ms = 0U;
            s_off_pen_done = 0U;
            s_off_recover_ms = 0U;
        }
    }

    /* 惩罚回正：限速拉拽（渐变，不瞬移） */
    if (s_pen_pull_ms > 0U) {
        uint32_t pd = (uint32_t)(dt * 1000.0f);
        if (pd > s_pen_pull_ms) pd = s_pen_pull_ms;
        s_pen_pull_ms -= pd;
        s_car_x += ((s_car_x > 0.0f) ? -1.0f : 1.0f) * 0.9f * dt;
    }

    /* 屏幕/转向抖动（世界层偏移，座舱保持稳定） */
    if (s_shake_ms > 0U) {
        uint32_t sd = (uint32_t)(dt * 1000.0f);
        if (sd > s_shake_ms) sd = s_shake_ms;
        s_shake_ms -= sd;
        {
            int amp = 1 + (int)(s_shake_ms / 110U);
            if (amp > 3) amp = 3;      /* v2e：抖动收敛，减少地平线晃动 */
            s_view_dx = (int)(sinf((float)HAL_GetTick() * 0.050f) * (float)amp);
        }
    } else if (s_off != 0U) {
        /* v2d/v2e：出界期间持续轻微抖动（2px，频率降低） */
        s_view_dx = (int)(sinf((float)HAL_GetTick() * 0.045f) * 2.0f);
    } else {
        s_view_dx = 0;
    }

    /* 行驶距离 -> 分段弯道/路宽（v2e：平滑滤波 + 渐变，无突然 S 弯） */
    s_dist_m += s_speed_ms * dt;
    race_track_update(dt);
    s_curve = race_curve_at(0.0f);
    /* v2c：云带视差偏移（转向/弯道为主，缓慢滚动） */
    s_cloud_off = (int)(s_car_x * 46.0f + s_curve * 58.0f + s_dist_m * 0.35f);
    /* v2d/v2e：山丘层视差（低通后量化 6px，消除刷新闪烁） */
    s_hill_off_f += ((s_car_x * 34.0f + s_curve * 52.0f + s_dist_m * 0.18f) - s_hill_off_f) *
                    ((dt * 2.0f > 1.0f) ? 1.0f : dt * 2.0f);
    s_hill_off = ((int)(s_hill_off_f / 6.0f)) * 6;

    /* v2c：漂移胎烟（横向速度大时后轮附近，70ms 一撮） */
    if ((fabsf(s_lat_v) > 1.15f) && (s_speed_ms > 14.0f)) {
        s_smoke_t = (uint16_t)(s_smoke_t + (uint32_t)(dt * 1000.0f));
        if (s_smoke_t >= 70U) {
            s_smoke_t = 0U;
            race_smoke_puff((s_lat_v > 0.0f) ? 168 : 152, 108, (s_lat_v > 0.0f) ? -1 : 1);
        }
    }
    race_particles_update(dt);
    race_audio_hook_engine(s_hud_rpm, (uint16_t)(s_speed_ms * 3.6f + 0.5f));

    /* v2c：名次横幅 1.5s 后消失 */
    if ((s_banner_kind != 0U) &&
        ((uint32_t)(HAL_GetTick() - s_banner_t0) >= RACE_BANNER_MS)) {
        s_banner_kind = 0U;
    }
    race_cars_update(dt);
    race_game_update(dt);
    race_hud_update();
}

/* ---- 横带绘制 -------------------------------------------------------------- */
static void race_draw_sky_row(int y, uint16_t *dst)
{
    int x;

    for (x = 0; x < RW; x++) {
        uint16_t c = s_sky_csw[y];
        int dx = x - 236;
        int dy = y - 44;
        int d2 = dx * dx + dy * dy;

        if (d2 <= 100) {
            c = C_SUN_CSW;                       /* 太阳本体 r=10 */
        } else if (d2 <= 484) {
            uint16_t w = (uint16_t)((484 - d2) * 255 / (484 - 100));
            c = CSW16(mix565(s_sky_plain[y], P_SUN, w));  /* 光晕到 r=22 */
        }
        /* v2d：两层山丘（远层偏移 1/2、近层全偏移），画在远山之前（远山覆盖其下缘） */
        if (y >= RACE_HILL_TOP) {
            if (y >= HORIZON - (int)s_hill_h_f[(x + (s_hill_off >> 1)) & 511]) c = C_HILL_FAR;
            if (y >= HORIZON - (int)s_hill_h_n[(x + s_hill_off) & 511])       c = C_HILL_NEAR;
        }
        if (y >= HORIZON - (int)s_mtn_far[x])  c = C_MTN_FAR;
        if (y >= HORIZON - (int)s_mtn_near[x]) c = C_MTN_NEAR;
        dst[x] = c;
    }
    /* v2c：1~2 层云带视差（只在上半天空、避开太阳与山体） */
    if ((y >= 10) && (y <= 38)) {
        int off1 = s_cloud_off;
        int off2 = (s_cloud_off / 2) + 200;
        int x;
        for (x = 0; x < RW; x++) {
            int h1 = (int)s_cloud_h[(x + off1) & 511];
            int h2 = (int)s_cloud_h[(x + off2) & 511];
            int y1 = 30 - (h1 * 2) / 3;
            int y2 = 38 - (h2 * 2) / 3;
            int f = 0;
            int dxs = x - 236;
            int dys = y - 44;
            if ((y >= y1) && (y <= 30)) f = 140;
            else if ((y >= y2) && (y <= 38)) f = 85;
            if ((f != 0) && ((dxs * dxs + dys * dys) > 700)) {
                dst[x] = CSW16(mix565(s_sky_plain[y], C_CLOUD, (uint16_t)f));
            }
        }
    }
    /* v1h：星星按行表覆盖（每行 0~2 颗，避免逐像素扫 14 颗） */
    if (y < 40) {
        uint8_t k, n = s_star_row_n[y];
        for (k = 0U; k < n; k++) dst[s_star_row_x[y][k]] = C_STAR;
    }
}

static void race_draw_road_row(int y, uint16_t *dst)
{
    int i = y - HORIZON;
    int center = s_row_center[i];
    int halfw  = s_row_halfw[i];
    int hw2    = halfw + 4;
    uint16_t roadc  = s_row_road[i];
    uint16_t grassc = s_row_grass[i];
    uint16_t shc    = s_row_shoulder[i];
    uint8_t  dash   = s_row_dash[i];
    int x;

    for (x = 0; x < RW; x++) {
        int dx = x - center;
        uint16_t c;

        if (dx < 0) dx = -dx;
        if (dx <= halfw - 2) {
            c = roadc;
            if ((dash != 0U) && (dx < 2)) c = C_LINE;   /* 中央虚线 */
        } else if (dx <= halfw) {
            c = C_LINE;                                  /* 车道边线 */
        } else if (dx <= hw2) {
            c = shc;                                     /* 路肩红白段 */
        } else {
            c = grassc;
        }
        dst[x] = c;
    }
}

static void race_fill_dash_row(int y, uint16_t *dst)
{
    uint16_t c = C_DASHBOARD;
    int x;

    (void)y;
    for (x = 0; x < RW; x++) dst[x] = c;
}

/* v1b：AI 车改为深色车身 + 后窗 + 车底阴影 + 2 颗红尾灯（远景也读得出是车） */
static void race_cars_overlay(int y0, int rows)
{
    int i;

    for (i = 0; i < 3; i++) {
        int ytop = s_car_ytop[i];
        int ybot = s_car_ybot[i];
        int x0 = s_car_x0[i];
        int x1 = s_car_x1[i];
        int w = x1 - x0 + 1;
        int h = ybot - ytop + 1;
        int wh = (h >= 6) ? (h / 3) : 2;   /* 后窗/顶棚高 */
        int y;
        uint16_t c_body, c_win, c_shad, c_tail, c_blink;
        {
            int fade = (int)((s_cars[i].dist - 40.0f) * 3.6f);
            int nf;
            uint16_t b, wi, sh, tl;
            if (fade < 0) fade = 0;
            if (fade > 235) fade = 235;
            /* v2e5：<5.5m 与路面色淡出，避免贴脸成黑墙 */
            nf = (int)((RACE_CAR_FADE_M - s_cars[i].dist) * 120.0f);
            if (nf < 0) nf = 0;
            if (nf > 200) nf = 200;
            b  = mix565(P_CAR_BODY, P_FOG, (uint16_t)fade);
            wi = mix565(P_CAR_WIN, P_FOG, (uint16_t)fade);
            sh = mix565(RGB565(0x0C0D10), P_FOG, (uint16_t)(fade / 2));
            tl = mix565(P_TAIL, P_FOG, (uint16_t)(fade / 3));
            if (nf > 0) {
                b  = mix565(b,  RGB565(0x33333B), (uint16_t)nf);
                wi = mix565(wi, RGB565(0x33333B), (uint16_t)nf);
                sh = mix565(sh, RGB565(0x33333B), (uint16_t)nf);
                tl = mix565(tl, RGB565(0x33333B), (uint16_t)(nf / 2));
            }
            c_body = CSW16(b);
            c_win  = CSW16(wi);
            c_shad = CSW16(sh);
            c_tail = CSW16(tl);
            /* v2e5：<8m 尾灯用本色更亮 */
            if (s_cars[i].dist < RACE_CAR_LOD_NEAR_M) c_tail = CSW16(P_TAIL);
            c_blink = CSW16(mix565(RGB565(0xE0A030), P_FOG, (uint16_t)fade));
        }

        if ((x1 < x0) || (h < 3) || (w < 4)) continue;
        if (s_cars[i].dist < RACE_AI_NEAR_CULL_M) continue;   /* v2e5 */

        for (y = ytop; y <= ybot; y++) {
            uint16_t *dst;
            int x;

            if (y < y0 || y >= y0 + rows) continue;
            dst = &s_strip[(y - y0) * RW];
            for (x = x0; x <= x1; x++) {
                uint16_t c;
                if (y == ybot) c = c_shad;                  /* 车底阴影 */
                else if (y <= ytop + wh) c = c_win;         /* 后窗/顶棚 */
                else c = c_body;                            /* 深色车身 */
                if (x >= 0 && x < RW) dst[x] = c;
            }
        }

        /* v2e5：<8m 加车顶高光与保险杠，避免纯色块 */
        if ((s_cars[i].dist < RACE_CAR_LOD_NEAR_M) && (h >= 14) && (w >= 16)) {
            uint16_t c_hi  = CSW16(mix565(P_CAR_WIN, RGB565(0xFFFFFF), 70));
            uint16_t c_bmp = CSW16(mix565(RGB565(0x0C0D10), RGB565(0x555B66), 60));
            int yy, xx;
            yy = ytop;
            if ((yy >= y0) && (yy < y0 + rows)) {
                for (xx = x0 + 1; xx <= x1 - 1; xx++) {
                    if (xx >= 0 && xx < RW) s_strip[(yy - y0) * RW + xx] = c_hi;
                }
            }
            yy = ybot - 1;
            if ((yy >= y0) && (yy < y0 + rows) && (yy > ytop)) {
                for (xx = x0; xx <= x1; xx++) {
                    if (xx >= 0 && xx < RW) s_strip[(yy - y0) * RW + xx] = c_bmp;
                }
            }
        }

        /* 2 颗红尾灯：底部往上 2 行，左右各 1 颗 */
        {
            int ty0 = ybot - 3;
            int ty1 = ybot - 2;
            int tlw = (w >= 12) ? 3 : 2;
            int xl = x0 + 1;
            int xr = x1 - tlw;
            int yy;

            if (ty0 < ytop + wh + 1) ty0 = ytop + wh + 1;
            if (ty1 < ty0) ty1 = ty0;
            if (xr <= xl + 1) { xl = x0; xr = x1 - 1; tlw = 2; }
            for (yy = ty0; yy <= ty1; yy++) {
                int xx;
                if (yy < y0 || yy >= y0 + rows) continue;
                for (xx = xl; (xx < xl + tlw) && (xx < RW); xx++) {
                    if (xx >= 0) s_strip[(yy - y0) * RW + xx] = c_tail;
                }
                for (xx = xr; (xx < xr + tlw) && (xx < RW); xx++) {
                    if (xx >= 0) s_strip[(yy - y0) * RW + xx] = c_tail;
                }
            }
        }

        /* v2e2：APPROACH 打转向灯（对应侧黄灯 2Hz 闪） */
        if ((s_car_signal[i] != 0) && (((HAL_GetTick() / 250U) & 1U) == 0U)) {
            int yy0 = ybot - 4;
            int xx0 = (s_car_signal[i] > 0) ? (x1 - 3) : x0;
            int yy, xx;
            for (yy = yy0; yy <= yy0 + 1; yy++) {
                if (yy < y0 || yy >= y0 + rows) continue;
                for (xx = xx0; xx <= xx0 + 2; xx++) {
                    if ((xx >= 0) && (xx < RW)) s_strip[(yy - y0) * RW + xx] = c_blink;
                }
            }
        }

        /* v2e：卡车多一对尾灯（双联），远处也能分辨车型 */
        if (s_cars[i].kind == RACE_AI_KIND_TRUCK) {
            int ty0 = ybot - 7;
            int ty1 = ybot - 6;
            int tlw = (w >= 14) ? 3 : 2;
            int xl = x0 + 2;
            int xr = x1 - tlw - 1;
            int yy, xx;
            if (ty0 < ytop + 1) ty0 = ytop + 1;
            if (ty1 < ty0) ty1 = ty0;
            for (yy = ty0; yy <= ty1; yy++) {
                if (yy < y0 || yy >= y0 + rows) continue;
                for (xx = xl; (xx < xl + tlw) && (xx < RW); xx++) {
                    if (xx >= 0) s_strip[(yy - y0) * RW + xx] = c_tail;
                }
                for (xx = xr; (xx < xr + tlw) && (xx < RW); xx++) {
                    if (xx >= 0) s_strip[(yy - y0) * RW + xx] = c_tail;
                }
            }
        }
    }
}

/* HUD 基础绘制：允许跨横带裁剪 */
static void hud_span(int y0, int rows, int x, int y, int w, uint16_t col)
{
    int x1 = x + w;
    uint16_t *dst;
    int i;

    if (y < y0 || y >= y0 + rows) return;
    if (x < 0) { w += x; x = 0; }
    if (x1 > RW) x1 = RW;
    if (x1 <= x) return;
    dst = &s_strip[(y - y0) * RW];
    for (i = x; i < x1; i++) dst[i] = col;
}

static void hud_digit(int y0, int rows, int x, int ytop, int scale, uint8_t d, uint16_t col)
{
    int fr, sc, bc;

    for (fr = 0; fr < 7; fr++) {
        uint8_t bits = FONT5X7[d][fr];
        for (sc = 0; sc < scale; sc++) {
            int y = ytop + fr * scale + sc;
            for (bc = 0; bc < 5; bc++) {
                if ((bits & (1U << (4 - bc))) != 0U) {
                    hud_span(y0, rows, x + bc * scale, y, scale, col);
                }
            }
        }
    }
}

/* 3 位数字；scale 决定字宽，lead_blank=1 时抑制前导 0 */
static void hud_digits3(int y0, int rows, int x, int ytop, int scale,
                        uint32_t v, uint16_t col, int lead_blank)
{
    uint8_t d0 = (uint8_t)((v / 100U) % 10U);
    uint8_t d1 = (uint8_t)((v / 10U) % 10U);
    uint8_t d2 = (uint8_t)(v % 10U);
    int adv = 6 * scale;

    if ((lead_blank == 0) || (d0 != 0U)) hud_digit(y0, rows, x, ytop, scale, d0, col);
    if ((lead_blank == 0) || (d0 != 0U) || (d1 != 0U)) {
        hud_digit(y0, rows, x + adv, ytop, scale, d1, col);
    }
    hud_digit(y0, rows, x + 2 * adv, ytop, scale, d2, col);
}

static void hud_rect(int y0, int rows, int x, int y, int w, int h, uint16_t col)
{
    int i;
    for (i = 0; i < h; i++) hud_span(y0, rows, x, y + i, w, col);
}

/* v2b：HUD 英文 5x7（A-Z + : . /；数字交给 hud_digit） */
static const uint8_t FONT5X7_UP[32][7] = {
    { 0x0E, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11 },  /* A */
    { 0x1E, 0x11, 0x11, 0x1E, 0x11, 0x11, 0x1E },  /* B */
    { 0x0E, 0x11, 0x10, 0x10, 0x10, 0x11, 0x0E },  /* C */
    { 0x1E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x1E },  /* D */
    { 0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x1F },  /* E */
    { 0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x10 },  /* F */
    { 0x0E, 0x11, 0x10, 0x17, 0x11, 0x11, 0x0F },  /* G */
    { 0x11, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11 },  /* H */
    { 0x0E, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E },  /* I */
    { 0x07, 0x02, 0x02, 0x02, 0x02, 0x12, 0x0C },  /* J */
    { 0x11, 0x12, 0x14, 0x18, 0x14, 0x12, 0x11 },  /* K */
    { 0x10, 0x10, 0x10, 0x10, 0x10, 0x10, 0x1F },  /* L */
    { 0x11, 0x1B, 0x15, 0x15, 0x11, 0x11, 0x11 },  /* M */
    { 0x11, 0x19, 0x15, 0x13, 0x11, 0x11, 0x11 },  /* N */
    { 0x0E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E },  /* O */
    { 0x1E, 0x11, 0x11, 0x1E, 0x10, 0x10, 0x10 },  /* P */
    { 0x0E, 0x11, 0x11, 0x11, 0x15, 0x12, 0x0D },  /* Q */
    { 0x1E, 0x11, 0x11, 0x1E, 0x14, 0x12, 0x11 },  /* R */
    { 0x0F, 0x10, 0x10, 0x0E, 0x01, 0x01, 0x1E },  /* S */
    { 0x1F, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04 },  /* T */
    { 0x11, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E },  /* U */
    { 0x11, 0x11, 0x11, 0x11, 0x11, 0x0A, 0x04 },  /* V */
    { 0x11, 0x11, 0x11, 0x15, 0x15, 0x1B, 0x11 },  /* W */
    { 0x11, 0x11, 0x0A, 0x04, 0x0A, 0x11, 0x11 },  /* X */
    { 0x11, 0x11, 0x0A, 0x04, 0x04, 0x04, 0x04 },  /* Y */
    { 0x1F, 0x01, 0x02, 0x04, 0x08, 0x10, 0x1F },  /* Z */
    { 0x04, 0x0A, 0x11, 0x00, 0x00, 0x00, 0x00 },  /* ^ v2c 名次上升 */
    { 0x00, 0x00, 0x00, 0x11, 0x0A, 0x04, 0x00 },  /* v v2c 名次下降 */
    { 0x00, 0x04, 0x00, 0x00, 0x04, 0x00, 0x00 },  /* : */
    { 0x00, 0x00, 0x00, 0x00, 0x00, 0x0C, 0x0C },  /* . */
    { 0x01, 0x02, 0x02, 0x04, 0x08, 0x08, 0x10 },  /* / */
    { 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00 },  /* space */
};

static int font5x7_up_index(char ch)
{
    if ((ch >= 'A') && (ch <= 'Z')) return (int)(ch - 'A');
    switch (ch) {
    case ':': return 26;
    case '.': return 27;
    case '/': return 28;
    case '^': return 30;
    case 'v': return 31;
    default:  return 29;
    }
}

static void hud_text5(int y0, int rows, int x, int ytop, int scale,
                      const char *txt, uint16_t col)
{
    while (*txt != '\0') {
        if ((*txt >= '0') && (*txt <= '9')) {
            hud_digit(y0, rows, x, ytop, scale, (uint8_t)(*txt - '0'), col);
        } else {
            int ci = font5x7_up_index(*txt);
            int fr, sc, bc;
            for (fr = 0; fr < 7; fr++) {
                uint8_t bits = FONT5X7_UP[ci][fr];
                for (sc = 0; sc < scale; sc++) {
                    int y = ytop + fr * scale + sc;
                    for (bc = 0; bc < 5; bc++) {
                        if ((bits & (1U << (4 - bc))) != 0U) {
                            hud_span(y0, rows, x + bc * scale, y, scale, col);
                        }
                    }
                }
            }
        }
        x += 6 * scale;
        txt++;
    }
}

/* ---- 3x5 小字绘制（座舱标签） ---------------------------------------------- */
static void small_char(int y0, int rows, int x, int y, int ci, uint16_t col)
{
    int fr, bc;

    for (fr = 0; fr < 5; fr++) {
        uint8_t bits = FONT3X5[ci][fr];
        for (bc = 0; bc < 3; bc++) {
            if ((bits & (4U >> bc)) != 0U) {
                hud_span(y0, rows, x + bc, y + fr, 1, col);
            }
        }
    }
}

static void small_text(int y0, int rows, int x, int y, const char *s, uint16_t col)
{
    while (*s != '\0') {
        int ci = SMALL_SP;
        switch (*s) {
        case 'R': ci = SMALL_R; break;
        case 'P': ci = SMALL_P; break;
        case 'M': ci = SMALL_M; break;
        case 'k': ci = SMALL_K; break;
        case 'm': ci = SMALL_m; break;
        case '/': ci = SMALL_S; break;
        case 'h': ci = SMALL_H; break;
        case 'G': ci = SMALL_G; break;
        case 'E': ci = SMALL_E; break;
        case 'A': ci = SMALL_A; break;
        default:  ci = SMALL_SP; break;
        }
        small_char(y0, rows, x, y, ci, col);
        x += 4;
        s++;
    }
}

/* ---- 座舱 A（task-19）：车顶 / A 柱 / 后视镜 / 仪表台 / 仪表罩 ------------- */
static int rr_inside(int x, int y, int x0, int y0, int x1, int y1, int r)
{
    int dx, dy;

    if ((x < x0) || (x > x1) || (y < y0) || (y > y1)) return 0;
    if ((x >= x0 + r) && (x <= x1 - r)) return 1;   /* 中间水平带 */
    if ((y >= y0 + r) && (y <= y1 - r)) return 1;   /* 中间垂直带 */
    if (x < x0 + r) dx = (x0 + r) - x; else dx = x - (x1 - r);
    if (y < y0 + r) dy = (y0 + r) - y; else dy = y - (y1 - r);
    return ((dx * dx + dy * dy) <= (r * r));
}

static void race_cockpit_render(int y0, int rows)
{
    int y, x;

    /* 车顶内衬 y0..6 + 收边 y7 */
    for (y = y0; (y < y0 + rows) && (y < 8); y++) {
        hud_rect(y0, rows, 0, y, RW, 1, (y < 7) ? C_ROOF : C_ROOF_EDGE);
    }

    /* A 柱：内侧边缘 x = 26 -> 13（y=0..129），1px 高光 */
    {
        int ys = (y0 > 0) ? y0 : 0;
        for (y = ys; (y < y0 + rows) && (y < ROAD_BOTTOM); y++) {
            int e = 26 - (13 * y) / ROAD_BOTTOM;
            hud_rect(y0, rows, 0, y, e, 1, C_APILLAR);
            hud_span(y0, rows, e, y, 1, C_APILLAR_H);
            hud_rect(y0, rows, RW - e, y, e, 1, C_APILLAR);
            hud_span(y0, rows, RW - 1 - e, y, 1, C_APILLAR_H);
        }
    }

    /* 后视镜 (138,2)-(182,10)：外框 + 镜面（四角按车顶色收圆） */
    hud_rect(y0, rows, 138, 2, 45, 9, C_MIRROR_O);
    hud_rect(y0, rows, 141, 3, 39, 7, C_MIRROR_G);
    hud_span(y0, rows, 138, 2, 1, C_ROOF);
    hud_span(y0, rows, 182, 2, 1, C_ROOF);
    hud_span(y0, rows, 138, 10, 1, C_ROOF);
    hud_span(y0, rows, 182, 10, 1, C_ROOF);

    /* 仪表台顶沿：y=118 亮线、y=121 暗线（台面底色由 race_fill_dash_row 填） */
    hud_rect(y0, rows, 0, ROAD_BOTTOM, RW, 1, C_DASH_TOP1);
    hud_rect(y0, rows, 0, ROAD_BOTTOM + 3, RW, 1, C_DASH_TOP2);

    /* 方案②：仪表集成屏嵌在仪表台内，圆角 (28,122)-(292,170)，2px 描边 */
    {
        int ys = (y0 > 122) ? y0 : 122;
        for (y = ys; (y < y0 + rows) && (y <= 170); y++) {
            for (x = 28; x <= 292; x++) {
                if (!rr_inside(x, y, 28, 122, 292, 170, 10)) continue;
                if (rr_inside(x, y, 30, 124, 290, 168, 8)) {
                    hud_span(y0, rows, x, y, 1, C_PANEL);
                } else {
                    hud_span(y0, rows, x, y, 1, C_GLASS_F);
                }
            }
        }
    }
}

/* 仪表集成屏内裁剪（x 30..290, y 124..168） */
static void ck_span(int y0, int rows, int x, int y, int w, uint16_t col)
{
    int x1 = x + w;

    if ((y < 124) || (y > 168) || (w <= 0)) return;
    if (x < 30) { w -= (30 - x); x = 30; }
    if (x1 > 291) x1 = 291;
    if (x1 <= x) return;
    hud_span(y0, rows, x, y, x1 - x, col);
}

/* 方案②座舱 A 仪表：圆转速表 + 车速 + 挡位 + 换挡灯（集成屏内） */
static void race_cluster_render(int y0, int rows)
{
    int i, t;
    const int cx = 86, cy = 144;
    const float d2r = 0.0174532925f;

    /* 换挡灯 6 颗：x=186+9i, y=124..126（4x3）；v2b：COUNTDOWN 时按 3-2-1 依次点亮 2 颗 */
    {
        int lit;
        if (s_state == RACE_ST_COUNTDOWN) {
            uint32_t el = HAL_GetTick() - s_cd_t0;
            lit = 2 + (int)(el / 800U) * 2;
            if (lit > 6) lit = 6;
        } else if (s_state == RACE_ST_RACE && (HAL_GetTick() - s_race_t0) < RACE_GO_MS) {
            lit = 6;   /* GO：全亮 */
        } else {
            lit = 0;
            for (i = 0; i < 6; i++) if (s_hud_rpm >= SHIFT_LED_RPM[i]) lit = i + 1;
        }
        for (i = 0; i < 6; i++) {
            uint16_t col;
            int x = 186 + i * 9;
            int y;
            if (s_state == RACE_ST_RACE) {
                if (i >= lit) col = C_LED_OFF;
                else col = (i < 2) ? C_LED_GREEN : ((i < 4) ? C_LED_AMBER : C_LED_RED);
            } else {
                col = (i < lit) ? ((i < 2) ? C_LED_GREEN : ((i < 4) ? C_LED_AMBER : C_LED_RED))
                                : C_LED_OFF;
            }
            for (y = 124; y <= 126; y++) ck_span(y0, rows, x, y, 4, col);
        }
    }

    /* 白弧：屏幕角 237..120（经顶部扫过），半径 21..22；红区弧在左下 177..210 */
    for (i = 0; i < 360; i++) {
        int a = i;
        int is_white = ((a >= 237) || (a <= 120)) ? 1 : 0;
        int is_red = ((a >= 177) && (a <= 210)) ? 1 : 0;
        float af;
        if ((is_white == 0) && (is_red == 0)) continue;
        af = (float)a * d2r;
        for (t = 21; t <= 22; t++) {
            int px = cx + (int)((float)t * sinf(af));
            int py = cy - (int)((float)t * cosf(af));
            ck_span(y0, rows, px, py, 2, (is_white != 0) ? C_TACH_WHITE : C_TACH_RED);
        }
    }

    /* 13 个刻度：屏幕角 237+20i（经顶部到右下），半径 14..20，后 4 个红 */
    for (i = 0; i < 13; i++) {
        float a = (237.0f + 20.0f * (float)i) * d2r;
        float sx = sinf(a), sy = -cosf(a);
        uint16_t col = (i >= 9) ? C_TICK_RED : C_TICK_DIM;
        for (t = 14; t <= 20; t++) {
            int px = cx + (int)((float)t * sx);
            int py = cy + (int)((float)t * sy);
            ck_span(y0, rows, px, py, 1, col);
        }
    }

    /* 指针（白）+ 中心数字（rpm/1000）+ RPM 小字 */
    {
        float ang = (237.0f + 240.0f * ((float)s_hud_rpm / 7000.0f)) * d2r;
        float sx = sinf(ang), sy = -cosf(ang);
        for (t = 5; t <= 15; t++) {
            int px = cx + (int)((float)t * sx);
            int py = cy + (int)((float)t * sy);
            ck_span(y0, rows, px, py, 1, C_TACH_WHITE);
        }
        hud_span(y0, rows, cx - 1, cy - 1, 3, C_TACH_RING);
        /* 表盘中央静态 "7"（7000 rpm 刻度上限）+ RPM 标签，与参考图一致 */
        hud_digit(y0, rows, cx - 8, cy - 10, 2, 7U, C_TACH_WHITE);
        small_text(y0, rows, cx - 6, cy + 4, "RPM", C_LABEL);
    }

    /* 车速 3 位大字 + km/h */
    hud_digits3(y0, rows, 120, 124, 3, (uint32_t)s_hud_speed, C_TACH_WHITE, 1);
    small_text(y0, rows, 124, 150, "km/h", C_LABEL);

    /* 挡位大字（3 倍，顶部比车速高一点）+ GEAR */
    hud_digit(y0, rows, 250, 119, 3, s_hud_gear, C_TACH_WHITE);
    small_text(y0, rows, 248, 150, "GEAR", C_LABEL);
}

/* 方向盘：只露上沿，圆心 (160,315)，内半径 153、外半径 169（宽 16），外缘高光 */
static void race_wheel_render(int y0, int rows)
{
    int x, y;
    const int cx = 160, cy = 315;
    const int32_t r_in2  = 153 * 153;
    const int32_t r_hi2  = 166 * 166;
    const int32_t r_out2 = 169 * 169;

    for (y = 146; y <= 171; y++) {
        int32_t dy = (int32_t)(cy - y);
        int32_t dy2 = dy * dy;
        for (x = 60; x <= 260; x++) {
            int32_t dx = (int32_t)(x - cx);
            int32_t d2 = dx * dx + dy2;
            if ((d2 < r_in2) || (d2 > r_out2)) continue;
            hud_span(y0, rows, x, y, 1, (d2 >= r_hi2) ? C_WHEEL_HI : C_WHEEL);
        }
    }

    /* 12 点方向粗辐条 (154,155)-(167,176) */
    hud_rect(y0, rows, 154, 155, 13, 21, C_WHEEL);
    hud_rect(y0, rows, 154, 155, 2, 21, C_WHEEL_HI);
}


/* ==== v1d：性能统计 ======================================================== */
static void race_prof_init(void)
{
    CoreDebug->DEMCR |= CoreDebug_DEMCR_TRCENA_Msk;
    DWT->CYCCNT = 0U;
    DWT->CTRL |= DWT_CTRL_CYCCNTENA_Msk;
}

static uint32_t race_cyc_to_us(uint32_t cyc)
{
    return (uint32_t)(((uint64_t)cyc * 1000000ULL) / (uint64_t)SystemCoreClock);
}

/* ==== v1d：道路行 span 填充（替代逐像素判定） ============================== */
static void race_fill_span(uint16_t *dst, int x0, int x1, uint16_t col)
{
    int x;
    if (x0 < 0) x0 = 0;
    if (x1 > RW - 1) x1 = RW - 1;
    for (x = x0; x <= x1; x++) dst[x] = col;
}

/* v1e：路面行叠加（路肩/边线/沥青/中央虚线；画在路边物体之上） */
static void race_road_row_overlay(int y, uint16_t *dst)
{
    int i = y - HORIZON;
    int center = (int)s_row_center[i];
    int halfw  = (int)s_row_halfw[i];
    int hw2    = halfw + 4;

    race_fill_span(dst, center - hw2, center - halfw - 1, s_row_shoulder[i]);
    race_fill_span(dst, center + halfw + 1, center + hw2, s_row_shoulder[i]);
    race_fill_span(dst, center - halfw, center - halfw + 1, C_LINE);
    race_fill_span(dst, center + halfw - 1, center + halfw, C_LINE);
    race_fill_span(dst, center - halfw + 2, center + halfw - 2, s_row_road[i]);
    if (s_row_dash[i] != 0U) race_fill_span(dst, center - 1, center + 1, C_LINE);
}

/* A 柱叠加（道路行）：动态区不再调用 cockpit_render，这里只补两侧 A 柱 */
/* v2d：出界体感——草地暗纹 + 近场裸土（只画路面外侧，不碰路面） */
static void race_grass_tex(int y0, int rows)
{
    int r;

    for (r = 0; r < rows; r++) {
        int y = y0 + r;
        int i, c, hw2, step, xo, x;
        uint16_t *dst;
        if ((y < HORIZON) || (y >= ROAD_BOTTOM)) continue;
        i = y - HORIZON;
        dst = &s_strip[r * RW];
        c = (int)s_row_center[i];
        hw2 = (int)s_row_halfw[i] + 6;
        step = (i > 30) ? 5 : 9;
        xo = (i * 7 + ((int)(s_car_x * 30.0f) & 15)) % step;
        for (x = xo; x < c - hw2; x += step) dst[x] = s_grass_dark_csw;
        x = c + hw2 + xo;
        for (; x < RW; x += step) dst[x] = s_grass_dark_csw;
        if ((s_off != 0U) && (i >= 26)) {
            int span = 6 + (i - 26);
            int sd;
            for (sd = -1; sd <= 1; sd += 2) {
                int x0 = c + sd * (int)(s_row_halfw[i] + 4 + (i % 3) * 2) -
                         ((sd < 0) ? span : 0);
                race_fill_span(dst, x0, x0 + span - 1, s_dirt_csw);
            }
        }
    }
}

static void race_apillar_road(int y0, int rows)
{
    int y;
    for (y = y0; (y < y0 + rows) && (y < ROAD_BOTTOM); y++) {
        int e = 26 - (13 * y) / ROAD_BOTTOM;
        hud_rect(y0, rows, 0, y, e, 1, C_APILLAR);
        hud_span(y0, rows, e, y, 1, C_APILLAR_H);
        hud_rect(y0, rows, RW - e, y, e, 1, C_APILLAR);
        hud_span(y0, rows, RW - 1 - e, y, 1, C_APILLAR_H);
    }
}

/* ==== v1d：路边参照物（世界坐标滚动 -> 屏幕投影，近大远小） ================ */
static void race_obj_add(uint8_t type, uint8_t side, float dist)
{
    if (s_obj_n >= RACE_OBJ_MAX) return;
    s_objs[s_obj_n].type = type;
    s_objs[s_obj_n].side = side;
    s_objs[s_obj_n].dist = dist;
    s_obj_n++;
}

static void race_objs_init(void)
{
    s_obj_n = 0U;
    /* v1e：电线杆 32m 一循环左右交替；初始相位使 D=120m 时两根杆在 2m/5m 近场 */
    race_obj_add(OBJ_POLE, 0U, 26.0f);
    race_obj_add(OBJ_POLE, 1U, 29.0f);
    /* 白红反光柱：15m 间距两侧；D=120m 时铺在 1/3/6/9/12/14m */
    race_obj_add(OBJ_POST, 0U, 1.0f);
    race_obj_add(OBJ_POST, 1U, 3.0f);
    race_obj_add(OBJ_POST, 0U, 6.0f);
    race_obj_add(OBJ_POST, 1U, 9.0f);
    race_obj_add(OBJ_POST, 0U, 12.0f);
    race_obj_add(OBJ_POST, 1U, 14.0f);
    /* 灌木 / 护栏：低频 */
    race_obj_add(OBJ_BUSH, 0U, 12.0f);
    race_obj_add(OBJ_BUSH, 1U, 29.0f);
    race_obj_add(OBJ_BUSH, 1U, 18.0f);
    race_obj_add(OBJ_GUARD, 0U, 4.0f);
    race_obj_add(OBJ_GUARD, 1U, 22.0f);
    /* 路面横向接缝：20m 一道；D=120m 时 2/9/16m */
    race_obj_add(OBJ_SEAM, 0U, 2.0f);
    race_obj_add(OBJ_SEAM, 0U, 9.0f);
    race_obj_add(OBJ_SEAM, 0U, 16.0f);
}

static void race_objs_update(float dt, float v)
{
    uint8_t i;
    float adv = v * dt;
    for (i = 0U; i < s_obj_n; i++) {
        road_obj_t *o = &s_objs[i];
        o->dist -= adv;
        if (o->dist < 0.4f) {
            switch (o->type) {
            case OBJ_POLE:  o->dist += RACE_POLE_SPACING;  o->side ^= 1U; break;
            case OBJ_POST:  o->dist += RACE_POST_SPACING;  o->side ^= 1U; break;
            case OBJ_BUSH:  o->dist += RACE_BUSH_SPACING;  o->side ^= 1U; break;
            case OBJ_GUARD: o->dist += RACE_GUARD_SPACING; o->side ^= 1U; break;
            default:        o->dist += RACE_SEAM_SPACING;  break;
            }
        }
    }
}

/* v1e：重置本条带的脏区 */
static void race_dirty_reset(void)
{
    s_dirty_x0 = RW;
    s_dirty_x1 = -1;
}

/* v1e：对象像素写入（只落在当前带内），并记录当前带脏区 x 范围 */
static void race_obj_span(int y0, int rows, int x, int y, int w, uint16_t col)
{
    int yy = y - y0;
    int x0 = x, x1 = x + w - 1, k;
    uint16_t *dst;

    if ((yy < 0) || (yy >= rows) || (w <= 0)) return;
    if ((x1 < 0) || (x0 > RW - 1)) return;
    if (x0 < 0) x0 = 0;
    if (x1 > RW - 1) x1 = RW - 1;
    dst = &s_strip[yy * RW];
    for (k = x0; k <= x1; k++) dst[k] = col;
    if (x0 < s_dirty_x0) s_dirty_x0 = x0;
    if (x1 > s_dirty_x1) s_dirty_x1 = x1;
}

/* v1e：参照物绘制。允许跨越天空/草地带（y 从 RACE_DYN_TOP 起），
   电线杆高耸过地平线、反光柱加粗提亮、护栏带立柱、路面横纹加深。 */
static void race_obj_draw_one(int y0, int rows, const road_obj_t *o)
{
    float d = o->dist;
    float t, hw;
    int yb, center, xb, w, h, k, side;

    if ((d < RACE_OBJ_NEAR_M) || (d > RACE_OBJ_CULL_M)) return;
    yb = HORIZON + (int)(RACE_PROJ_F * RACE_EYE_H_M / d + 0.5f);
    t = (float)(yb - HORIZON) / PERS_ROWS;
    if (t > 1.0f) t = 1.0f;
    if (yb < HORIZON) yb = HORIZON;
    if (yb > ROAD_BOTTOM - 1) yb = ROAD_BOTTOM - 1;
    hw = RACE_PROJ_F * RACE_ROAD_HALF_M / d * s_track_w;
    center = 160 + (int)(RACE_PROJ_F * race_curve_off(d) / d + 0.5f) +
             (int)((float)s_view_dx * (1.0f - t) * (1.0f - t)) -
             (int)(RACE_PROJ_F * (s_car_x * RACE_ROAD_HALF_M) / d);
    side = (o->side != 0U) ? 1 : -1;
    xb = center + side * (int)(hw + 0.5f);

    switch (o->type) {
    case OBJ_POLE: {
        int top, arm_w;
        xb = center + side * (int)(hw + 0.6f);
        h = (int)(RACE_PROJ_F * 7.5f / d + 0.5f);          /* 7.5m 高电杆 */
        if (h < 4) h = 4;
        top = yb - h;
        if (top < (int)RACE_DYN_TOP) top = (int)RACE_DYN_TOP;
        w = 1 + (int)(RACE_PROJ_F * 0.22f / d);            /* 0.22m 杆径 */
        for (k = top; k <= yb; k++) race_obj_span(y0, rows, xb, k, w, C_POLE);
        arm_w = 2 + (int)(RACE_PROJ_F * 1.20f / d);        /* 1.2m 横担 */
        if (arm_w > 9) arm_w = 9;
        k = top + 2 + (int)(RACE_PROJ_F * 0.90f / d);
        if (k <= yb) race_obj_span(y0, rows, xb - arm_w / 2, k, arm_w, C_POLE_ARM);
        break;
    }
    case OBJ_POST: {
        int off, rh;
        off = 2 + (int)(RACE_PROJ_F * 0.35f / d);         /* 路缘外侧 0.35m */
        xb = center + side * (int)(hw + off);
        h = (int)(RACE_PROJ_F * 0.90f / d);               /* 0.9m 柱高 */
        if (h < 2) h = 2;
        w = (int)(RACE_PROJ_F * 0.12f / d);               /* 0.12m 宽 */
        if (w < 1) w = 1;
        for (k = yb - h; k <= yb; k++) race_obj_span(y0, rows, xb, k, w, C_POST);
        rh = h / 3;
        if (rh < 2) rh = 2;                               /* 顶部红反光段 */
        if (rh > h) rh = h;
        for (k = yb - h; k < yb - h + rh; k++) race_obj_span(y0, rows, xb, k, w, C_POST_RED);
        break;
    }
    case OBJ_BUSH: {
        h = (int)(RACE_PROJ_F * 1.20f / d + 0.5f);
        if (h < 2) h = 2;
        w = (int)(RACE_PROJ_F * 1.70f / d + 0.5f);
        if (w < 2) w = 2;
        for (k = 0; k < h; k++) {
            int yy = yb - h + 1 + k;
            int ww = w - (k % 3) * (w / 4);
            race_obj_span(y0, rows, xb - ww / 2, yy, ww, C_BUSH);
        }
        break;
    }
    case OBJ_GUARD: {
        int gx0, gx1, rh, posth;
        h = (int)(RACE_PROJ_F * 0.75f / d + 0.5f);       /* 0.75m 梁高 */
        if (h < 2) h = 2;
        w = (int)(RACE_PROJ_F * 7.0f / d + 0.5f);        /* 连续 7m 横梁 */
        if (w < 4) w = 4;
        if (side > 0) { gx0 = center + (int)(hw * 1.02f); gx1 = gx0 + w; }
        else          { gx1 = center - (int)(hw * 1.02f); gx0 = gx1 - w; }
        rh = (h > 3) ? 2 : 1;                            /* 横梁 1~2px */
        for (k = 0; k < rh; k++) race_obj_span(y0, rows, gx0, yb - h + k, gx1 - gx0, C_GUARD);
        posth = h + 4;                                   /* 立柱 */
        race_obj_span(y0, rows, gx0 + 1, yb - posth, 2, C_GUARD);
        race_obj_span(y0, rows, gx1 - 3, yb - posth, 2, C_GUARD);
        break;
    }
    default: { /* OBJ_SEAM：路面横向接缝（画在路面之后，近处 2~3px，远处 1px） */
        int halfw = (int)s_row_halfw[yb - HORIZON];
        int x0 = center - halfw + 2;
        int x1 = center + halfw - 2;
        int th = (int)(RACE_PROJ_F * 0.10f / d + 0.5f);   /* 10cm 接缝厚 */
        if (th < 1) th = 1;
        if (th > 4) th = 4;
        if (x1 <= x0) break;
        for (k = 0; k < th; k++) {
            if ((yb - k) < HORIZON) break;
            race_obj_span(y0, rows, x0, yb - k, x1 - x0, C_SEAM);
        }
        break;
    }
    }
}

/* v1e：分两批绘制——先杆/柱/灌木/护栏（路面之前），后接缝（路面之后） */
static void race_objs_draw_kind(int y0, int rows, uint8_t want_seam)
{
    uint8_t i;
    for (i = 0U; i < s_obj_n; i++) {
        const road_obj_t *o = &s_objs[i];
        uint8_t is_seam = (uint8_t)((o->type == OBJ_SEAM) ? 1U : 0U);
        if (is_seam == want_seam) race_obj_draw_one(y0, rows, o);
    }
}

/* 高速近场速度线（>120km/h，左右边缘白色短线） */
static void race_speed_lines_draw(int y0, int rows)
{
    int i;
    int n;
    /* v2e：只有高档位高速才出速度线（避免低速/低档噪点） */
    if ((s_hud_gear < 5U) || (s_hud_speed < 140U)) return;
    n = (s_hud_speed > 180U) ? 8 : 4;
    for (i = 0; i < n; i++) {
        float ph = s_dist_m * 6.0f + (float)i * 11.7f;
        int y = 88 + (int)fmodf(ph * 3.1f, 30.0f);
        int len = 10 + (int)fmodf(ph * 5.3f, 12.0f) +
                  ((s_hud_speed > 180U) ? 6 : 0);
        if ((i & 1) == 0) {
            int x = 2 + (int)fmodf(ph * 7.0f, 30.0f);
            hud_span(y0, rows, x, y, len, C_SPEEDLINE);
        } else {
            int x = RW - 2 - (int)fmodf(ph * 7.0f, 30.0f) - len;
            hud_span(y0, rows, x, y, len, C_SPEEDLINE);
        }
    }
}

/* ==== v1d：仪表拆分（静态进缓存 / 动态每帧重画） =========================== */
static void race_cluster_static(int y0, int rows)
{
    int i, t;
    const int cx = 86, cy = 144;
    const float d2r = 0.0174532925f;

    /* 白弧：屏幕角 237..120（经顶部扫过），半径 21..22；红区弧在左下 177..210 */
    for (i = 0; i < 360; i++) {
        int a = i;
        int is_white = ((a >= 237) || (a <= 120)) ? 1 : 0;
        int is_red = ((a >= 177) && (a <= 210)) ? 1 : 0;
        float af;
        if ((is_white == 0) && (is_red == 0)) continue;
        af = (float)a * d2r;
        for (t = 21; t <= 22; t++) {
            int px = cx + (int)((float)t * sinf(af));
            int py = cy - (int)((float)t * cosf(af));
            ck_span(y0, rows, px, py, 2, (is_white != 0) ? C_TACH_WHITE : C_TACH_RED);
        }
    }

    /* 13 个刻度：屏幕角 237+20i，半径 14..20，后 4 个红 */
    for (i = 0; i < 13; i++) {
        float a = (237.0f + 20.0f * (float)i) * d2r;
        float sx = sinf(a), sy = -cosf(a);
        uint16_t col = (i >= 9) ? C_TICK_RED : C_TICK_DIM;
        for (t = 14; t <= 20; t++) {
            int px = cx + (int)((float)t * sx);
            int py = cy + (int)((float)t * sy);
            ck_span(y0, rows, px, py, 1, col);
        }
    }

    /* 表盘中央静态 "7"（7000 rpm 上限）+ RPM / km/h / GEAR 标签 */
    hud_digit(y0, rows, cx - 8, cy - 10, 2, 7U, C_TACH_WHITE);
    small_text(y0, rows, cx - 6, cy + 4, "RPM", C_LABEL);
    small_text(y0, rows, 124, 150, "km/h", C_LABEL);
    small_text(y0, rows, 248, 150, "GEAR", C_LABEL);
}

static void race_cluster_dynamic(int y0, int rows)
{
    int i, t;
    const int cx = 86, cy = 144;
    const float d2r = 0.0174532925f;

    /* 换挡灯 6 颗：x=186+9i, y=124..126（4x3）；v2b：COUNTDOWN 时按 3-2-1 依次点亮 2 颗 */
    {
        int lit;
        if (s_state == RACE_ST_COUNTDOWN) {
            uint32_t el = HAL_GetTick() - s_cd_t0;
            lit = 2 + (int)(el / 800U) * 2;
            if (lit > 6) lit = 6;
        } else if (s_state == RACE_ST_RACE && (HAL_GetTick() - s_race_t0) < RACE_GO_MS) {
            lit = 6;   /* GO：全亮 */
        } else {
            lit = 0;
            for (i = 0; i < 6; i++) if (s_hud_rpm >= SHIFT_LED_RPM[i]) lit = i + 1;
        }
        for (i = 0; i < 6; i++) {
            uint16_t col;
            int x = 186 + i * 9;
            int y;
            if (s_state == RACE_ST_RACE) {
                if (i >= lit) col = C_LED_OFF;
                else col = (i < 2) ? C_LED_GREEN : ((i < 4) ? C_LED_AMBER : C_LED_RED);
            } else {
                col = (i < lit) ? ((i < 2) ? C_LED_GREEN : ((i < 4) ? C_LED_AMBER : C_LED_RED))
                                : C_LED_OFF;
            }
            for (y = 124; y <= 126; y++) ck_span(y0, rows, x, y, 4, col);
        }
    }

    /* 指针（白）+ 中心圆点 */
    {
        float ang = (237.0f + 240.0f * ((float)s_hud_rpm / 7000.0f)) * d2r;
        float sx = sinf(ang), sy = -cosf(ang);
        for (t = 5; t <= 15; t++) {
            int px = cx + (int)((float)t * sx);
            int py = cy + (int)((float)t * sy);
            ck_span(y0, rows, px, py, 1, C_TACH_WHITE);
        }
        hud_span(y0, rows, cx - 1, cy - 1, 3, C_TACH_RING);
    }

    /* 车速 3 位大字 + 挡位大字 */
    hud_digits3(y0, rows, 120, 124, 3, (uint32_t)s_hud_speed, C_TACH_WHITE, 1);
    hud_digit(y0, rows, 250, 119, 3, s_hud_gear, C_TACH_WHITE);
}

/* ==== v1d：仪表台静态区缓存（开机构建一次） ================================ */
static void race_build_bottom_cache(void)
{
    int y0, r;
    for (y0 = ROAD_BOTTOM; y0 < RH; y0 += BAND_H) {
        int rows = ((y0 + BAND_H) <= RH) ? BAND_H : (RH - y0);
        for (r = 0; r < rows; r++) race_fill_dash_row(y0 + r, &s_strip[r * RW]);
        race_cockpit_render(y0, rows);
        race_cluster_static(y0, rows);
        race_wheel_render(y0, rows);
        for (r = 0; r < rows; r++) {
            memcpy(s_bottom_bg[y0 - ROAD_BOTTOM + r], &s_strip[r * RW], (size_t)RW * 2U);
        }
    }
}

/* v2a：出界尘土粒子（HUD 层，位置由 LFSR 决定，近场散点） */
static void race_dust_draw(int y0, int rows)
{
    uint16_t sd = s_dust_seed;
    int i;

    int n = (s_off != 0U) ? 30 : 18;

    for (i = 0; i < n; i++) {
        int x, y, w;
        sd ^= (uint16_t)(sd << 7);
        sd ^= (uint16_t)(sd >> 9);
        sd ^= (uint16_t)(sd << 8);
        if (sd == 0U) sd = 0xACE1U;
        x = 20 + (int)(sd % 280U);
        sd ^= (uint16_t)(sd << 7);
        sd ^= (uint16_t)(sd >> 9);
        sd ^= (uint16_t)(sd << 8);
        y = 101 + (int)(sd % (uint32_t)(ROAD_BOTTOM - 101));   /* v2b：只在近场 y>100 */
        w = ((i % 3) == 0) ? 2 : 1;
        hud_span(y0, rows, x, y, w, ((i & 1) != 0) ? C_DUST2 : C_DUST);
    }
    s_dust_seed = sd;
}

/* v2c：粒子（火花/胎烟）——道路带顶部近场散点，数量上限小 */
static uint16_t race_rand16(void)
{
    uint16_t v = s_pfx_seed;
    v ^= (uint16_t)(v << 7);
    v ^= (uint16_t)(v >> 9);
    v ^= (uint16_t)(v << 8);
    s_pfx_seed = v;
    return v;
}

static void race_spark_burst(int cx, int cy, int n)
{
    int i;
    for (i = 0; i < n; i++) {
        race_pfx_t *p = &s_sparks[s_spark_next];
        s_spark_next = (uint8_t)((s_spark_next + 1U) % RACE_SPARK_MAX);
        p->x = (int16_t)clampi(cx + (int)(race_rand16() % 15U) - 7, 2, RW - 2);
        p->y = (int16_t)clampi(cy + (int)(race_rand16() % 7U) - 3, HORIZON + 8, ROAD_BOTTOM - 1);
        p->vx = (int8_t)((int)(race_rand16() % 9U) - 4);
        p->vy = (int8_t)(-1 - (int)(race_rand16() % 3U));
        p->ttl = (uint8_t)(120U + (race_rand16() % 220U));   /* 120~340ms */
        p->life = p->ttl;
    }
}

static void race_smoke_puff(int cx, int cy, int outward)
{
    race_pfx_t *p = &s_smoke[s_smoke_next];
    s_smoke_next = (uint8_t)((s_smoke_next + 1U) % RACE_SMOKE_MAX);
    p->x = (int16_t)clampi(cx + (int)(race_rand16() % 7U) - 3, 2, RW - 2);
    p->y = (int16_t)clampi(cy + (int)(race_rand16() % 6U), HORIZON + 20, ROAD_BOTTOM - 2);
    p->vx = (int8_t)(outward + (int)((int)(race_rand16() % 3U) - 1));
    p->vy = (int8_t)(-1 - (int)(race_rand16() % 2U));
    p->ttl = (uint8_t)(220U + (race_rand16() % 220U));       /* 220~440ms */
    p->life = p->ttl;
}

static void race_particles_update(float dt)
{
    uint32_t ms = (uint32_t)(dt * 1000.0f);
    int i;
    if (ms == 0U) ms = 1U;
    for (i = 0; i < (int)RACE_SPARK_MAX; i++) {
        race_pfx_t *p = &s_sparks[i];
        if (p->life == 0U) continue;
        p->vy = (int8_t)clampi((int)p->vy + 1, -8, 8);       /* 重力 */
        p->x = (int16_t)clampi((int)p->x + (int)p->vx, 0, RW - 1);
        p->y = (int16_t)clampi((int)p->y + (int)p->vy, HORIZON, ROAD_BOTTOM - 1);
        p->life = (p->life > ms) ? (uint8_t)(p->life - ms) : 0U;
    }
    for (i = 0; i < (int)RACE_SMOKE_MAX; i++) {
        race_pfx_t *p = &s_smoke[i];
        if (p->life == 0U) continue;
        p->x = (int16_t)clampi((int)p->x + (int)p->vx, 0, RW - 1);
        p->y = (int16_t)clampi((int)p->y + (int)p->vy, HORIZON, ROAD_BOTTOM - 2);
        p->life = (p->life > ms) ? (uint8_t)(p->life - ms) : 0U;
    }
}

static void race_particles_draw(int y0, int rows)
{
    int i;
    for (i = 0; i < (int)RACE_SPARK_MAX; i++) {
        const race_pfx_t *p = &s_sparks[i];
        if (p->life == 0U) continue;
        hud_span(y0, rows, p->x, p->y, 1, ((p->life >> 6) & 1U) ? C_SPARK2 : C_SPARK);
        if (p->life > 240U) hud_span(y0, rows, p->x + 1, p->y, 1, C_SPARK);
    }
    for (i = 0; i < (int)RACE_SMOKE_MAX; i++) {
        const race_pfx_t *p = &s_smoke[i];
        if (p->life == 0U) continue;
        if (p->y <= (HORIZON + 24)) continue;                /* 只近场 */
        hud_span(y0, rows, p->x, p->y, 2, ((p->life >> 7) & 1U) ? C_SMOKE2 : C_SMOKE);
        if (p->life > 260U) hud_span(y0, rows, p->x + 1, p->y - 1, 1, C_SMOKE2);
    }
}

static void race_particles_reset(void)
{
    int i;
    for (i = 0; i < (int)RACE_SPARK_MAX; i++) { s_sparks[i].life = 0U; }
    for (i = 0; i < (int)RACE_SMOKE_MAX; i++) { s_smoke[i].life = 0U; }
    s_smoke_t = 0U;
}

/* v2b：出界提示改为上方空白区居中小字（3x5，2.5Hz 闪）；不再压车/路 */
static void race_offtrack_hud(int y0, int rows)
{
    if (((HAL_GetTick() / 200U) & 1U) != 0U) return;
    /* v2d：放大到 2 倍 5x7 + 暗影，放在路面上方空白区 */
    hud_text5(y0, rows, 101, 75, 2, "OFF TRACK", C_CAR_SHAD);
    hud_text5(y0, rows, 100, 74, 2, "OFF TRACK", C_LED_RED);
}

/* ==== v2b：比赛流程 / 计时 / HUD ========================================== */
static void race_fmt_time(char *buf, uint32_t ms)
{
    uint32_t m = ms / 60000U;
    uint32_t sec = (ms / 1000U) % 60U;
    uint32_t t10 = (ms / 100U) % 10U;
    int i = 0;
    if (m >= 10U) { buf[i++] = (char)('0' + (m / 10U) % 10U); }
    buf[i++] = (char)('0' + (m % 10U));
    buf[i++] = ':';
    buf[i++] = (char)('0' + (sec / 10U));
    buf[i++] = (char)('0' + (sec % 10U));
    buf[i++] = '.';
    buf[i++] = (char)('0' + t10);
    buf[i] = '\0';
}

static void race_start_countdown(uint32_t now)
{
    s_state = RACE_ST_COUNTDOWN;
    s_cd_t0 = now;
    s_cd_step = 0U;
    s_speed_ms = 0.0f;
    s_car_x = 0.0f;
    s_steer_s = 0.0f;
    s_steer_target = 0;
    s_enc_steps = 0;
    s_lap = 1U;
    s_cp = 0U;
    s_lap_dist = 0.0f;
    s_race_dist = 0.0f;
    s_lap_ms = 0U;
    s_gear_cur = 1U;                     /* v2f：回到 1 挡重新起步 */
    s_gear_t0  = HAL_GetTick();
    s_best_lap = 0U;
    s_total_ms = 0U;
    s_hit_n = 0U;
    s_wall_n = 0U;
    s_off_n = 0U;
    s_off_pen_n = 0U;
    s_off_recover_ms = 0U;
    s_wall_assist_ms = 0U;
    s_lat_v = 0.0f;
    s_enc_ev_n = 0U;
    s_enc_ev_t = 0U;
    s_off = 0U;
    s_off_ms = 0U;
    s_pen_pull_ms = 0U;
    s_shake_ms = 0U;
    s_view_dx = 0;
    s_pass_n = 0U;
    s_pos = 1U;
    s_dust_seed = 0xACE1U;
    race_particles_reset();
    s_banner_kind = 0U;
    s_pos_prev = 0U;
    {
        int li;
        for (li = 0; li < 3; li++) s_lap_t[li] = 0U;
    }
    usb_printf("[RACE] state=COUNTDOWN\r\n");
}

static void race_finish(uint32_t now)
{
    s_state = RACE_ST_FINISH;
    s_total_ms = now - s_race_t0;
    s_speed_ms = 0.0f;
    race_audio_hook_event(RACE_AE_FINISH);
    usb_printf("[RACE] finish total=%lums best=%lums pos=%u pass=%lu passby=%lu\r\n",
               (unsigned long)s_total_ms, (unsigned long)s_best_lap,
               (unsigned)s_pos, (unsigned long)s_pass_n, (unsigned long)s_pass_by_n);
}

static void race_state_step(uint32_t now)
{
    uint8_t thr_edge = (uint8_t)((s_thr_held != 0U) && (s_prev_thr == 0U));
    uint8_t brk_edge = (uint8_t)((s_brk_held != 0U) && (s_prev_brk == 0U));

    switch (s_state) {
    case RACE_ST_MENU:
        if (s_menu_wait_release != 0U) {
            /* v2f3：开赛键固定用油门（PC13），且要先松开；这样刹车钮坏线卡住也不会自动开赛 */
            if (s_thr_held == 0U) s_menu_wait_release = 0U;
            s_menu_hold_t0 = 0U;
            break;
        }
        /* v2f3：油门（PC13）长按 800ms 开赛（编码器没有/坏线时也能玩） */
        if (s_thr_held != 0U) {
            if (s_menu_hold_t0 == 0U) s_menu_hold_t0 = now;
            else if ((uint32_t)(now - s_menu_hold_t0) >= RACE_MENU_HOLD_MS) {
                s_menu_hold_t0 = 0U;
                race_start_countdown(now);
            }
        } else {
            s_menu_hold_t0 = 0U;
        }
        break;
    case RACE_ST_COUNTDOWN:
        if ((uint32_t)(now - s_cd_t0) >= RACE_COUNTDOWN_MS) {
            s_state = RACE_ST_RACE;
            s_race_t0 = now;
            s_lap_t0 = now;
            s_lap_ms = 0U;
            s_lap = 1U;
            s_cp = 0U;
            s_lap_dist = 0.0f;
            s_pass_n = 0U;
            s_pass_by_n = 0U;
            s_car_ahead[0] = s_car_ahead[1] = s_car_ahead[2] = 1U;
            s_car_lapped[0] = s_car_lapped[1] = s_car_lapped[2] = 0U;
            usb_printf("[RACE] state=RACE laps=%u\r\n", (unsigned)RACE_LAPS);
        }
        break;
    case RACE_ST_FINISH:
        if ((thr_edge != 0U) || (brk_edge != 0U)) {
            s_state = RACE_ST_MENU;
            s_menu_wait_release = 1U;
            s_menu_hold_t0 = 0U;
            s_speed_ms = 0.0f;
            usb_printf("[RACE] state=MENU\r\n");
        }
        break;
    default:
        break;
    }
    s_prev_thr = s_thr_held;
    s_prev_brk = s_brk_held;
}

/* RACE 状态每帧：里程/检查点/圈速/名次/超车（在 race_update 末尾调用） */
static void race_game_update(float dt)
{
    uint32_t now = HAL_GetTick();
    float adv = s_speed_ms * dt;
    int i;

    if (s_state != RACE_ST_RACE) return;

    s_lap_dist += adv;
    s_race_dist += adv;
    s_lap_ms = now - s_lap_t0;

    /* 检查点：每 500m 一个，顺序计数 */
    while ((s_cp < RACE_CP_PER_LAP) &&
           (s_lap_dist >= (float)(s_cp + 1U) * RACE_CP_M)) {
        s_cp++;
        usb_printf("[RACE] cp lap=%u cp=%u t=%lums total=%lums\r\n",
                   (unsigned)s_lap, (unsigned)s_cp, (unsigned long)s_lap_ms,
                   (unsigned long)(now - s_race_t0));
    }

    /* 过起点线：必须过满 3 个检查点才算一圈 */
    while (s_lap_dist >= RACE_LAP_M) {
        if (s_cp >= RACE_CP_PER_LAP) {
            uint32_t lap_ms = now - s_lap_t0;
            if (s_lap <= 3U) s_lap_t[s_lap - 1U] = lap_ms;      /* v2c：分段成绩 */
            if ((s_best_lap == 0U) || (lap_ms < s_best_lap)) s_best_lap = lap_ms;
            usb_printf("[RACE] lap n=%u time=%lums best=%lums total=%lums\r\n",
                       (unsigned)s_lap, (unsigned long)lap_ms,
                       (unsigned long)s_best_lap,
                       (unsigned long)(now - s_race_t0));
            if (s_lap >= RACE_LAPS) {
                race_finish(now);
                return;
            }
            s_lap++;
            s_lap_dist -= RACE_LAP_M;
            s_cp = 0U;
            s_lap_t0 = now;
        } else {
            /* 漏检查点：不计数（正常路径不会发生，保底防卡死） */
            usb_printf("[RACE] lap invalid cp=%u\r\n", (unsigned)s_cp);
            s_lap_dist = RACE_LAP_M - 1.0f;
            return;
        }
    }

    /* v2e4：绝对里程排名（AI world 单调递增；被套圈车不参与名次/超车计数） */
    s_pos = 1U;
    for (i = 0; i < 3; i++) {
        uint8_t ahead = 0U;
        if ((s_car_lapped[i] == 0U) && (s_cars[i].world > s_race_dist)) ahead = 1U;
        if ((ahead == 0U) && (s_car_ahead[i] != 0U)) {
            s_pass_n++;
            usb_printf("[RACE] pass car=%u n=%lu pos=%u\r\n",
                       (unsigned)i, (unsigned long)s_pass_n, (unsigned)s_pos);
        } else if ((ahead != 0U) && (s_car_ahead[i] == 0U)) {
            s_pass_by_n++;
            usb_printf("[RACE] passed car=%u by=%lu\r\n",
                       (unsigned)i, (unsigned long)s_pass_by_n);
        }
        s_car_ahead[i] = ahead;
        if (ahead != 0U) s_pos++;
    }
    if (s_pos > RACE_POS_MAX) s_pos = RACE_POS_MAX;
    /* v2e4：名次变化 -> 滑入式横幅（超车绿 / 被超红）+ 音效钩子 */
    if ((s_pos_prev != 0U) && (s_pos != s_pos_prev)) {
        s_banner_kind = (s_pos < s_pos_prev) ? 1U : 2U;
        s_banner_t0 = now;
        race_audio_hook_event(RACE_AE_OVERTAKE);
    }
    s_pos_prev = s_pos;
}

/* RACE HUD：顶部两行（LAP/POS/TIME/BEST/DIST），5x7 scale1 */
static void race_race_hud(int y0, int rows)
{
    char buf[16];

    hud_text5(y0, rows, 4, 66, 1, "LAP ", C_TACH_WHITE);
    buf[0] = (char)('0' + s_lap);
    buf[1] = '/';
    buf[2] = (char)('0' + RACE_LAPS);
    buf[3] = '\0';
    hud_text5(y0, rows, 4 + 5 * 6, 66, 1, buf, C_TACH_WHITE);

    hud_text5(y0, rows, 250, 66, 1, "POS ", C_TACH_WHITE);
    buf[0] = (char)('0' + s_pos);
    buf[1] = '/';
    buf[2] = '0' + (char)RACE_POS_MAX;
    buf[3] = '\0';
    {
        uint16_t pc = C_TACH_WHITE;
        if (s_banner_kind != 0U) {
            uint32_t be = (uint32_t)(HAL_GetTick() - s_banner_t0);
            if (((be / 120U) & 1U) == 0U) pc = C_LED_AMBER;
        }
        hud_text5(y0, rows, 250 + 4 * 6, 66, 1, buf, pc);
    }

    race_fmt_time(buf, s_lap_ms);
    hud_text5(y0, rows, 4, 74, 1, "T ", C_TACH_WHITE);
    hud_text5(y0, rows, 4 + 2 * 6, 74, 1, buf, C_TACH_WHITE);

    if (s_best_lap != 0U) {
        race_fmt_time(buf, s_best_lap);
        hud_text5(y0, rows, 224, 74, 1, "BEST ", C_TACH_WHITE);
        hud_text5(y0, rows, 224 + 5 * 6, 74, 1, buf, C_LED_AMBER);
    }

    /* 里程：本圈进度 / 1500m */
    {
        uint32_t d = (uint32_t)(s_lap_dist + 0.5f);
        char b2[12];
        b2[0] = 'D'; b2[1] = ' ';
        b2[2] = (char)('0' + (d / 1000U) % 10U);
        b2[3] = (char)('0' + (d / 100U) % 10U);
        b2[4] = (char)('0' + (d / 10U) % 10U);
        b2[5] = 'M';
        b2[6] = '\0';
        hud_text5(y0, rows, 4, 82, 1, b2, C_TACH_WHITE);
    }
}

/* v2e4：名次横幅三角箭头（up=1 上三角 / 0 下三角，4 行高） */
static void hud_arrow(int y0, int rows, int cx, int ytop, uint8_t up, uint16_t col)
{
    int r;
    for (r = 0; r < 4; r++) {
        int w = (up != 0U) ? (1 + 2 * r) : (7 - 2 * r);
        hud_span(y0, rows, cx - (w - 1) / 2, ytop + r, w, col);
    }
}

/* v2c：文字底框（深色实心底带，替代半透明） */
static void hud_panel(int y0, int rows, int x, int y, int w, int h)
{
    int j;
    for (j = y; j < y + h; j++) hud_span(y0, rows, x, j, w, C_VEIL);
}

/* v2c：带 1px 暗影的大字（黄昏背景可读性） */
static void hud_text5_shadow(int y0, int rows, int x, int y, int scale, const char *t, uint16_t col)
{
    hud_text5(y0, rows, x + 1, y + 1, scale, t, C_CAR_SHAD);
    hud_text5(y0, rows, x, y, scale, t, col);
}

/* MENU / COUNTDOWN / FINISH 叠加层（画在道路带内，GPS 每帧刷新） */
static void race_state_overlay(int y0, int rows)
{
    uint32_t now = HAL_GetTick();
    char buf[16];

    if (s_state == RACE_ST_MENU) {
        /* v2c：标题暗影 + 底框；提示两行与 LAPS 行拉开间距（全部 > y64 道路带） */
        hud_text5_shadow(y0, rows, 82, 66, 2, "RACE DEMO", C_TACH_WHITE);
        hud_panel(y0, rows, 70, 84, 180, 32);
        hud_text5(y0, rows, 100, 88, 1, "HOLD BRAKE", C_LED_AMBER);
        hud_text5(y0, rows, 100, 96, 1, "TO START", C_LED_AMBER);
        hud_text5(y0, rows, 88, 108, 1, "3 LAPS 1500M", C_TACH_WHITE);
    } else if (s_state == RACE_ST_COUNTDOWN) {
        uint32_t el = now - s_cd_t0;
        int step = (int)(el / 1000U);
        char big[4];
        if (step <= 2) big[0] = (char)('3' - step); else big[0] = 'G';
        big[1] = '\0';
        hud_panel(y0, rows, 100, 64, 120, 10);
        hud_text5(y0, rows, 110, 66, 1, "GET READY", C_TACH_WHITE);
        if (step <= 2) {
            hud_text5_shadow(y0, rows, 147, 78, 5, big, C_LED_RED);
        } else {
            hud_text5_shadow(y0, rows, 130, 78, 5, "GO", C_LED_GREEN);
        }
    } else if (s_state == RACE_ST_RACE) {
        if ((uint32_t)(now - s_race_t0) < RACE_GO_MS) {
            hud_text5_shadow(y0, rows, 130, 78, 5, "GO", C_LED_GREEN);
        }
        race_race_hud(y0, rows);
        /* v2e3 G：超车提示（玩家接近前车 10~25m 且差速 >2m/s，HUD 闪绿色上箭头） */
        if ((int32_t)(s_overtake_hint_ms - now) > 0) {
            hud_text5(y0, rows, 152, 86, 1, "^", C_LED_GREEN);
        }
        if (s_off != 0U) race_offtrack_hud(y0, rows);
        if (s_banner_kind != 0U) {
            uint32_t el = now - s_banner_t0;
            int dx = 0;
            if (el < RACE_BANNER_IN_MS) {
                dx = (int)((RACE_BANNER_IN_MS - el) * 64U / RACE_BANNER_IN_MS);
            } else if (el >= (RACE_BANNER_IN_MS + RACE_BANNER_HOLD_MS)) {
                uint32_t e2 = el - RACE_BANNER_IN_MS - RACE_BANNER_HOLD_MS;
                dx = (int)(e2 * 64U / RACE_BANNER_OUT_MS);
            }
            if (dx < 64) {
                uint16_t bc = (s_banner_kind == 1U) ? C_LED_GREEN : C_LED_RED;
                int bx = 246 + dx;
                char bb[8];
                hud_panel(y0, rows, bx, 86, 62, 12);
                hud_arrow(y0, rows, bx + 6, 88, (s_banner_kind == 1U) ? 1U : 0U, bc);
                bb[0] = 'P'; bb[1] = (char)('0' + (char)s_pos); bb[2] = '\0';
                hud_text5(y0, rows, bx + 12, 88, 1, bb, bc);
            }
        }
    } else if (s_state == RACE_ST_FINISH) {
        int li;
        /* v2c：结果页增强——底框、TOTAL/BEST、POS 大字、LAP1/2/3 分段 */
        hud_panel(y0, rows, 52, 64, 218, 54);
        hud_text5_shadow(y0, rows, 100, 66, 2, "FINISH", C_TACH_WHITE);
        race_fmt_time(buf, s_total_ms);
        hud_text5(y0, rows, 62, 82, 1, "TOTAL ", C_TACH_WHITE);
        hud_text5(y0, rows, 62 + 6 * 6, 82, 1, buf, C_TACH_WHITE);
        race_fmt_time(buf, s_best_lap);
        hud_text5(y0, rows, 62, 90, 1, "BEST  ", C_TACH_WHITE);
        hud_text5(y0, rows, 62 + 6 * 6, 90, 1, buf, C_LED_AMBER);
        for (li = 0; li < 3; li++) {
            char lb[12];
            lb[0] = 'L'; lb[1] = (char)('1' + li); lb[2] = ' ';
            if (s_lap_t[li] != 0U) {
                race_fmt_time(&lb[3], s_lap_t[li]);
            } else {
                lb[3] = '-'; lb[4] = '-'; lb[5] = '-'; lb[6] = '\0';
            }
            hud_text5(y0, rows, 62, 98 + li * 6, 1, lb,
                      (s_lap_t[li] != 0U) ? C_TACH_WHITE : C_LABEL);
        }
        {
            char b2[8];
            b2[0] = 'P'; b2[1] = (char)('0' + s_pos); b2[2] = '\0';
            hud_text5(y0, rows, 246, 66, 2, b2,
                      (s_pos == 1U) ? C_LED_AMBER : C_TACH_WHITE);
        }
        if (((now / 400U) & 1U) == 0U) {
            hud_text5(y0, rows, 200, 110, 1, "PRESS KEY", C_LED_RED);
        }
    }
}

/* ==== v1d：一帧横带渲染（只填 s_strip，不推屏） ============================ */
static void race_render_band_dynamic(int y0, int rows)
{
    int r;

    /* 1) 静态天空 / 草地地面（路面稍后叠加）/ 仪表台缓存 */
    for (r = 0; r < rows; r++) {
        int y = y0 + r;
        uint16_t *dst = &s_strip[r * RW];
        if (y < HORIZON) {
            race_draw_sky_row(y, dst);
        } else if (y < ROAD_BOTTOM) {
            /* v1h：草地只填路两侧，路面交给 race_road_row_overlay（省约一半像素写） */
            int i = y - HORIZON;
            int c = (int)s_row_center[i];
            int hw2 = (int)s_row_halfw[i] + 4;
            uint16_t gc = s_row_grass[i];
            race_fill_span(dst, 0, c - hw2 - 1, gc);
            race_fill_span(dst, c + hw2 + 1, RW - 1, gc);
        } else {
            memcpy(dst, s_bottom_bg[y - ROAD_BOTTOM], (size_t)RW * 2U);
        }
    }

    race_dirty_reset();
    if (y0 < ROAD_BOTTOM) {
        /* 2) 路边物体（可跨越天空/草地带；记录脏区供天际带推屏） */
        race_objs_draw_kind(y0, rows, 0U);
        /* 3) 路面叠加（在物体之上，避免杆脚被草地吃掉） */
        for (r = 0; r < rows; r++) {
            int y = y0 + r;
            if ((y >= HORIZON) && (y < ROAD_BOTTOM)) race_road_row_overlay(y, &s_strip[r * RW]);
        }
        /* 4) 路面横纹（在路面之上）+ v2d 草地纹理/土路 */
        race_objs_draw_kind(y0, rows, 1U);
        race_grass_tex(y0, rows);
        /* v2d：出界时屏幕左右红色边缘警示（2.5Hz 闪） */
        if ((s_off != 0U) && (((HAL_GetTick() / 400U) & 1U) == 0U)) {
            int rr;
            for (rr = 0; rr < rows; rr++) {
                int y = y0 + rr;
                uint16_t *d;
                if ((y < HORIZON) || (y >= ROAD_BOTTOM)) continue;
                d = &s_strip[rr * RW];
                d[0] = C_LED_RED; d[1] = C_LED_RED; d[2] = C_LED_RED;
                d[RW - 1] = C_LED_RED; d[RW - 2] = C_LED_RED; d[RW - 3] = C_LED_RED;
            }
        }
        /* 5) 速度线 / AI 车 / A 柱（只在道路区） */
        if ((y0 + rows) > HORIZON) {
            race_speed_lines_draw(y0, rows);
            race_cars_overlay(y0, rows);
            race_particles_draw(y0, rows);
            race_apillar_road(y0, rows);
            if (s_off != 0U) race_dust_draw(y0, rows);
            race_state_overlay(y0, rows);
        }
    }
    if ((y0 + rows) > ROAD_BOTTOM) race_cluster_dynamic(y0, rows);
}

/* ==== v1d：一帧横带推屏（整宽或仪表屏窗口；返回字节数） ==================== */
static uint32_t race_flush_band(int y0, int rows, int x0, int x1)
{
    uint32_t bytes;
    int r;

    if ((x0 == 0) && (x1 == RW - 1)) {
        bytes = (uint32_t)RW * (uint32_t)rows * 2U;
        lcd_set_address(s_lcd, 0, (uint16_t)y0, (uint16_t)(RW - 1), (uint16_t)(y0 + rows - 1));
        lcd_write_bulk(s_lcd->io, (uint8_t *)s_strip, bytes);
    } else {
        bytes = 0U;
        for (r = 0; r < rows; r++) {
            int y = y0 + r;
            lcd_set_address(s_lcd, (uint16_t)x0, (uint16_t)y, (uint16_t)x1, (uint16_t)y);
            lcd_write_bulk(s_lcd->io, (uint8_t *)&s_strip[r * RW + x0],
                           (uint32_t)(x1 - x0 + 1) * 2U);
            bytes += (uint32_t)(x1 - x0 + 1) * 2U;
        }
    }
    if (hspi3.ErrorCode != HAL_SPI_ERROR_NONE) {
        hspi3.ErrorCode = HAL_SPI_ERROR_NONE;
        s_prof_err++;
    }
    return bytes;
}

/* 标题/扫表动画用：legacy 全绘一条带（座舱+圆表+方向盘每次都画，1s 内只用一次） */
static void race_draw_band(int y0, int rows)
{
    int r;

    for (r = 0; r < rows; r++) {
        int y = y0 + r;
        uint16_t *dst = &s_strip[r * RW];

        if (y < HORIZON) {
            race_draw_sky_row(y, dst);
        } else if (y < ROAD_BOTTOM) {
            race_draw_road_row(y, dst);
        } else {
            race_fill_dash_row(y, dst);
        }
    }
    race_cars_overlay(y0, rows);

    /* 座舱 A 叠加：车框 -> 仪表 -> 方向盘（在场景之后、推屏之前） */
    race_cockpit_render(y0, rows);
    race_cluster_render(y0, rows);
    race_wheel_render(y0, rows);

    /* 一条横带 = 一次 set_address + 一次 bulk（像素已 CSW） */
    lcd_set_address(s_lcd, 0, (uint16_t)y0, RW - 1, (uint16_t)(y0 + rows - 1));
    lcd_write_bulk(s_lcd->io, (uint8_t *)s_strip, (uint32_t)RW * (uint32_t)rows * 2U);
}

/* ---- 对外接口 -------------------------------------------------------------- */
/* v1f 诊断/绘制流水函数定义 */

/* ==== v1f：SPI DMA 双缓冲 / 批量窗口写 / 启动自检 ======================== */
static void race_dma_init(void)
{
    __HAL_RCC_DMA1_CLK_ENABLE();
    hdma_spi3_tx.Instance = DMA1_Stream5;
    hdma_spi3_tx.Init.Channel = DMA_CHANNEL_0;
    hdma_spi3_tx.Init.Direction = DMA_MEMORY_TO_PERIPH;
    hdma_spi3_tx.Init.PeriphInc = DMA_PINC_DISABLE;
    hdma_spi3_tx.Init.MemInc = DMA_MINC_ENABLE;
    hdma_spi3_tx.Init.PeriphDataAlignment = DMA_PDATAALIGN_BYTE;
    hdma_spi3_tx.Init.MemDataAlignment = DMA_MDATAALIGN_BYTE;
    hdma_spi3_tx.Init.Mode = DMA_NORMAL;
    hdma_spi3_tx.Init.Priority = DMA_PRIORITY_HIGH;
    hdma_spi3_tx.Init.FIFOMode = DMA_FIFOMODE_DISABLE;
    if (HAL_DMA_Init(&hdma_spi3_tx) != HAL_OK) {
        s_dma_err = 1U;
        return;
    }
    __HAL_LINKDMA(&hspi3, hdmatx, hdma_spi3_tx);
    HAL_NVIC_SetPriority(DMA1_Stream5_IRQn, 6U, 0U);
    HAL_NVIC_EnableIRQ(DMA1_Stream5_IRQn);
    s_dma_done = 1U;
    s_dma_ready = 1U;
}

void DMA1_Stream5_IRQHandler(void)
{
    HAL_DMA_IRQHandler(&hdma_spi3_tx);
}

void HAL_SPI_TxCpltCallback(SPI_HandleTypeDef *hspi)
{
    if (hspi->Instance == SPI3) s_dma_done = 1U;
}

void HAL_SPI_ErrorCallback(SPI_HandleTypeDef *hspi)
{
    if (hspi->Instance == SPI3) {
        s_dma_err = 1U;
        s_dma_done = 1U;
    }
}

static void race_dma_wait(uint32_t *wait_cyc)
{
    uint32_t t0, spin = 0U;
    if (s_dma_ready == 0U) return;
    t0 = DWT->CYCCNT;
    while (s_dma_done == 0U) {
        if (++spin > 500000U) { s_dma_err = 1U; s_dma_ready = 0U; s_dma_done = 1U; break; }
    }
    *wait_cyc += DWT->CYCCNT - t0;
}

static void race_dma_start(const uint16_t *buf, uint16_t bytes)
{
    if (bytes == 0U) return;
    /* v1g：lcd_set_address() 末尾会写 0x2C 并把 DC 置回 0（命令态），
     * DMA 快速路径绕过了 lcd_write_bulk()，因此必须自己先把 DC 置 1（数据态）。 */
    lcd_io_dc(s_lcd->io, 1);
    if (s_dma_ready == 0U) {
        lcd_write_bulk(s_lcd->io, (uint8_t *)buf, (uint32_t)bytes);
        return;
    }
    s_dma_done = 0U;
    if (HAL_SPI_Transmit_DMA(&hspi3, (uint8_t *)buf, bytes) != HAL_OK) {
        s_dma_err = 1U;
        s_dma_ready = 0U;   /* DMA 不可用：后续退回阻塞写 */
        s_dma_done = 1U;
    }
}

static uint32_t race_spi_us_blk(const uint8_t *buf, uint16_t len)
{
    uint32_t t0 = DWT->CYCCNT;
    (void)HAL_SPI_Transmit(&hspi3, (uint8_t *)buf, len, 1000U);
    return race_cyc_to_us(DWT->CYCCNT - t0);
}

static uint32_t race_diag_mbps10(uint32_t bytes, uint32_t us)
{
    if (us == 0U) return 0U;
    return (uint32_t)(((uint64_t)bytes * 10U * 1000000U) / ((uint64_t)us * 1048576U));
}

/* A0：上电自检（屏顶 8 行写黑，标题动画随后整屏重绘） */
static void race_spi_selftest(void)
{
    uint8_t *buf = (uint8_t *)s_strip;
    uint32_t t0, wc = 0U;

    s_diag.hclk = HAL_RCC_GetHCLKFreq();
    s_diag.pclk1 = HAL_RCC_GetPCLK1Freq();
    s_diag.pclk2 = HAL_RCC_GetPCLK2Freq();
    s_diag.cr1 = (uint16_t)(SPI3->CR1 & 0xFFFFU);
    s_diag.presc = (uint8_t)RACE_SPI_PRESC;
    s_diag.spi_ok = s_spi_ok;
    {
        extern uint32_t _ebss;
        s_diag.ram = (uint32_t)((uintptr_t)&_ebss - (uintptr_t)0x20000000U);
    }

    lcd_set_address(s_lcd, 0, 0, RW - 1, (uint16_t)(BAND_H - 1));
    lcd_io_dc(s_lcd->io, 1);   /* v1g：自检写的是像素数据 */
    memset(buf, 0, 4096U);
    s_diag.us_blk4096 = race_spi_us_blk(buf, 4096U);
    s_diag.us_blk640 = race_spi_us_blk(buf, 640U);
    s_diag.us_blk528 = race_spi_us_blk(buf, 528U);

    t0 = DWT->CYCCNT;
    race_dma_start((const uint16_t *)buf, 4096U);
    race_dma_wait(&wc);
    s_diag.us_dma4096 = race_cyc_to_us(DWT->CYCCNT - t0);

    /* presc=4（12Mbit）对照，测完恢复配置值 */
#if (RACE_SPI_PRESC == 2)
    hspi3.Init.BaudRatePrescaler = SPI_BAUDRATEPRESCALER_4;
    if (HAL_SPI_Init(&hspi3) == HAL_OK) {
        s_diag.us_blk4096_p4 = race_spi_us_blk(buf, 4096U);
    }
    hspi3.Init.BaudRatePrescaler = SPI_BAUDRATEPRESCALER_2;
    (void)HAL_SPI_Init(&hspi3);
#else
    hspi3.Init.BaudRatePrescaler = SPI_BAUDRATEPRESCALER_2;
    if (HAL_SPI_Init(&hspi3) == HAL_OK) {
        s_diag.us_blk4096_p4 = race_spi_us_blk(buf, 4096U);
    }
    hspi3.Init.BaudRatePrescaler = SPI_BAUDRATEPRESCALER_4;
    (void)HAL_SPI_Init(&hspi3);
#endif
}

/* 诊断行延迟到 1.5s（USB 枚举完成）后打印一次 */
static void race_diag_print(void)
{
    uint32_t mb10;

    usb_printf("[RACE] clk hclk=%lu pclk1=%lu pclk2=%lu cr1=0x%04X\r\n",
               (unsigned long)s_diag.hclk, (unsigned long)s_diag.pclk1,
               (unsigned long)s_diag.pclk2, (unsigned)s_diag.cr1);

    mb10 = race_diag_mbps10(4096U, s_diag.us_blk4096);
    usb_printf("[RACE] spitest bytes=%lu us=%lu MBps=%u.%u presc=%u\r\n",
               4096UL, (unsigned long)s_diag.us_blk4096,
               (unsigned)(mb10 / 10U), (unsigned)(mb10 % 10U), (unsigned)s_diag.presc);
    mb10 = race_diag_mbps10(640U, s_diag.us_blk640);
    usb_printf("[RACE] spitest bytes=%lu us=%lu MBps=%u.%u presc=%u\r\n",
               640UL, (unsigned long)s_diag.us_blk640,
               (unsigned)(mb10 / 10U), (unsigned)(mb10 % 10U), (unsigned)s_diag.presc);
    mb10 = race_diag_mbps10(528U, s_diag.us_blk528);
    usb_printf("[RACE] spitest bytes=%lu us=%lu MBps=%u.%u presc=%u\r\n",
               528UL, (unsigned long)s_diag.us_blk528,
               (unsigned)(mb10 / 10U), (unsigned)(mb10 % 10U), (unsigned)s_diag.presc);
    mb10 = race_diag_mbps10(4096U, s_diag.us_dma4096);
    usb_printf("[RACE] spitest dma bytes=%lu us=%lu MBps=%u.%u presc=%u\r\n",
               4096UL, (unsigned long)s_diag.us_dma4096,
               (unsigned)(mb10 / 10U), (unsigned)(mb10 % 10U), (unsigned)s_diag.presc);
    mb10 = race_diag_mbps10(4096U, s_diag.us_blk4096_p4);
    usb_printf("[RACE] spitest bytes=%lu us=%lu MBps=%u.%u presc=4\r\n",
               4096UL, (unsigned long)s_diag.us_blk4096_p4,
               (unsigned)(mb10 / 10U), (unsigned)(mb10 % 10U));

    usb_printf("[RACE] init presc=%u spi_ok=%d ram=%u batch=1 dma=%u cl15fps=1\r\n",
               (unsigned)s_diag.presc, (int)s_diag.spi_ok,
               (unsigned)s_diag.ram, (unsigned)s_dma_ready);
}

/* v1h：本帧哪些天空带含路边对象（用与 race_obj_draw_one 一致的投影/高度估算，
 * 只用于"整带是否可跳过渲染"；宁多算不漏算，多刷一条静态天空带无副作用）。 */
static void race_sky_band_mask(uint8_t *mask)
{
    uint8_t i;
    int bi;

    for (bi = 0; bi < RACE_SKY_BANDS; bi++) mask[bi] = 0U;
    for (i = 0U; i < s_obj_n; i++) {
        const road_obj_t *o = &s_objs[i];
        float d = o->dist;
        int yb, top, h;

        if ((d < RACE_OBJ_NEAR_M) || (d > RACE_OBJ_CULL_M)) continue;
        if (o->type == OBJ_SEAM) continue;             /* 横纹只在路面带 */
        yb = HORIZON + (int)(RACE_PROJ_F * RACE_EYE_H_M / d + 0.5f);
        if (yb < HORIZON) yb = HORIZON;
        if (yb > (int)ROAD_BOTTOM - 1) yb = (int)ROAD_BOTTOM - 1;
        switch (o->type) {
        case OBJ_POLE:  h = (int)(RACE_PROJ_F * 7.5f / d + 0.5f); break;
        case OBJ_POST:  h = (int)(RACE_PROJ_F * 0.9f / d + 0.5f); break;
        case OBJ_BUSH:  h = (int)(RACE_PROJ_F * 1.2f / d + 0.5f); break;
        case OBJ_GUARD: h = (int)(RACE_PROJ_F * 0.75f / d + 0.5f); break;
        default:        h = 1; break;
        }
        if (h < 4) h = 4;
        top = yb - h;
        if (top < (int)RACE_DYN_TOP) top = (int)RACE_DYN_TOP;
        for (bi = 0; bi < RACE_SKY_BANDS; bi++) {
            int y0b = (int)RACE_DYN_TOP + bi * BAND_H;
            if ((yb >= y0b) && (top <= (y0b + BAND_H - 1))) mask[bi] = 1U;
        }
    }
}

/* 天际带：静态为主；只在"本帧/上一帧有对象"的带重画+推屏。
 * 推屏范围 = 本帧脏区 ∪ 上一帧脏区（清掉对象移走后留在屏上的残影）；>60% 全宽时整带一次 bulk。 */
static uint32_t race_stream_sky(uint32_t *bands, uint32_t *draw_cyc)
{
    uint32_t px = 0U;
    uint8_t mask[RACE_SKY_BANDS];
    int bi;

    race_sky_band_mask(mask);
    /* v2c：云带视差——偏移变化 >=8px 时把云带所在 3 条天空带标脏并整宽刷新 */
    {
        int k;
        int cloud_dirty = 0;
        if (((s_cloud_off - s_cloud_prev_off) >= 8) ||
            ((s_cloud_prev_off - s_cloud_off) >= 8)) {
            cloud_dirty = 1;
            s_cloud_prev_off = s_cloud_off;
            for (k = 0; k < 3; k++) mask[k] = 1U;
        }
        s_cloud_dirty_now = cloud_dirty;
    }
    /* v2d：山丘视差——偏移量化变化时把山丘所在天空带（band 1..5）标脏整宽刷新 */
    {
        int hill_dirty = 0;
        if (((s_hill_off - s_hill_prev_off) >= RACE_HILL_OFF_Q) ||
            ((s_hill_prev_off - s_hill_off) >= RACE_HILL_OFF_Q)) {
            int k;
            hill_dirty = 1;
            s_hill_prev_off = s_hill_off;
            for (k = 1; k < RACE_SKY_BANDS; k++) mask[k] = 1U;
        }
        s_hill_dirty_now = (uint8_t)hill_dirty;
    }
    for (bi = 0; bi < RACE_SKY_BANDS; bi++) {
        int y0b = (int)RACE_DYN_TOP + bi * BAND_H;
        int rows = ((y0b + BAND_H) <= HORIZON) ? BAND_H : (HORIZON - y0b);
        uint32_t t0;
        int c0, c1, p0, p1, u0, u1;

        if (rows <= 0) break;
        p0 = s_sky_prev_x0[bi];
        p1 = s_sky_prev_x1[bi];
        if ((mask[bi] == 0U) && (p1 < p0)) {
            /* 本带无对象、上一帧也无残影：整带跳过（不渲染不推屏） */
            continue;
        }
        (*bands)++;
        t0 = DWT->CYCCNT;
        race_render_band_dynamic(y0b, rows);
        *draw_cyc += DWT->CYCCNT - t0;

        c0 = s_dirty_x0;
        c1 = s_dirty_x1;
        if ((s_cloud_dirty_now != 0U) && (bi <= 2)) {
            c0 = 0;
            c1 = RW - 1;                     /* v2c：云带整宽刷新 */
        }
        if ((s_hill_dirty_now != 0U) && (bi >= 1)) {
            c0 = 0;
            c1 = RW - 1;                     /* v2d：山丘带整宽刷新 */
        }
        if ((c1 >= c0) || (p1 >= p0)) {
            if ((c1 >= c0) && (p1 >= p0)) {
                u0 = (c0 < p0) ? c0 : p0;
                u1 = (c1 > p1) ? c1 : p1;
            } else if (c1 >= c0) {
                u0 = c0; u1 = c1;
            } else {
                u0 = p0; u1 = p1;
            }
            if (((u1 - u0 + 1) * 100) > (RW * 60)) {
                px += race_flush_band(y0b, rows, 0, RW - 1) / 2U;
            } else {
                px += race_flush_band(y0b, rows, u0, u1) / 2U;
            }
        }
        s_sky_prev_x0[bi] = c0;
        s_sky_prev_x1[bi] = c1;
        race_poll_inputs();
    }
    return px;
}

/* 道路区：一次 set_address(0,64,319,117)，7 条带 DMA ping-pong 流水 */
static uint32_t race_stream_road(uint32_t *bands, uint32_t *draw_cyc, uint32_t *wait_cyc)
{
    uint32_t px = 0U;
    int y0b, rows, k = 0;

    /* v1g：窗口 = HORIZON..ROAD_BOTTOM-1，共 54 行；末带只发剩余 6 行 */
    lcd_set_address(s_lcd, 0, (uint16_t)HORIZON, (uint16_t)(RW - 1), (uint16_t)(ROAD_BOTTOM - 1));
    for (y0b = HORIZON; y0b < (int)ROAD_BOTTOM; y0b += BAND_H) {
        uint32_t t0;
        uint32_t bytes;
        int rem = (int)ROAD_BOTTOM - y0b;
        rows = (rem < BAND_H) ? rem : BAND_H;
        if (rows <= 0) break;
        (*bands)++;
        t0 = DWT->CYCCNT;
        race_render_band_dynamic(y0b, rows);
        *draw_cyc += DWT->CYCCNT - t0;
        bytes = (uint32_t)RW * (uint32_t)rows * 2U;
        memcpy(s_dma_buf[k], s_strip, (size_t)bytes);
        race_dma_wait(wait_cyc);
        race_dma_start(s_dma_buf[k], (uint16_t)bytes);
        px += (uint32_t)RW * (uint32_t)rows;
        k ^= 1;
        race_poll_inputs();
    }
    race_dma_wait(wait_cyc);
    return px;
}

/* 仪表窗口：一次 set_address(28,122,291,171)，7 条带 DMA 流水（每帧/隔帧调用） */
static uint32_t race_stream_cluster(uint32_t *bands, uint32_t *draw_cyc, uint32_t *wait_cyc)
{
    uint32_t px = 0U;
    int y0b, rows, r, k = 0;

    /* v1g：窗口 = RACE_CL_Y0..RH-1，共 50 行；末带只发剩余 2 行 */
    lcd_set_address(s_lcd, (uint16_t)RACE_CL_X0, (uint16_t)RACE_CL_Y0,
                    (uint16_t)RACE_CL_X1, (uint16_t)(RH - 1));
    for (y0b = (int)RACE_CL_Y0; y0b < RH; y0b += BAND_H) {
        uint32_t t0;
        uint32_t bytes;
        int rem = (int)RH - y0b;
        rows = (rem < BAND_H) ? rem : BAND_H;
        if (rows <= 0) break;
        (*bands)++;
        t0 = DWT->CYCCNT;
        race_render_band_dynamic(y0b, rows);
        *draw_cyc += DWT->CYCCNT - t0;
        for (r = 0; r < rows; r++) {
            memcpy((uint8_t *)s_dma_buf[k] + (size_t)r * (size_t)RACE_CL_W * 2U,
                   (uint8_t *)s_strip + (size_t)r * (size_t)RW * 2U + (size_t)RACE_CL_X0 * 2U,
                   (size_t)RACE_CL_W * 2U);
        }
        bytes = (uint32_t)RACE_CL_W * (uint32_t)rows * 2U;
        race_dma_wait(wait_cyc);
        race_dma_start(s_dma_buf[k], (uint16_t)bytes);
        px += (uint32_t)RACE_CL_W * (uint32_t)rows;
        k ^= 1;
        race_poll_inputs();
    }
    race_dma_wait(wait_cyc);
    return px;
}

/* ---- 声浪输入（AUDIO_ENGINE=1）：每轮主循环把车辆快照喂给声浪引擎 --------- */
#if (AUDIO_ENGINE != 0)
static void race_audio_feed(void)
{
    audio_ctrl_t a;
    uint8_t running = (s_state != RACE_ST_MENU) ? 1U : 0U;

    if (running != 0U)
    {
        a.rpm       = s_hud_rpm;
        a.throttle  = (uint8_t)(s_pedal_frac * 100.0f + 0.5f);
        a.gear      = (s_hud_gear == 0U) ? 1U : s_hud_gear;
        a.speed_kmh = (uint8_t)((s_speed_ms > 255.0f) ? 255.0f : (s_speed_ms * 3.6f + 0.5f));
        a.state     = 1U;
    }
    else
    {
        a.rpm       = 0U;          /* MENU：不点火，只有残响 */
        a.throttle  = 0U;
        a.gear      = 1U;
        a.speed_kmh = 0U;
        a.state     = 0U;
    }
    a.brake = (s_brk_eff != 0U) ? 1U : 0U;
    a.turn  = 0U;                  /* 赛车没有转向灯 */

    /* v2f4: brake hiss - while braking above 20 km/h, retrigger every 180 ms */
    if ((s_brk_eff != 0U) && (s_speed_ms > 5.5f))
    {
        static uint32_t brk_snd_t;
        uint32_t tnow = HAL_GetTick();
        if ((uint32_t)(tnow - brk_snd_t) >= 180U)
        {
            brk_snd_t = tnow;
            AudioEngine_PostEvent(AUDIO_EV_BRAKE, 15000U);
        }
    }

    AudioEngine_SetInputs(&a);
}
#else
#define race_audio_feed() ((void)0)
#endif

void Race_Init(lcd *plcd)
{
    int i;

    s_lcd = plcd;

    race_spi_fast_init();
    race_gpio_init();
    race_build_sky();

    /* v1d：性能计数器 / 路边参照物初始世界坐标 / 仪表台静态区缓存 */
    race_prof_init();
    race_spi_selftest();   /* v1f：时钟/吞吐诊断（结果延迟到 USB 就绪后打印） */
    race_objs_init();
    race_build_bottom_cache();

    /* 车辆 / 输入 / AI 车初始状态 */
    s_enc_prev = 0U;
    s_enc_acc = 0;
    s_enc_steps = 0;
    s_steer_target = 0;
    s_steer_s = 0.0f;
    s_thr_held = 0U;
    s_brk_held = 0U;
    s_thr_eff = 0U;
    s_brk_eff = 0U;
    s_auto = (RACE_AUTO_DRIVE != 0) ? 1U : 0U;
    s_auto_vt = 0.0f;
    s_pedal_frac = 0.0f;
    s_speed_ms = 0.0f;
    s_car_x = 0.0f;
    s_dist_m = 0.0f;
    s_curve = 0.0f;
    s_car_respawn = 0U;
    race_track_reset();

    /* v2a：碰撞/出界/抖动状态复位 */
    s_hit_n = 0U;
    s_wall_n = 0U;
    s_off_n = 0U;
    s_off_pen_n = 0U;
    s_off_recover_ms = 0U;
    s_wall_assist_ms = 0U;
    s_lat_v = 0.0f;
    s_enc_ev_n = 0U;
    s_enc_ev_t = 0U;
    s_hit_last_ms = 0U;
    s_wall_last_ms = 0U;
    s_off = 0U;
    s_off_ms = 0U;
    s_off_t0 = 0U;
    s_off_pen_done = 0U;
    s_pen_pull_ms = 0U;
    s_shake_ms = 0U;
    s_view_dx = 0;
    s_dust_seed = 0xACE1U;
    s_state = RACE_ST_MENU;   /* v2b：上电进入 MENU，长按刹车开始 */
    s_lap = 1U;
    s_cp = 0U;
    s_lap_ms = 0U;
    s_best_lap = 0U;
    s_total_ms = 0U;
    s_race_dist = 0.0f;
    s_lap_dist = 0.0f;
    s_race_t0 = 0U;
    s_lap_t0 = 0U;
    s_cd_t0 = 0U;
    s_cd_step = 0U;
    s_menu_hold_t0 = 0U;
    s_menu_wait_release = 1U;   /* v2f：上电若刹车已被按住（坏线/卡住），先松开才允许长按开赛 */
    s_prev_thr = 0U;
    s_prev_brk = 0U;
    s_pass_n = 0U;
    s_pass_by_n = 0U;
    s_pos = 1U;
    s_car_ahead[0] = s_car_ahead[1] = s_car_ahead[2] = 1U;
    s_car_lapped[0] = s_car_lapped[1] = s_car_lapped[2] = 0U;
    /* v2c：粒子/横幅/分段/云偏移初始化 */
    race_particles_reset();
    s_banner_kind = 0U;
    s_pos_prev = 0U;
    s_cloud_off = 0;
    s_cloud_prev_off = 0;
    {
        int li;
        for (li = 0; li < 3; li++) s_lap_t[li] = 0U;
    }

    /* v2c：三台 AI 性格（careful / aggressive / rubber-band） */
    s_cars[0].persona = RACE_AI_CAREFUL;    s_cars[0].base_speed = RACE_AI_SPD_CAREFUL;
    s_cars[1].persona = RACE_AI_AGGRESSIVE; s_cars[1].base_speed = RACE_AI_SPD_AGGRESSIVE;
    s_cars[2].persona = RACE_AI_RUBBER;     s_cars[2].base_speed = RACE_AI_SPD_RUBBER;

    /* v2e：世界里程模型初始化（玩家前方 60/130/200m，轿车/卡车混搭） */
    {
        int ai;
        for (ai = 0; ai < 3; ai++) {
            s_cars[ai].world    = 45.0f + (float)ai * 40.0f;
            s_cars[ai].dist     = s_cars[ai].world;
            s_cars[ai].lane     = RACE_CAR_LANES[ai];
            s_cars[ai].lane_tgt = s_cars[ai].lane;
            s_cars[ai].lane_v   = 0.0f;
            {
                float lo, hi;
                if (s_cars[ai].lane < -0.30f)      { lo = RACE_AI_SPD_INNER_MIN; hi = RACE_AI_SPD_INNER_MAX; }
                else if (s_cars[ai].lane <= 0.30f) { lo = RACE_AI_SPD_MID_MIN;   hi = RACE_AI_SPD_MID_MAX; }
                else                               { lo = RACE_AI_SPD_OUTER_MIN; hi = RACE_AI_SPD_OUTER_MAX; }
                s_cars[ai].base_speed = lo + (hi - lo) * 0.5f;
                s_cars[ai].speed      = s_cars[ai].base_speed;
            }
            s_cars[ai].kind     = (ai == 1) ? RACE_AI_KIND_TRUCK : RACE_AI_KIND_SEDAN;
            s_cars[ai].laps     = 0U;
            s_cars[ai].lapped   = 0U;
            s_cars[ai].lane_t   = HAL_GetTick() + 1500U + (uint32_t)ai * 900U;
        }
    }

    for (i = 0; i < 3; i++) {
        s_car_x0[i] = s_car_x1[i] = 0;
        s_car_ytop[i] = s_car_ybot[i] = HORIZON;
    }

    s_hud_speed = 0U;
    s_hud_gear = 1U;
    s_hud_steer = 0;
    s_hud_rpm = 900U;

    /* 标题/扫表动画：1s 内逐条横带把静态+首帧画出来 */
    s_started = 0U;
    s_title_band = 0U;
    s_title_t0 = HAL_GetTick();
    s_last_frame = s_title_t0;
    s_frame_cnt = 0U;
    s_log_t0 = s_title_t0;

#if (RACE_AUTO_DRIVE != 0)
    s_auto_thr = 0U;
    s_input_t0 = s_title_t0;
    s_enc_move_t = s_title_t0 - RACE_AUTO_ENC_IDLE_MS - 1U;  /* 上电不算"最近编码器动作" */
    s_enc_last_steps = 0;
#endif

    /* 先按初始状态算一次行参数/前车投影，标题阶段画出的首帧就是正确的 */
    s_hill_off = 0;
    s_hill_prev_off = 0;
    s_enc_idle_t = HAL_GetTick();
    s_enc_idle_last = s_enc_steps;

    race_prep_rows();
    race_cars_update(0.0f);

    usb_printf("[RACE] demo init spi=%s presc=%d frame_ms=%d auto=%u keymap=%s\r\n",
               s_spi_label, (int)RACE_SPI_PRESC, (int)RACE_FRAME_MS, (unsigned)s_auto,
               BOARD_KEYMAP_NAME);
    usb_printf("[RACE] keymap=%s thr=%s brk=%s steer=ENCA/B mode=PA8\r\n",
               BOARD_KEYMAP_NAME,
               (BOARD_KEYMAP == BOARD_KEYMAP_DEV) ? "PC13" : "PB10",
               (BOARD_KEYMAP == BOARD_KEYMAP_DEV) ? "PB0" : "PB14");
    {
        extern uint32_t _ebss;
        uint32_t ram_used = (uint32_t)((uintptr_t)&_ebss - (uintptr_t)0x20000000U);
        usb_printf("[RACE] init presc=%u spi_ok=%d ram=%u\r\n",
                   (unsigned)RACE_SPI_PRESC, (int)s_spi_ok, (unsigned)ram_used);
    }
}

void Race_Loop(void)
{
    uint32_t now = HAL_GetTick();

    race_poll_inputs();
    race_state_step(now);
    race_audio_feed();          /* AUDIO_ENGINE=1 时：喂声浪（非引擎构建为空宏） */

    /* --- 标题/扫表动画：1s 逐带绘制一次静态层 + 首帧 --- */
    if (s_started == 0U) {
        uint32_t el = now - s_title_t0;
        uint32_t shown = (el * (uint32_t)RH) / TITLE_MS;
        if (shown > RH) shown = RH;

        while (s_title_band < (uint8_t)((RH + BAND_H - 1) / BAND_H)) {
            int y0 = (int)s_title_band * BAND_H;
            int rows = ((y0 + BAND_H) <= RH) ? BAND_H : (RH - y0);
            if ((uint32_t)(y0 + rows) > shown) break;
            race_draw_band(y0, rows);
            s_title_band++;
        }
        if (s_title_band >= (uint8_t)((RH + BAND_H - 1) / BAND_H)) {
            s_started = 1U;
            s_last_frame = now;
            s_log_t0 = now;
        }
        return;
    }

    /* v1f：诊断行在 USB 枚举完成后打印一次（Race_Init 里太早，CDC 会吞） */
    if ((s_diag_printed == 0U) && ((uint32_t)(now - s_title_t0) > 1500U)) {
        s_diag_printed = 1U;
        race_diag_print();
    }

#if (RACE_AUTO_DRIVE != 0)
    race_auto_update(now);
#endif

    /* --- 动态帧节流 --- */
    if ((uint32_t)(now - s_last_frame) < RACE_FRAME_MS) {
        return;
    }
    {
        float dt = (float)(now - s_last_frame) * 0.001f;
        uint32_t raw_ms = now - s_last_frame;
        uint32_t draw_cyc = 0U, spi_cyc = 0U, px = 0U, bands = 0U;

        s_last_frame = now;
        if (dt > 0.10f) dt = 0.10f;

        race_update(dt);
        race_prep_rows();
        race_objs_update(dt, s_speed_ms);

        /* v1f：天际带推脏区 -> 道路区批量窗口（1 次 set_address + DMA 流水）
         *      -> 仪表窗口批量写（隔帧刷新，约 15fps） */
        {
            uint32_t st0 = DWT->CYCCNT;
            uint32_t wc = 0U, dcyc = 0U;
            px += race_stream_sky(&bands, &dcyc);
            px += race_stream_road(&bands, &dcyc, &wc);
            if ((s_frame_cnt & 1U) == 0U) {
                px += race_stream_cluster(&bands, &dcyc, &wc);
            }
            draw_cyc = dcyc;
            spi_cyc = DWT->CYCCNT - st0;
            if (spi_cyc > draw_cyc) spi_cyc -= draw_cyc;
            else spi_cyc = 0U;
            s_prof_wait_cyc += wc;
        }
        s_frame_cnt++;

        /* A0：累计本秒性能数据；上电后头 3 帧逐帧剖析 */
        s_prof_cnt++;
        s_prof_frames++;
        s_prof_draw_cyc += draw_cyc;
        s_prof_spi_cyc  += spi_cyc;
        s_prof_px       += px;
        s_prof_bands    += bands;
        if (raw_ms > s_prof_max_ms) s_prof_max_ms = raw_ms;
        if (s_prof_cnt <= 3U) {
            uint32_t du = race_cyc_to_us(draw_cyc);
            uint32_t su = race_cyc_to_us(spi_cyc);
            usb_printf("[RACE] prof f=%lu draw=%lu spi=%lu tot=%lu bands=%lu\r\n",
                       (unsigned long)s_prof_cnt, (unsigned long)du, (unsigned long)su,
                       (unsigned long)(du + su), (unsigned long)bands);
        }
    }

    /* --- 1Hz 性能/状态汇总 --- */
    if ((uint32_t)(now - s_log_t0) >= 1000U) {
        uint32_t el = now - s_log_t0;
        uint32_t fps = (uint32_t)(((uint64_t)s_frame_cnt * 1000U) / (uint64_t)(el ? el : 1U));
        uint32_t frames = (s_prof_frames != 0U) ? s_prof_frames : 1U;
        uint32_t draw_us = (uint32_t)((uint64_t)race_cyc_to_us(s_prof_draw_cyc) / frames);
        uint32_t spi_us  = (uint32_t)((uint64_t)race_cyc_to_us(s_prof_spi_cyc) / frames);
        uint32_t wait_us = (uint32_t)((uint64_t)race_cyc_to_us(s_prof_wait_cyc) / frames);
        uint32_t bands   = s_prof_bands / frames;
        uint32_t px      = s_prof_px / frames;
        uint32_t minfps  = (s_prof_max_ms != 0U) ? (1000U / s_prof_max_ms) : fps;
        if (minfps > fps) minfps = fps;

        if (s_dma_err != 0U) { s_dma_err = 0U; s_prof_err++; }
        /* v2e2：AI 距离遥测（rel 单位 0.1m；验证不瞬移/不凭空出现/车道平滑） */
        usb_printf("[RACE] ai rel=%d/%d/%d lane=%d/%d/%d kind=%u/%u/%u\r\n",
                   (int)(s_cars[0].dist * 10.0f), (int)(s_cars[1].dist * 10.0f), (int)(s_cars[2].dist * 10.0f),
                   (int)(s_cars[0].lane * 100.0f), (int)(s_cars[1].lane * 100.0f), (int)(s_cars[2].lane * 100.0f),
                   (unsigned)s_cars[0].kind, (unsigned)s_cars[1].kind, (unsigned)s_cars[2].kind);
        usb_printf("[RACE] fps=%lu min=%lu draw_us=%lu spi_us=%lu wait_us=%lu bands=%lu px=%lu spi_err=%lu dma=%u presc=%u spd=%u gear=%u thr=%u brk=%u enc=%d steer=%d auto=%u col=%lu off=%lu offn=%lu walln=%lu lap=%u cp=%u state=%u\r\n",
                   (unsigned long)fps, (unsigned long)minfps, (unsigned long)draw_us,
                   (unsigned long)spi_us, (unsigned long)wait_us, (unsigned long)bands, (unsigned long)px,
                   (unsigned long)s_prof_err, (unsigned)s_dma_ready, (unsigned)RACE_SPI_PRESC,
                   (unsigned)s_hud_speed, (unsigned)s_hud_gear, (unsigned)s_thr_held,
                   (unsigned)s_brk_held, (int)s_enc_steps, (int)s_hud_steer,
                   (unsigned)s_auto, (unsigned long)s_hit_n, (unsigned long)s_off_n,
                   (unsigned long)s_off_pen_n, (unsigned long)s_wall_n,
                   (unsigned)s_lap, (unsigned)s_cp, (unsigned)s_state);
        usb_printf("[RACE] race rt=%lums lap_ms=%lums best=%lums pos=%u pass=%lu passby=%lu dist=%um\r\n",
                   (unsigned long)((s_state == RACE_ST_RACE) ? (now - s_race_t0) : s_total_ms),
                   (unsigned long)s_lap_ms, (unsigned long)s_best_lap,
                   (unsigned)s_pos, (unsigned long)s_pass_n, (unsigned long)s_pass_by_n,
                   (unsigned)(s_race_dist + 0.5f));
        s_frame_cnt = 0U;
        s_log_t0 = now;
        s_prof_frames = 0U;
        s_prof_draw_cyc = 0U;
        s_prof_spi_cyc = 0U;
        s_prof_wait_cyc = 0U;
        s_prof_px = 0U;
        s_prof_bands = 0U;
        s_prof_err = 0U;
        s_prof_max_ms = 0U;
    }
}

#endif /* RACE_DEMO */
