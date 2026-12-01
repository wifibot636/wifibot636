# -*- coding: utf-8 -*-
# v2b 补丁：比赛流程状态机（MENU/COUNTDOWN/RACE/FINISH）+ 圈速/检查点/名次 HUD
# 顺带修 v2a 遗留：OFF TRACK 位置/字号、尘土只出现在 y>100、countdown LED 闪
import io

P = r'E:\6_harness\car-edc\f4_vcp_dash\Src\race_demo.c'
s = io.open(P, encoding='utf-8').read()


def rep(old, new, cnt=1):
    global s
    n = s.count(old)
    assert n == cnt, 'count=%d (expected %d) for %r' % (n, cnt, old[:80])
    s = s.replace(old, new)


# ---------- 1) v2b 宏 ----------
rep(
"""#define RACE_ST_FINISH         3U
""",
"""#define RACE_ST_FINISH         3U

/* v2b：比赛流程 */
#define RACE_LAP_M             1500.0f    /* 每圈 1500m = 3 个 500m 检查点 */
#define RACE_CP_M              500.0f     /* 检查点间距 */
#define RACE_LAPS              3U         /* 3 圈制 */
#define RACE_CP_PER_LAP        3U
#define RACE_MENU_HOLD_MS      800U       /* MENU 长按点火键(PC13) 800ms 进入倒计时 */
#define RACE_COUNTDOWN_MS      3000U      /* 3-2-1 各 1s，随后 GO */
#define RACE_GO_MS             800U       /* GO 大字显示时长 */
#define RACE_POS_MAX           4U         /* 3 台 AI + 玩家 */
""")

# ---------- 2) v2b 状态量 ----------
rep(
"""static uint16_t s_cp;               /* v2b 前占位 0 */
""",
"""static uint16_t s_cp;               /* 当前圈已过检查点数 0..3 */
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
static uint32_t s_pass_n;           /* 超车次数 */
static uint8_t  s_pos;              /* 当前名次 1..4 */
""")

# ---------- 3) 5x7 字母表扩展（A-Z + 标点；数字走 hud_digit） ----------
rep(
"""/* v2a：HUD 英文 5x7（OFF TRACK 提示）；只收本版需要的字母 */
static const uint8_t FONT5X7_UP[8][7] = {
    { 0x0E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E },  /* O */
    { 0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x10 },  /* F */
    { 0x1F, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04 },  /* T */
    { 0x1E, 0x11, 0x11, 0x1E, 0x14, 0x12, 0x11 },  /* R */
    { 0x0E, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11 },  /* A */
    { 0x0E, 0x11, 0x10, 0x10, 0x10, 0x11, 0x0E },  /* C */
    { 0x11, 0x12, 0x14, 0x18, 0x14, 0x12, 0x11 },  /* K */
    { 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00 },  /* space */
};

static int font5x7_up_index(char ch)
{
    switch (ch) {
    case 'O': return 0;
    case 'F': return 1;
    case 'T': return 2;
    case 'R': return 3;
    case 'A': return 4;
    case 'C': return 5;
    case 'K': return 6;
    default:  return 7;
    }
}

static void hud_text5(int y0, int rows, int x, int ytop, int scale,
                      const char *txt, uint16_t col)
{
    while (*txt != '\\0') {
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
        x += 6 * scale;
        txt++;
    }
}""",
"""/* v2b：HUD 英文 5x7（A-Z + : . /；数字交给 hud_digit） */
static const uint8_t FONT5X7_UP[30][7] = {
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
    default:  return 29;
    }
}

static void hud_text5(int y0, int rows, int x, int ytop, int scale,
                      const char *txt, uint16_t col)
{
    while (*txt != '\\0') {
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
}""")

# ---------- 4) 3x5 大写字（OFF TRACK 小字版） ----------
rep(
"""/* ---- 座舱 A（task-19）：车顶 / A 柱 / 后视镜 / 仪表台 / 仪表罩 ------------- */""",
"""/* v2b：3x5 大写字母（OFF TRACK 小字；只有本版需要的 7 个字母 + 空格） */
static const uint8_t FONT3X5_UP[8][5] = {
    { 0x02, 0x05, 0x05, 0x05, 0x02 },  /* O */
    { 0x07, 0x04, 0x06, 0x04, 0x04 },  /* F */
    { 0x07, 0x02, 0x02, 0x02, 0x02 },  /* T */
    { 0x06, 0x05, 0x06, 0x06, 0x05 },  /* R */
    { 0x02, 0x05, 0x07, 0x05, 0x05 },  /* A */
    { 0x03, 0x04, 0x04, 0x04, 0x03 },  /* C */
    { 0x05, 0x05, 0x06, 0x05, 0x05 },  /* K */
    { 0x00, 0x00, 0x00, 0x00, 0x00 },  /* space */
};

static int font3x5_up_index(char ch)
{
    switch (ch) {
    case 'O': return 0;
    case 'F': return 1;
    case 'T': return 2;
    case 'R': return 3;
    case 'A': return 4;
    case 'C': return 5;
    case 'K': return 6;
    default:  return 7;
    }
}

static void hud_small_text(int y0, int rows, int x, int y, const char *txt,
                           uint16_t col)
{
    while (*txt != '\\0') {
        int ci = font3x5_up_index(*txt);
        int fr, bc;
        for (fr = 0; fr < 5; fr++) {
            uint8_t bits = FONT3X5_UP[ci][fr];
            for (bc = 0; bc < 3; bc++) {
                if ((bits & (4U >> bc)) != 0U) hud_span(y0, rows, x + bc, y + fr, 1, col);
            }
        }
        x += 4;
        txt++;
    }
}

/* ---- 座舱 A（task-19）：车顶 / A 柱 / 后视镜 / 仪表台 / 仪表罩 ------------- */""")

# ---------- 5) 换挡灯在 COUNTDOWN 时按倒计时点亮 ----------
rep(
"""    /* 换挡灯 6 颗：x=186+9i, y=124..126（4x3） */
    for (i = 0; i < 6; i++) {
        uint16_t col = C_LED_OFF;
        int x = 186 + i * 9;
        int y;
        if (s_hud_rpm >= SHIFT_LED_RPM[i]) {
            col = (i < 2) ? C_LED_GREEN : ((i < 4) ? C_LED_AMBER : C_LED_RED);
        }
        for (y = 124; y <= 126; y++) ck_span(y0, rows, x, y, 4, col);
    }""",
"""    /* 换挡灯 6 颗：x=186+9i, y=124..126（4x3）；v2b：COUNTDOWN 时按 3-2-1 依次点亮 2 颗 */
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
    }""", 2)   # 旧标题路径 race_cluster_render + 动态路径 race_cluster_dynamic 各一处

# ---------- 6) 尘土只出现在近场 y>100 ----------
rep(
"""        y = HORIZON + 34 + (int)(sd % (uint32_t)(ROAD_BOTTOM - HORIZON - 34));""",
"""        y = 101 + (int)(sd % (uint32_t)(ROAD_BOTTOM - 101));   /* v2b：只在近场 y>100 */""")

# ---------- 7) OFF TRACK 小字移到上方空白区（居中，3x5） ----------
rep(
"""/* v2a：出界时 HUD 闪烁 "OFF TRACK"（2.5Hz，红色 5x7） */
static void race_offtrack_hud(int y0, int rows)
{
    if (((HAL_GetTick() / 200U) & 1U) != 0U) return;
    hud_text5(y0, rows, 133, 68, 1, "OFF TRACK", C_LED_RED);
}""",
"""/* v2b：出界提示改为上方空白区居中小字（3x5，2.5Hz 闪）；不再压车/路 */
static void race_offtrack_hud(int y0, int rows)
{
    if (((HAL_GetTick() / 200U) & 1U) != 0U) return;
    hud_small_text(y0, rows, 141, 70, "OFF TRACK", C_LED_RED);
}""")

# ---------- 8) 比赛流程函数（插在 race_render_band_dynamic 之前） ----------
rep(
"""/* ==== v1d：一帧横带渲染（只填 s_strip，不推屏） ============================ */""",
"""/* ==== v2b：比赛流程 / 计时 / HUD ========================================== */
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
    buf[i] = '\\0';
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
    s_best_lap = 0U;
    s_total_ms = 0U;
    s_hit_n = 0U;
    s_wall_n = 0U;
    s_off_n = 0U;
    s_off = 0U;
    s_off_ms = 0U;
    s_pen_pull_ms = 0U;
    s_shake_ms = 0U;
    s_view_dx = 0;
    s_pass_n = 0U;
    s_pos = 1U;
    s_dust_seed = 0xACE1U;
    usb_printf("[RACE] state=COUNTDOWN\\r\\n");
}

static void race_finish(uint32_t now)
{
    s_state = RACE_ST_FINISH;
    s_total_ms = now - s_race_t0;
    s_speed_ms = 0.0f;
    usb_printf("[RACE] finish total=%lums best=%lums pos=%u pass=%lu\\r\\n",
               (unsigned long)s_total_ms, (unsigned long)s_best_lap,
               (unsigned)s_pos, (unsigned long)s_pass_n);
}

static void race_state_step(uint32_t now)
{
    uint8_t thr_edge = (uint8_t)((s_thr_held != 0U) && (s_prev_thr == 0U));
    uint8_t brk_edge = (uint8_t)((s_brk_held != 0U) && (s_prev_brk == 0U));

    switch (s_state) {
    case RACE_ST_MENU:
        if (s_menu_wait_release != 0U) {
            if (s_brk_held == 0U) s_menu_wait_release = 0U;
            s_menu_hold_t0 = 0U;
            break;
        }
        if (s_brk_held != 0U) {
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
            s_car_ahead[0] = s_car_ahead[1] = s_car_ahead[2] = 1U;
            usb_printf("[RACE] state=RACE laps=%u\\r\\n", (unsigned)RACE_LAPS);
        }
        break;
    case RACE_ST_FINISH:
        if ((thr_edge != 0U) || (brk_edge != 0U)) {
            s_state = RACE_ST_MENU;
            s_menu_wait_release = 1U;
            s_menu_hold_t0 = 0U;
            s_speed_ms = 0.0f;
            usb_printf("[RACE] state=MENU\\r\\n");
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
        usb_printf("[RACE] cp lap=%u cp=%u t=%lums total=%lums\\r\\n",
                   (unsigned)s_lap, (unsigned)s_cp, (unsigned long)s_lap_ms,
                   (unsigned long)(now - s_race_t0));
    }

    /* 过起点线：必须过满 3 个检查点才算一圈 */
    while (s_lap_dist >= RACE_LAP_M) {
        if (s_cp >= RACE_CP_PER_LAP) {
            uint32_t lap_ms = now - s_lap_t0;
            if ((s_best_lap == 0U) || (lap_ms < s_best_lap)) s_best_lap = lap_ms;
            usb_printf("[RACE] lap n=%u time=%lums best=%lums total=%lums\\r\\n",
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
            usb_printf("[RACE] lap invalid cp=%u\\r\\n", (unsigned)s_cp);
            s_lap_dist = RACE_LAP_M - 1.0f;
            return;
        }
    }

    /* 名次/超车：AI 相对距离由正变负 = 完成一次超车 */
    s_pos = 1U;
    for (i = 0; i < 3; i++) {
        uint8_t ahead = (s_cars[i].dist > 0.0f) ? 1U : 0U;
        if ((ahead != 0U) && (s_car_ahead[i] == 0U)) {
            /* 车又跑到前面：只更新标志，不算超车 */
        }
        if ((ahead == 0U) && (s_car_ahead[i] != 0U)) {
            s_pass_n++;
        }
        s_car_ahead[i] = ahead;
        if (ahead != 0U) s_pos++;
    }
    if (s_pos > RACE_POS_MAX) s_pos = RACE_POS_MAX;
}

/* RACE HUD：顶部两行（LAP/POS/TIME/BEST/DIST），5x7 scale1 */
static void race_race_hud(int y0, int rows)
{
    char buf[16];

    hud_text5(y0, rows, 4, 66, 1, "LAP ", C_TACH_WHITE);
    buf[0] = (char)('0' + s_lap);
    buf[1] = '/';
    buf[2] = (char)('0' + RACE_LAPS);
    buf[3] = '\\0';
    hud_text5(y0, rows, 4 + 5 * 6, 66, 1, buf, C_TACH_WHITE);

    hud_text5(y0, rows, 250, 66, 1, "POS ", C_TACH_WHITE);
    buf[0] = (char)('0' + s_pos);
    buf[1] = '/';
    buf[2] = '0' + (char)RACE_POS_MAX;
    buf[3] = '\\0';
    hud_text5(y0, rows, 250 + 4 * 6, 66, 1, buf, C_TACH_WHITE);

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
        b2[6] = '\\0';
        hud_text5(y0, rows, 4, 82, 1, b2, C_TACH_WHITE);
    }
}

/* MENU / COUNTDOWN / FINISH 叠加层（画在道路带内，GPS 每帧刷新） */
static void race_state_overlay(int y0, int rows)
{
    uint32_t now = HAL_GetTick();
    char buf[16];

    if (s_state == RACE_ST_MENU) {
        hud_text5(y0, rows, 82, 70, 2, "RACE DEMO", C_TACH_WHITE);
        hud_text5(y0, rows, 100, 94, 1, "HOLD BRAKE", C_LED_AMBER);
        hud_text5(y0, rows, 100, 102, 1, "TO START", C_LED_AMBER);
        hud_text5(y0, rows, 88, 110, 1, "3 LAPS 1500M", C_LABEL);
    } else if (s_state == RACE_ST_COUNTDOWN) {
        uint32_t el = now - s_cd_t0;
        int step = (int)(el / 1000U);
        char big[4];
        if (step <= 2) big[0] = (char)('3' - step); else big[0] = 'G';
        big[1] = '\\0';
        if (step <= 2) {
            hud_text5(y0, rows, 145, 74, 6, big, C_LED_RED);
        } else {
            hud_text5(y0, rows, 142, 74, 6, "GO", C_LED_GREEN);
        }
        hud_text5(y0, rows, 110, 64, 1, "GET READY", C_LABEL);
    } else if (s_state == RACE_ST_RACE) {
        if ((uint32_t)(now - s_race_t0) < RACE_GO_MS) {
            hud_text5(y0, rows, 142, 74, 6, "GO", C_LED_GREEN);
        }
        race_race_hud(y0, rows);
        if (s_off != 0U) race_offtrack_hud(y0, rows);
    } else if (s_state == RACE_ST_FINISH) {
        hud_text5(y0, rows, 100, 66, 3, "FINISH", C_TACH_WHITE);
        race_fmt_time(buf, s_total_ms);
        hud_text5(y0, rows, 70, 92, 1, "TOTAL ", C_TACH_WHITE);
        hud_text5(y0, rows, 70 + 6 * 6, 92, 1, buf, C_TACH_WHITE);
        race_fmt_time(buf, s_best_lap);
        hud_text5(y0, rows, 70, 100, 1, "BEST  ", C_TACH_WHITE);
        hud_text5(y0, rows, 70 + 6 * 6, 100, 1, buf, C_LED_AMBER);
        {
            char b2[16];
            b2[0] = 'P'; b2[1] = 'O'; b2[2] = 'S'; b2[3] = ' ';
            b2[4] = (char)('0' + s_pos);
            b2[5] = '/';
            b2[6] = '0' + (char)RACE_POS_MAX;
            b2[7] = '\\0';
            hud_text5(y0, rows, 70, 108, 1, b2, C_TACH_WHITE);
        }
        if (((now / 400U) & 1U) == 0U) {
            hud_text5(y0, rows, 190, 108, 1, "PRESS KEY", C_LED_RED);
        }
    }
}

/* ==== v1d：一帧横带渲染（只填 s_strip，不推屏） ============================ */""")

# ---------- 9) 渲染：路带叠加状态层 ----------
rep(
"""            if (s_off != 0U) {
                race_dust_draw(y0, rows);
                race_offtrack_hud(y0, rows);
            }""",
"""            if (s_off != 0U) race_dust_draw(y0, rows);
            race_state_overlay(y0, rows);""")

# ---------- 10) race_update：非 RACE 状态冻结 + RACE 末尾算赛程 ----------
rep(
"""static void race_update(float dt)
{
    float tgt;
    float d, maxd;
    float acc;
    uint8_t thr;
    uint8_t brk;
""",
"""static void race_update(float dt)
{
    float tgt;
    float d, maxd;
    float acc;
    uint8_t thr;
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
""")

rep(
"""    race_cars_update(dt);
    race_hud_update();
}""",
"""    race_cars_update(dt);
    race_game_update(dt);
    race_hud_update();
}""")

# ---------- 11) Race_Loop：每次轮询后推进状态机 ----------
rep(
"""    race_poll_inputs();

    /* --- 标题/扫表动画：1s 逐带绘制一次静态层 + 首帧 --- */""",
"""    race_poll_inputs();
    race_state_step(now);

    /* --- 标题/扫表动画：1s 逐带绘制一次静态层 + 首帧 --- */""")

# ---------- 12) Race_Init 初始状态：MENU ----------
rep(
"""    s_state = RACE_ST_RACE;   /* v2b 前占位：直接处于比赛状态 */
    s_lap = 0U;
    s_cp = 0U;
""",
"""    s_state = RACE_ST_MENU;   /* v2b：上电进入 MENU，长按 PC13 开始 */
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
    s_menu_wait_release = 0U;
    s_prev_thr = 0U;
    s_prev_brk = 0U;
    s_pass_n = 0U;
    s_pos = 1U;
    s_car_ahead[0] = s_car_ahead[1] = s_car_ahead[2] = 1U;
""")

# ---------- 13) 1Hz 日志：追加比赛字段 ----------
rep(
"""                   (unsigned)s_auto, (unsigned long)s_hit_n, (unsigned long)s_off_n,
                   (unsigned)s_lap, (unsigned)s_cp, (unsigned)s_state);""",
"""                   (unsigned)s_auto, (unsigned long)s_hit_n, (unsigned long)s_off_n,
                   (unsigned)s_lap, (unsigned)s_cp, (unsigned)s_state);
        usb_printf("[RACE] race rt=%lums lap_ms=%lums best=%lums pos=%u pass=%lu dist=%um\\r\\n",
                   (unsigned long)((s_state == RACE_ST_RACE) ? (now - s_race_t0) : s_total_ms),
                   (unsigned long)s_lap_ms, (unsigned long)s_best_lap,
                   (unsigned)s_pos, (unsigned long)s_pass_n,
                   (unsigned)(s_race_dist + 0.5f));""")

io.open(P, 'w', encoding='utf-8', newline='').write(s)
print('v2b patch applied, bytes=%d' % len(s.encode('utf-8')))
