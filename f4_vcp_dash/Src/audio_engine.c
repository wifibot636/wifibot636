/* audio_engine.c -- F411 声浪引擎（task-12 / v3.2）
 *
 * 移植来源：docs\audio-port-plan.md（算法/定点/事件表）
 *           docs\audio_ref_engine.py（Python 参考实现，逐样本对齐口径）
 *
 * 结构（每 256 帧 = 8ms 一块，DMA 半/全满中断里调用 AudioEngine_Render）：
 *   1) 点火脉冲串：相位累加器 f_fire = rpm/30（4 缸，每转 2 次点火），
 *      每次点火向 7 个并联谐振器注入一个单样本冲激（幅度随 load/rpm/jitter 抖动）；
 *   2) 7 个并联二阶谐振器（Q24 系数 / Q23 状态 / int64 累加）模拟排气 IR；
 *   3) chuff 气流噪声：250~2200Hz 带通 × 点火包络，独立支路直混（不灌 bank）；
 *   4) 负载亮度：(1-w)*LP1300 + w*LP(1300+5200*load) 交叉淡化；
 *   5) 进气/机械噪声：xorshift32 白噪经 BP600-3800 / BP2500-9000；
 *   6) 事件层：启动/熄火/换挡/回火/转向滴答（合成式见 audio-port-plan §4.3）；
 *   7) 收尾：tanh 软限幅（有理逼近）+ 主音量，16bit 限幅。
 *
 * 成本（估算，见 docs\fw-audio-engine-v1.md）：
 *   ~21 次 int64 MAC（7 模态）+ 15 次定点 biquad MAC（chuff/intake/hiss）
 *   + 20 次 float biquad MAC + tanh ≈ 200~260 周期/样本 @96MHz ≈ 6~8%。
 *
 * 注意：本文件在 DMA 中断上下文执行 Render，禁止 printf/阻塞调用；
 *       AudioEngine_Poll 在主循环上下文，负责快照 + 事件派发。
 */
#include "board_config.h"

#include <stdint.h>
#include <math.h>

#include "main.h"
#include "audio_engine.h"
#include "dashboard.h"
#include "usbd_cdc_if.h"

#if (AUDIO_ENGINE != 0) && (AUDIO_BRINGUP == 0)
#error "AUDIO_ENGINE=1 需要同时 AUDIO_BRINGUP=1（I2S DMA 通路）"
#endif

#if (AUDIO_ENGINE != 0)

/* ------------------------------------------------------------------ */
/* 参数（与 audio_ref_engine.py 顶部常量一一对应）                     */
/* ------------------------------------------------------------------ */
#define AE_FS                32000U
#define AE_BLOCK_FRAMES      256U
#define AE_QS_COEF           24
#define AE_QS_STATE          23
#define AE_INV_QSTATE        (1.0f / 8388608.0f)     /* 2^-23 */

#define AE_CYL               4U                      /* 4 缸 */
#define AE_PULSES_PER_REV    (AE_CYL / 2.0f)         /* = 2，f_fire = rpm/30 */
#define AE_IGN_IN            0.12f                   /* 点火输入增益（标定值） */
#define AE_CHUFF_AMP         0.45f
#define AE_CHUFF_TAU_S       0.010f
#define AE_TANH_K            1.35f
#define AE_TANH_NORM         (1.0f / 0.874f)         /* 1/tanh(1.35) */
#define AE_MASTER_GAIN       0.86f                   /* 输出主音量（-1.3dBFS 参考） */
#define AE_LIMIT_RPM         6900.0f
#define AE_LIM_CUT_MS        60U                     /* 限转断油 60ms（注释用） */
#define AE_LIM_ON_MS         20U                     /* 恢复 20ms（注释用） */
#define AE_LIM_CUT_BLKS      8U                      /* 60ms / 8ms = 8 块 */
#define AE_LIM_ON_BLKS       3U                      /* 20ms / 8ms ≈ 3 块 */
#define AE_SHIFT_CUT_MS      80U                     /* 换挡断油 */
#define AE_POP_MIN_RPM       4000.0f                 /* 松油回火最低转速 */
#define AE_NOISE_GAIN        3.0f                    /* 实时噪声无峰值归一，按听感标定 */

/* 事件队列/voice 池 */
#define AE_EVQ_LEN           8U
#define AE_VOICES            6U

/* 事件时长（样本） */
#define AE_DUR_KEY           ((uint32_t)(0.012f * (float)AE_FS))
#define AE_DUR_PUMP          ((uint32_t)(0.550f * (float)AE_FS))
#define AE_DUR_TICK          ((uint32_t)(0.045f * (float)AE_FS))
#define AE_DUR_HIT           ((uint32_t)(0.090f * (float)AE_FS))
#define AE_DUR_STARTER       ((uint32_t)(0.800f * (float)AE_FS))
#define AE_DUR_POP           ((uint32_t)(0.250f * (float)AE_FS))
#define AE_PI                3.14159265f
#define AE_2PI               6.28318531f
#define AE_Q32               4294967296.0f

/* ------------------------------------------------------------------ */
/* 定点二阶谐振器（Q24 系数 / Q23 状态 / int64 累加，3 MAC/样本）      */
/* 系数表由 docs\audio_ref_engine.py 的 mode_coef() 生成（§4.2 表）    */
/* ------------------------------------------------------------------ */
typedef struct {
    int32_t b1, a1, a2;
    int32_t x1, y1, y2;
} ae_mode_t;

static ae_mode_t s_modes[7] = {
    {  180989, -33517543, 16742300, 0, 0, 0 },  /*   55Hz tau 30ms g 1.00 */
    {  325709, -33506310, 16736935, 0, 0, 0 },  /*  110Hz tau 26ms g 0.90 */
    {  542525, -33470792, 16724869, 0, 0, 0 },  /*  220Hz tau 20ms g 0.75 */
    {  794429, -33354751, 16702485, 0, 0, 0 },  /*  440Hz tau 14ms g 0.55 */
    { 1092308, -32940209, 16661111, 0, 0, 0 },  /*  880Hz tau  9ms g 0.38 */
    { 1065871, -31942787, 16603360, 0, 0, 0 },  /* 1500Hz tau  6ms g 0.22 */
    {  941661, -29362077, 16517109, 0, 0, 0 },  /* 2500Hz tau  4ms g 0.12 */
};

/* 二阶谐振器（h[n] = b1*x[n-1] - a1*y[n-1] - a2*y[n-2]，输出 Q23） */
static inline int32_t ae_mode_step(ae_mode_t *m, int32_t x)
{
    int64_t acc = (int64_t)m->b1 * m->x1
                - (int64_t)m->a1 * m->y1
                - (int64_t)m->a2 * m->y2;
    int32_t y = (int32_t)(acc >> AE_QS_COEF);   /* Q23 */
    m->x1 = x;
    m->y2 = m->y1;
    m->y1 = y;
    return y;
}

/* 定点 DF1 biquad（Q24 系数 / Q23 状态 / int64 累加，5 MAC/样本） */
typedef struct {
    int32_t b0, b1, b2, a1, a2;
    int32_t x1, x2, y1, y2;
} ae_fbq_t;

static inline int32_t ae_fbq_step(ae_fbq_t *f, int32_t x)
{
    int64_t acc = (int64_t)f->b0 * x
                + (int64_t)f->b1 * f->x1
                + (int64_t)f->b2 * f->x2
                - (int64_t)f->a1 * f->y1
                - (int64_t)f->a2 * f->y2;
    int32_t y = (int32_t)(acc >> AE_QS_COEF);   /* Q23 */
    f->x2 = f->x1;
    f->x1 = x;
    f->y2 = f->y1;
    f->y1 = y;
    return y;
}

/* 浮点 DF1 biquad（混音链：亮度 LP / body BP / HP） */
typedef struct {
    float b0, b1, b2, a1, a2;
    float x1, x2, y1, y2;
} ae_fbq_f_t;

static inline float ae_fbq_f_step(ae_fbq_f_t *f, float x)
{
    float y = f->b0 * x + f->b1 * f->x1 + f->b2 * f->x2
            - f->a1 * f->y1 - f->a2 * f->y2;
    f->x2 = f->x1;
    f->x1 = x;
    f->y2 = f->y1;
    f->y1 = y;
    return y;
}

/* float -> Q24 系数（四舍五入，对应 Python qcoef()） */
static int32_t ae_q24(float v)
{
    return (int32_t)((v >= 0.0f) ? (v * 16777216.0f + 0.5f)
                                 : (v * 16777216.0f - 0.5f));
}

/* RBJ biquad 系数（float，控制率 125Hz 计算一次；与参考实现同式） */
static void ae_rbj_lp(float fc, float q, float *c)
{
    float w  = AE_2PI * fc / (float)AE_FS;
    float cs = cosf(w);
    float sn = sinf(w);
    float al = sn / (2.0f * q);
    float a0 = 1.0f + al;
    c[0] = (1.0f - cs) * 0.5f / a0;
    c[1] = (1.0f - cs) / a0;
    c[2] = c[0];
    c[3] = -2.0f * cs / a0;
    c[4] = (1.0f - al) / a0;
}

static void ae_rbj_hp(float fc, float q, float *c)
{
    float w  = AE_2PI * fc / (float)AE_FS;
    float cs = cosf(w);
    float sn = sinf(w);
    float al = sn / (2.0f * q);
    float a0 = 1.0f + al;
    c[0] = (1.0f + cs) * 0.5f / a0;
    c[1] = -(1.0f + cs) / a0;
    c[2] = c[0];
    c[3] = -2.0f * cs / a0;
    c[4] = (1.0f - al) / a0;
}

static void ae_rbj_bp(float lo, float hi, float *c)
{
    float fc = sqrtf(lo * hi);
    float q  = fc / (hi - lo);
    float w  = AE_2PI * fc / (float)AE_FS;
    float cs = cosf(w);
    float sn = sinf(w);
    float al = sn / (2.0f * q);
    float a0 = 1.0f + al;
    c[0] = al / a0;
    c[1] = 0.0f;
    c[2] = -al / a0;
    c[3] = -2.0f * cs / a0;
    c[4] = (1.0f - al) / a0;
}

static void ae_biq_set(ae_fbq_t *f, const float *c)
{
    f->b0 = ae_q24(c[0]);
    f->b1 = ae_q24(c[1]);
    f->b2 = ae_q24(c[2]);
    f->a1 = ae_q24(c[3]);
    f->a2 = ae_q24(c[4]);
}

/* ------------------------------------------------------------------ */
/* 定点滤波器实例：chuff / intake / hiss（与参考实现 fixed 路径一致）  */
/* ------------------------------------------------------------------ */
static ae_fbq_t s_chuff;
static ae_fbq_t s_intake;
static ae_fbq_t s_hiss;

/* 浮点混音链 */
static ae_fbq_f_t s_lp_dull;    /* LP 1300（固定） */
static ae_fbq_f_t s_lp_brt;     /* LP 1300+5200*load（每块更新） */
static ae_fbq_f_t s_body;       /* BP 240 Q0.9 */
static ae_fbq_f_t s_hp45;       /* HP 45 */

/* 浮点 biquad 系数模板 */
static float s_coef_lp_dull[5];
static float s_coef_body[5];
static float s_coef_hp45[5];

static void ae_biqf_set(ae_fbq_f_t *f, const float *c)
{
    f->b0 = c[0]; f->b1 = c[1]; f->b2 = c[2]; f->a1 = c[3]; f->a2 = c[4];
}

/* ------------------------------------------------------------------ */
/* sin LUT（Q32 相位，257 点 sin(2*pi*i/256)，线性插值）                */
/* ------------------------------------------------------------------ */
#define AE_SIN_PTS 256U
static const float s_sin_lut[AE_SIN_PTS + 1U] = {
     0.000000f,  0.024541f,  0.049068f,  0.073565f,  0.098017f,  0.122411f,
     0.146730f,  0.170962f,  0.195090f,  0.219101f,  0.242980f,  0.266713f,
     0.290285f,  0.313682f,  0.336890f,  0.359895f,  0.382683f,  0.405241f,
     0.427555f,  0.449611f,  0.471397f,  0.492898f,  0.514103f,  0.534998f,
     0.555570f,  0.575808f,  0.595699f,  0.615232f,  0.634393f,  0.653173f,
     0.671559f,  0.689541f,  0.707107f,  0.724247f,  0.740951f,  0.757209f,
     0.773010f,  0.788346f,  0.803208f,  0.817585f,  0.831470f,  0.844854f,
     0.857729f,  0.870087f,  0.881921f,  0.893224f,  0.903989f,  0.914210f,
     0.923880f,  0.932993f,  0.941544f,  0.949528f,  0.956940f,  0.963776f,
     0.970031f,  0.975702f,  0.980785f,  0.985278f,  0.989177f,  0.992480f,
     0.995185f,  0.997290f,  0.998795f,  0.999699f,  1.000000f,  0.999699f,
     0.998795f,  0.997290f,  0.995185f,  0.992480f,  0.989177f,  0.985278f,
     0.980785f,  0.975702f,  0.970031f,  0.963776f,  0.956940f,  0.949528f,
     0.941544f,  0.932993f,  0.923880f,  0.914210f,  0.903989f,  0.893224f,
     0.881921f,  0.870087f,  0.857729f,  0.844854f,  0.831470f,  0.817585f,
     0.803208f,  0.788346f,  0.773010f,  0.757209f,  0.740951f,  0.724247f,
     0.707107f,  0.689541f,  0.671559f,  0.653173f,  0.634393f,  0.615232f,
     0.595699f,  0.575808f,  0.555570f,  0.534998f,  0.514103f,  0.492898f,
     0.471397f,  0.449611f,  0.427555f,  0.405241f,  0.382683f,  0.359895f,
     0.336890f,  0.313682f,  0.290285f,  0.266713f,  0.242980f,  0.219101f,
     0.195090f,  0.170962f,  0.146730f,  0.122411f,  0.098017f,  0.073565f,
     0.049068f,  0.024541f,  0.000000f, -0.024541f, -0.049068f, -0.073565f,
    -0.098017f, -0.122411f, -0.146730f, -0.170962f, -0.195090f, -0.219101f,
    -0.242980f, -0.266713f, -0.290285f, -0.313682f, -0.336890f, -0.359895f,
    -0.382683f, -0.405241f, -0.427555f, -0.449611f, -0.471397f, -0.492898f,
    -0.514103f, -0.534998f, -0.555570f, -0.575808f, -0.595699f, -0.615232f,
    -0.634393f, -0.653173f, -0.671559f, -0.689541f, -0.707107f, -0.724247f,
    -0.740951f, -0.757209f, -0.773010f, -0.788346f, -0.803208f, -0.817585f,
    -0.831470f, -0.844854f, -0.857729f, -0.870087f, -0.881921f, -0.893224f,
    -0.903989f, -0.914210f, -0.923880f, -0.932993f, -0.941544f, -0.949528f,
    -0.956940f, -0.963776f, -0.970031f, -0.975702f, -0.980785f, -0.985278f,
    -0.989177f, -0.992480f, -0.995185f, -0.997290f, -0.998795f, -0.999699f,
    -1.000000f, -0.999699f, -0.998795f, -0.997290f, -0.995185f, -0.992480f,
    -0.989177f, -0.985278f, -0.980785f, -0.975702f, -0.970031f, -0.963776f,
    -0.956940f, -0.949528f, -0.941544f, -0.932993f, -0.923880f, -0.914210f,
    -0.903989f, -0.893224f, -0.881921f, -0.870087f, -0.857729f, -0.844854f,
    -0.831470f, -0.817585f, -0.803208f, -0.788346f, -0.773010f, -0.757209f,
    -0.740951f, -0.724247f, -0.707107f, -0.689541f, -0.671559f, -0.653173f,
    -0.634393f, -0.615232f, -0.595699f, -0.575808f, -0.555570f, -0.534998f,
    -0.514103f, -0.492898f, -0.471397f, -0.449611f, -0.427555f, -0.405241f,
    -0.382683f, -0.359895f, -0.336890f, -0.313682f, -0.290285f, -0.266713f,
    -0.242980f, -0.219101f, -0.195090f, -0.170962f, -0.146730f, -0.122411f,
    -0.098017f, -0.073565f, -0.049068f, -0.024541f
};

/* Q32 相位 sin（线性插值，误差 <1e-4，事件音/游车足够） */
static inline float ae_sin_q32(uint32_t ph)
{
    uint32_t i = ph >> 24;            /* 0..255 */
    uint32_t f = (ph >> 8) & 0xFFFFU; /* 小数 16bit */
    return s_sin_lut[i] + (s_sin_lut[i + 1U] - s_sin_lut[i]) * ((float)f * (1.0f / 65536.0f));
}

/* 弧度 -> sin（内部折算到 0..2pi；点火 LUT 用，每点火一次） */
static float ae_sin_rad(float rad)
{
    while (rad >= AE_2PI) { rad -= AE_2PI; }
    while (rad < 0.0f)    { rad += AE_2PI; }
    return s_sin_lut[(uint32_t)(rad * (256.0f / AE_2PI)) & 0xFFU];
}

/* 有理 tanh 逼近（audio-port-plan §4.1） */
static inline float ae_tanh_apx(float x)
{
    float x2;
    if (x > 3.0f)  { x = 3.0f; }
    if (x < -3.0f) { x = -3.0f; }
    x2 = x * x;
    return x * (27.0f + x2) / (27.0f + 9.0f * x2);
}

/* xorshift32（参考实现 xs32） */
static inline uint32_t ae_xs32(uint32_t s)
{
    s ^= (s << 13);
    s ^= (s >> 17);
    s ^= (s << 5);
    return s;
}

/* ------------------------------------------------------------------ */
/* 事件队列 / voices                                                   */
/* ------------------------------------------------------------------ */
typedef struct {
    uint8_t  type;      /* 0 = 空位；AUDIO_EV_xxx */
    uint8_t  delay;     /* 延迟块数（8ms/块），同批事件按非递减顺序投递 */
    uint16_t amp_q15;   /* 相对幅度 0..32767（事件内部再乘基准幅度） */
} ae_evq_t;

static volatile uint8_t s_evq_head;
static volatile uint8_t s_evq_tail;
static ae_evq_t s_evq[AE_EVQ_LEN];

typedef struct {
    uint8_t  active;
    uint8_t  type;
    uint32_t pos;        /* 已播放样本数 */
    uint32_t dur;        /* 总样本数 */
    uint32_t ph;         /* 主音相位 Q32 */
    uint32_t ph2;        /* 第二音/FM 相位 Q32 */
    uint32_t ph3;        /* 起动机第二音相位 Q32 */
    uint32_t step;       /* 主音相位步进 Q32 */
    uint32_t step2;      /* 第二音相位步进 Q32 */
    uint32_t lfsr;       /* pop 噪声 */
    float    amp;        /* 基准幅度 × 事件幅度 */
    float    env;        /* 主包络（乘性衰减） */
    float    env_decay;
    float    env2;       /* pop 65Hz 包络 */
    float    env2_decay;
    ae_fbq_f_t boom;     /* pop 100-900Hz BP */
    ae_fbq_f_t crack;    /* pop 1800-6000Hz BP */
} ae_voice_t;

static ae_voice_t s_voices[AE_VOICES];
static uint8_t s_voice_active;          /* 活跃 voice 数：无事件时跳过逐 voice 循环 */

/* pop/thunk 用的浮点 BP 系数模板 */
static float s_coef_pop_boom[5];
static float s_coef_pop_crack[5];
/* v2f4：刹车嘶声用的两组带通（低频摩擦 + 高频沙沙） */
static float s_coef_brake_lo[5];
static float s_coef_brake_hi[5];

/* ------------------------------------------------------------------ */
/* 引擎状态                                                            */
/* ------------------------------------------------------------------ */
static volatile audio_ctrl_t s_ctrl;

static uint32_t s_lfsr = 20261125UL;
static uint32_t s_phase;                 /* 点火相位 0..2^24 */
static uint32_t s_step_q24;              /* 点火相位步进（Q24） */
static uint32_t s_sample_idx;

static float s_load;                     /* 0..1 */
static float s_w;                        /* 亮度交叉淡化权重 */
static float s_base_amp;
static float s_in_amp;
static float s_hs_amp;
static int32_t s_chuff_env;              /* Q23 */
static float s_chuff_decay;              /* 每样本乘性衰减 */

/* 断油/限转/换挡 */
static uint16_t s_cut_rem;               /* 剩余断油样本（换挡 80ms） */
static uint8_t  s_lim_cut;               /* 限转断油中 */
static uint8_t  s_lim_rem;               /* 限转剩余块数 */
static uint8_t  s_lim_pop_pending;       /* 限转恢复回火待发（主循环消费） */
static uint8_t  s_skip_cnt;              /* 松油漏点火计数 */

/* 事件边沿检测（主循环） */
static audio_ctrl_t s_prev;
static uint8_t  s_prev_valid;
static uint32_t s_poll_t;
static uint32_t s_tick_t;

/* RACE 构建：race_demo 直接喂入的控制量（主循环写、主循环读） */
#if defined(RACE_DEMO)
static audio_ctrl_t s_race_in;
static uint8_t  s_race_valid;
#endif

/* 统计（DMA 中断写、主循环读） */
static volatile uint16_t s_peak;
static volatile uint16_t s_rms;
static volatile uint32_t s_cpu_cycles;
static volatile uint32_t s_blocks;

/* ------------------------------------------------------------------ */

static void ae_event_queue_put(uint8_t type, uint16_t amp_q15, uint8_t delay_blocks)
{
    uint8_t next = (uint8_t)((s_evq_head + 1U) % AE_EVQ_LEN);

    if (next == s_evq_tail)
    {
        return;                       /* 满：丢弃本次（避免覆盖未消费事件） */
    }
    s_evq[s_evq_head].type    = type;
    s_evq[s_evq_head].delay   = delay_blocks;
    s_evq[s_evq_head].amp_q15 = amp_q15;
    __DMB();
    s_evq_head = next;
}

void AudioEngine_PostEvent(uint8_t type, uint16_t amp_q15)
{
    ae_event_queue_put(type, amp_q15, 0U);
}

/* 开始一个 voice（在 DMA 中断里调用；只做赋值/系数拷贝） */
static void ae_voice_start(uint8_t type, uint16_t amp_q15)
{
    uint8_t i;
    ae_voice_t *v = 0;

    for (i = 0U; i < AE_VOICES; i++)
    {
        if (s_voices[i].active == 0U)
        {
            v = &s_voices[i];
            break;
        }
    }
    if (v == 0)
    {
        return;                       /* 无空闲 voice：丢弃 */
    }
    v->active = 1U;
    v->type   = type;
    v->pos    = 0U;
    v->ph     = 0U;
    v->ph2    = 0U;
    v->ph3    = 0U;
    v->step   = 0U;
    v->step2  = 0U;
    v->lfsr   = 0x9E3779B9UL ^ ((uint32_t)type << 24) ^ ((uint32_t)amp_q15 << 8);
    v->amp    = (float)amp_q15 * (1.0f / 32767.0f);
    v->env    = 1.0f;
    v->env2   = 1.0f;

    switch (type)
    {
    case AUDIO_EV_KEY:
        v->dur       = AE_DUR_KEY;
        v->step      = (uint32_t)(900.0f * AE_Q32 / (float)AE_FS);
        v->amp      *= 0.10f;
        v->env_decay = expf(-1.0f / (0.003f * (float)AE_FS));
        break;
    case AUDIO_EV_PUMP:
        v->dur       = AE_DUR_PUMP;
        v->step      = (uint32_t)(1600.0f * AE_Q32 / (float)AE_FS);
        v->amp      *= 0.012f;
        v->env_decay = expf(-1.0f / (0.250f * (float)AE_FS));
        break;
    case AUDIO_EV_TICK:
        v->dur       = AE_DUR_TICK;
        v->step      = (uint32_t)(1050.0f * AE_Q32 / (float)AE_FS);
        v->step2     = (uint32_t)(2600.0f * AE_Q32 / (float)AE_FS);
        v->amp      *= 0.13f;
        v->env_decay = expf(-1.0f / (0.010f * (float)AE_FS));
        break;
    case AUDIO_EV_STARTER_HIT:
        v->dur       = AE_DUR_HIT;
        v->step      = (uint32_t)(55.0f * AE_Q32 / (float)AE_FS);
        v->amp      *= 0.13f;
        v->env_decay = expf(-1.0f / (0.020f * (float)AE_FS));
        break;
    case AUDIO_EV_STARTER:
        v->dur       = AE_DUR_STARTER;
        v->amp      *= 0.085f;
        break;
    case AUDIO_EV_POP:
    case AUDIO_EV_THUNK:
        v->dur        = AE_DUR_POP;
        v->amp       *= (type == AUDIO_EV_THUNK) ? 0.30f : 0.45f;
        v->step       = (uint32_t)(65.0f * AE_Q32 / (float)AE_FS);
        v->env_decay  = expf(-1.0f / (0.055f * (float)AE_FS));
        v->env2_decay = expf(-1.0f / (0.120f * (float)AE_FS));
        ae_biqf_set(&v->boom,  s_coef_pop_boom);
        ae_biqf_set(&v->crack, s_coef_pop_crack);
        break;
    case AUDIO_EV_BRAKE:
        v->dur       = (uint32_t)(0.20f * (float)AE_FS);
        v->amp      *= 0.55f;
        v->env_decay = expf(-1.0f / (0.090f * (float)AE_FS));
        ae_biqf_set(&v->boom,  s_coef_brake_lo);
        ae_biqf_set(&v->crack, s_coef_brake_hi);
        break;
    default:
        v->active = 0U;
        break;
    }
    if (v->active != 0U)
    {
        s_voice_active++;
    }
}

/* 单样本合成一个 voice */
static float ae_voice_step(ae_voice_t *v)
{
    float out = 0.0f;

    if (v->active == 0U)
    {
        return 0.0f;
    }
    if (v->pos >= v->dur)
    {
        v->active = 0U;
        if (s_voice_active > 0U)
        {
            s_voice_active--;
        }
        return 0.0f;
    }

    switch (v->type)
    {
    case AUDIO_EV_KEY:
    case AUDIO_EV_PUMP:
    case AUDIO_EV_STARTER_HIT:
        out = v->amp * ae_sin_q32(v->ph) * v->env;
        v->ph += v->step;
        v->env *= v->env_decay;
        break;

    case AUDIO_EV_TICK:
        out = v->amp * (ae_sin_q32(v->ph) + 0.6f * ae_sin_q32(v->ph2)) * v->env;
        v->ph  += v->step;
        v->ph2 += v->step2;
        v->env *= v->env_decay;
        break;

    case AUDIO_EV_STARTER:
    {
        /* 起动机：430Hz(+25Hz*6.5Hz FM) + 0.4*860Hz(+50Hz FM)，Hann^0.35 包络 */
        float fmv  = ae_sin_q32(v->ph2);
        float f1   = 430.0f + 25.0f * fmv;
        float f2   = 860.0f + 50.0f * fmv;
        float hann = 0.5f - 0.5f * cosf(AE_2PI * (float)v->pos / (float)v->dur);
        float env  = powf(hann, 0.35f);

        v->ph  += (uint32_t)(f1 * AE_Q32 / (float)AE_FS);
        v->ph3 += (uint32_t)(f2 * AE_Q32 / (float)AE_FS);
        v->ph2 += (uint32_t)(6.5f * AE_Q32 / (float)AE_FS);
        out = v->amp * env * (ae_sin_q32(v->ph) + 0.4f * ae_sin_q32(v->ph3));
        break;
    }

    case AUDIO_EV_POP:
    case AUDIO_EV_THUNK:
    {
        float nz, burst, s65;

        v->lfsr = ae_xs32(v->lfsr);
        nz   = (float)((int16_t)((v->lfsr >> 16) & 0xFFFFU)) * (1.0f / 32768.0f);
        burst = (0.9f * ae_fbq_f_step(&v->boom, nz) +
                 0.5f * ae_fbq_f_step(&v->crack, nz)) * AE_NOISE_GAIN;
        s65  = ae_sin_q32(v->ph);
        v->ph += v->step;
        out = v->amp * (0.8f * burst * v->env + 0.5f * s65 * v->env2);
        v->env  *= v->env_decay;
        v->env2 *= v->env2_decay;
        break;
    }

    case AUDIO_EV_BRAKE:
    {
        float nz;
        v->lfsr = ae_xs32(v->lfsr);
        nz = (float)((int16_t)((v->lfsr >> 16) & 0xFFFFU)) * (1.0f / 32768.0f);
        out = v->amp * (ae_fbq_f_step(&v->boom, nz) + 0.5f * ae_fbq_f_step(&v->crack, nz))
              * AE_NOISE_GAIN * v->env;
        v->env *= v->env_decay;
        break;
    }

    default:
        v->active = 0U;
        break;
    }

    v->pos++;
    return out;
}

/* 每块开始：消费到期事件 */
static void ae_events_block(void)
{
    uint8_t i;

    for (i = 0U; i < AE_EVQ_LEN; i++)
    {
        ae_evq_t *e = &s_evq[i];

        if (e->type == 0U)
        {
            continue;
        }
        if (e->delay > 0U)
        {
            e->delay--;
            if (e->delay > 0U)
            {
                continue;
            }
        }
        if (e->type == AUDIO_EV_SHIFT)
        {
            /* 换挡不发声：短断油，让下一次点火前出现 80ms 静默 */
            s_cut_rem = (uint16_t)(AE_SHIFT_CUT_MS * AE_FS / 1000U);
            e->type = 0U;
            continue;
        }
        ae_voice_start(e->type, e->amp_q15);
        e->type = 0U;
    }
    /* 清理队尾已消费的空位 */
    while ((s_evq_tail != s_evq_head) && (s_evq[s_evq_tail].type == 0U))
    {
        s_evq_tail = (uint8_t)((s_evq_tail + 1U) % AE_EVQ_LEN);
    }
}

/* 每块更新：控制快照 -> 本块派生参数 */
static void ae_control_block(void)
{
    uint16_t rpm  = s_ctrl.rpm;
    uint8_t  thr  = s_ctrl.throttle;
    float    load = (float)thr * 0.011f;               /* thr/100*1.1 */

    if (load > 1.0f)
    {
        load = 1.0f;
    }
    /* v2f3：负载低通（8ms 块，τ≈100ms）。油门是开关量/占空比调制时，
     * 直接用它算亮度会让声浪"一顿一顿"；这里平滑后再派生亮度与增益。 */
    s_load += (load - s_load) * 0.08f;
    load = s_load;
    s_w    = 0.20f + 0.80f * load;
    if (s_w > 1.0f)
    {
        s_w = 1.0f;
    }

    if (s_lp_brt.b0 != 0.0f)   /* 初值占位判断：Init 后每块都重算 */
    {
        float coef[5];
        ae_rbj_lp(1300.0f + 5200.0f * load, 0.70710678f, coef);
        ae_biqf_set(&s_lp_brt, coef);
    }

    s_step_q24 = (uint32_t)(((float)rpm / 30.0f) / (float)AE_FS * 16777216.0f + 0.5f);
    s_base_amp = 0.30f + 0.55f * load + 0.22f * ((rpm > 6000U) ? 1.0f : ((float)rpm / 6000.0f));
    {
        float r = (rpm > 6500U) ? 1.0f : ((float)rpm / 6500.0f);
        s_in_amp = (0.040f + 0.130f * load) * powf(r, 0.6f);
        s_hs_amp = 0.020f * load * load * r;
    }

    /* 限转：8Hz 开关。控制率 125Hz（8ms/块），故按块计：
     * 断油 60ms≈8 块、恢复 20ms≈3 块。恢复瞬间回火 pop 由主循环补发
     *（本函数在 DMA 中断里跑，不能直接入队造成双生产者竞争）。 */
    if ((float)rpm > AE_LIMIT_RPM)
    {
        if (s_lim_cut != 0U)
        {
            if (s_lim_rem > 0U)
            {
                s_lim_rem--;
            }
            else
            {
                s_lim_cut = 0U;
                s_lim_rem = AE_LIM_ON_BLKS;
                s_lim_pop_pending = 1U;
            }
        }
        else
        {
            if (s_lim_rem > 0U)
            {
                s_lim_rem--;
            }
            else
            {
                s_lim_cut = 1U;
                s_lim_rem = AE_LIM_CUT_BLKS;
            }
        }
    }
    else
    {
        s_lim_cut = 0U;
        s_lim_rem = 0U;
    }
}

/* ------------------------------------------------------------------ */
/* 初始化                                                              */
/* ------------------------------------------------------------------ */
void AudioEngine_Init(uint32_t fs_hz)
{
    float coef[5];
    uint8_t i;

    (void)fs_hz;    /* 目前固定 32kHz（I2S 配置同源） */

    /* 混音链系数（与参考实现相同公式） */
    ae_rbj_lp(1300.0f, 0.70710678f, s_coef_lp_dull);
    /* body = BP240 Q0.9：按 fc/q 显式算（与参考 rbj_bp(240, q=0.9) 等价） */
    {
        float w  = AE_2PI * 240.0f / (float)AE_FS;
        float cs = cosf(w);
        float sn = sinf(w);
        float al = sn / (2.0f * 0.9f);
        float a0 = 1.0f + al;
        s_coef_body[0] = al / a0;
        s_coef_body[1] = 0.0f;
        s_coef_body[2] = -al / a0;
        s_coef_body[3] = -2.0f * cs / a0;
        s_coef_body[4] = (1.0f - al) / a0;
    }
    ae_rbj_hp(45.0f, 0.70710678f, s_coef_hp45);

    ae_biqf_set(&s_lp_dull, s_coef_lp_dull);
    s_lp_brt.b0 = s_coef_lp_dull[0];        /* 占位非 0，见 ae_control_block() */
    ae_biqf_set(&s_lp_brt, s_coef_lp_dull);
    ae_biqf_set(&s_body, s_coef_body);
    ae_biqf_set(&s_hp45, s_coef_hp45);

    /* 定点 BPF：chuff 250-2200 / intake 600-3800 / hiss 2500-9000 */
    ae_rbj_bp(250.0f, 2200.0f, coef);
    ae_biq_set(&s_chuff, coef);
    ae_rbj_bp(600.0f, 3800.0f, coef);
    ae_biq_set(&s_intake, coef);
    ae_rbj_bp(2500.0f, 9000.0f, coef);
    ae_biq_set(&s_hiss, coef);

    /* pop/thunk 噪声滤波器（100-900 / 1800-6000） */
    ae_rbj_bp(100.0f, 900.0f, s_coef_pop_boom);
    ae_rbj_bp(1800.0f, 6000.0f, s_coef_pop_crack);

    /* v2f4：刹车嘶声（700-1900 摩擦 / 2600-6500 沙沙） */
    ae_rbj_bp(700.0f, 1900.0f, s_coef_brake_lo);
    ae_rbj_bp(2600.0f, 6500.0f, s_coef_brake_hi);

    /* 清状态 */
    for (i = 0U; i < 7U; i++)
    {
        s_modes[i].x1 = 0;
        s_modes[i].y1 = 0;
        s_modes[i].y2 = 0;
    }
    s_chuff.x1 = s_chuff.x2 = s_chuff.y1 = s_chuff.y2 = 0;
    s_intake.x1 = s_intake.x2 = s_intake.y1 = s_intake.y2 = 0;
    s_hiss.x1 = s_hiss.x2 = s_hiss.y1 = s_hiss.y2 = 0;

    s_lfsr       = 20261125UL;
    s_phase      = 0U;
    s_step_q24   = 0U;
    s_sample_idx = 0U;
    s_chuff_env  = 0;
    s_chuff_decay = expf(-1.0f / (AE_CHUFF_TAU_S * (float)AE_FS));
    s_cut_rem    = 0U;
    s_lim_cut    = 0U;
    s_lim_rem    = 0U;
    s_skip_cnt   = 0U;

    s_evq_head = 0U;
    s_evq_tail = 0U;
    for (i = 0U; i < AE_EVQ_LEN; i++)
    {
        s_evq[i].type = 0U;
        s_evq[i].delay = 0U;
        s_evq[i].amp_q15 = 0U;
    }
    for (i = 0U; i < AE_VOICES; i++)
    {
        s_voices[i].active = 0U;
    }
    s_voice_active = 0U;

    s_ctrl.rpm = 0U; s_ctrl.throttle = 0U; s_ctrl.gear = 1U;
    s_ctrl.speed_kmh = 0U; s_ctrl.state = 0U; s_ctrl.brake = 0U; s_ctrl.turn = 0U;
    s_prev_valid = 0U;
    s_poll_t = 0U;
    s_tick_t = 0U;
    s_peak = 0U; s_rms = 0U; s_cpu_cycles = 0U; s_blocks = 0U;
    s_load = 0.0f; s_w = 0.2f; s_base_amp = 0.30f; s_in_amp = 0.04f; s_hs_amp = 0.0f;

    /* DWT 周期计数器（CPU 实测，audio-port-plan §5.6） */
    CoreDebug->DEMCR |= CoreDebug_DEMCR_TRCENA_Msk;
    DWT->CTRL |= DWT_CTRL_CYCCNTENA_Msk;
    DWT->CYCCNT = 0U;
}

/* ------------------------------------------------------------------ */
/* RACE 输入接口                                                       */
/* ------------------------------------------------------------------ */
void AudioEngine_SetInputs(const audio_ctrl_t *in)
{
#if defined(RACE_DEMO)
    if (in != 0)
    {
        s_race_in = *in;
        s_race_valid = 1U;
    }
#else
    (void)in;
#endif
}

/* ------------------------------------------------------------------ */
/* 主循环：8ms 快照 + 事件派发                                          */
/* ------------------------------------------------------------------ */
void AudioEngine_Poll(void)
{
    uint32_t now = HAL_GetTick();
    audio_ctrl_t c;

    if ((uint32_t)(now - s_poll_t) < 8U)
    {
        return;
    }
    s_poll_t = now;

#if defined(RACE_DEMO)
    /* 赛车构建：状态由 race_demo 每帧喂入；未喂过之前不发声 */
    if (s_race_valid == 0U)
    {
        return;
    }
    c = s_race_in;
#else
    {
        dash_audio_state_t st;
        Dashboard_GetAudioState(&st);
        c.rpm       = st.rpm;
        c.throttle  = st.throttle;
        c.gear      = (st.gear == 0U) ? 1U : st.gear;
        c.speed_kmh = st.speed_kmh;
        c.state     = st.state;
        c.brake     = st.brake;
        c.turn      = st.turn;
    }
#endif

    if (s_prev_valid == 0U)
    {
        s_prev = c;
        s_prev_valid = 1U;
        s_tick_t = now;
        return;
    }

    /* 点火/熄火：上电音（钥匙 click + 油泵 + 起动机 + 4 次撞击）；熄火 thunk */
    if ((c.state != 0U) && (s_prev.state == 0U))
    {
        ae_event_queue_put(AUDIO_EV_KEY,     32767U, 0U);
        ae_event_queue_put(AUDIO_EV_PUMP,    32767U, 3U);
        ae_event_queue_put(AUDIO_EV_STARTER, 32767U, 8U);
        ae_event_queue_put(AUDIO_EV_STARTER_HIT, 32767U, 17U);
        ae_event_queue_put(AUDIO_EV_STARTER_HIT, 32767U, 42U);
        ae_event_queue_put(AUDIO_EV_STARTER_HIT, 32767U, 67U);
        ae_event_queue_put(AUDIO_EV_STARTER_HIT, 32767U, 92U);
    }
    if ((c.state == 0U) && (s_prev.state != 0U))
    {
        ae_event_queue_put(AUDIO_EV_THUNK, 32767U, 0U);
    }

    /* 换挡：短断油（EV_SHIFT 不发声，断油由 Render 侧执行） */
    if (c.gear != s_prev.gear)
    {
        ae_event_queue_put(AUDIO_EV_SHIFT, 32767U, 0U);
    }

    /* 松油回火：油门显著回落且转速较高 */
    if ((c.rpm > AE_POP_MIN_RPM) && (c.throttle + 25U < s_prev.throttle))
    {
        uint16_t amp = (uint16_t)((c.rpm > 6200U) ? 30000U : 22000U);
        ae_event_queue_put(AUDIO_EV_POP, amp, 0U);
    }

    /* 转向灯滴答：开启时每 500ms 一次 */
    if (c.turn != 0U)
    {
        if (s_prev.turn == 0U)
        {
            ae_event_queue_put(AUDIO_EV_TICK, 32767U, 0U);
            s_tick_t = now;
        }
        else if ((uint32_t)(now - s_tick_t) >= 500U)
        {
            ae_event_queue_put(AUDIO_EV_TICK, 32767U, 0U);
            s_tick_t = now;
        }
    }
    else
    {
        s_tick_t = now;
    }

    /* 限转恢复回火：由 ae_control_block() 置位（ISR 不直接入队，避免双生产者） */
    if (s_lim_pop_pending != 0U)
    {
        s_lim_pop_pending = 0U;
        ae_event_queue_put(AUDIO_EV_POP, 24000U, 0U);
    }

    s_prev = c;
    __DMB();
    s_ctrl = c;
}

/* ------------------------------------------------------------------ */
/* DMA 中断：逐样本合成一块                                             */
/* ------------------------------------------------------------------ */
void AudioEngine_Render(int16_t *dst, uint16_t frames)
{
    uint32_t t0 = DWT->CYCCNT;
    uint32_t n;
    uint64_t sum_sq = 0U;
    uint16_t peak = 0U;
    float w = s_w;

    ae_events_block();
    ae_control_block();

    for (n = 0U; n < frames; n++)
    {
        float eng, ys, nz_in, nz_hs, ev, mix;
        int32_t nz_q, exc = 0;
        int32_t i;
        int32_t v;

        s_lfsr = ae_xs32(s_lfsr);
        /* 16bit 白噪：与参考实现一致用偏移二进制（raw-32768），得到 ±32767 的
         * 有符号噪声；再左移 8 位变成 Q23 供噪声 BPF 使用。 */
        nz_q = (int32_t)((int32_t)((s_lfsr >> 16) & 0xFFFFU) - 32768) << 8;   /* Q23 */

        /* ---- 点火脉冲串 ---- */
        s_phase += s_step_q24;
        if (s_phase >= (1UL << 24))
        {
            float jit, lope, amp, t;

            s_phase -= (1UL << 24);

            /* 限转/换挡断油：跳过本次点火注入 */
            if ((s_cut_rem == 0U) && (s_lim_cut == 0U))
            {
                if ((s_ctrl.throttle == 0U) && (s_ctrl.rpm > 2000U))
                {
                    /* 松油断油：每 3 次漏 1 次（过跑噼啪） */
                    s_skip_cnt = (uint8_t)((s_skip_cnt + 1U) % 3U);
                    if (s_skip_cnt == 1U)
                    {
                        exc = 0;         /* 本次跳过 */
                        goto ignition_done_gate;
                    }
                }
                else
                {
                    s_skip_cnt = 0U;
                }

                t    = (float)s_sample_idx * (1.0f / (float)AE_FS);
                jit  = 1.0f + 0.075f * (float)((int32_t)(s_lfsr & 0xFFFFU) - 32768)
                                       * (1.0f / 32768.0f);
                lope = 1.0f + 0.09f * ae_sin_rad(AE_2PI * 2.3f * t + 0.7f) * (1.0f - s_load);
                amp  = s_base_amp * jit * lope * AE_IGN_IN;
                exc  = (int32_t)(amp * 8388608.0f + ((amp >= 0.0f) ? 0.5f : -0.5f));
                s_chuff_env = (int32_t)(AE_CHUFF_AMP * AE_IGN_IN * 8388608.0f + 0.5f);
            }
        }
ignition_done_gate:

        if (s_cut_rem > 0U)
        {
            s_cut_rem--;
        }

        /* ---- 7 并联谐振器 bank ---- */
        eng = 0.0f;
        for (i = 0; i < 7; i++)
        {
            eng += (float)ae_mode_step(&s_modes[i], exc) * AE_INV_QSTATE;
        }

        /* ---- chuff：独立 250-2200Hz BPF，不灌 bank ---- */
        if (s_chuff_env > 0)
        {
            int64_t cx = ((int64_t)nz_q * (int64_t)s_chuff_env) >> AE_QS_STATE;
            eng += (float)ae_fbq_step(&s_chuff, (int32_t)cx) * AE_INV_QSTATE;
            s_chuff_env = (int32_t)((float)s_chuff_env * s_chuff_decay);
        }

        /* ---- 负载亮度：两路 LP 交叉淡化 ---- */
        ys = (1.0f - w) * ae_fbq_f_step(&s_lp_dull, eng)
           + w          * ae_fbq_f_step(&s_lp_brt, eng);
        ys = ys + 0.55f * ae_fbq_f_step(&s_body, ys);
        ys = ae_fbq_f_step(&s_hp45, ys);
        ys = ae_tanh_apx(AE_TANH_K * ys) * AE_TANH_NORM;

        /* ---- 进气 / 机械噪声 ---- */
        nz_in = (float)ae_fbq_step(&s_intake, nz_q) * AE_INV_QSTATE;
        nz_hs = (float)ae_fbq_step(&s_hiss, nz_q) * AE_INV_QSTATE;
        eng   = ys + nz_in * s_in_amp + nz_hs * s_hs_amp;

        /* ---- 事件层（无活跃 voice 时整段跳过，省 ISR 周期） ---- */
        ev = 0.0f;
        if (s_voice_active != 0U)
        {
            for (i = 0; i < AE_VOICES; i++)
            {
                ev += ae_voice_step(&s_voices[i]);
            }
        }

        /* ---- 收尾：软限幅 + 主音量 + 16bit 限幅 ---- */
        mix = ae_tanh_apx(eng + ev);
        v = (int32_t)(mix * AE_MASTER_GAIN * 32767.0f);
        if (v > 32767)  { v = 32767; }
        if (v < -32768) { v = -32768; }
        dst[2U * n]      = (int16_t)v;
        dst[2U * n + 1U] = (int16_t)v;

        /* 统计 */
        {
            uint16_t av = (uint16_t)((v < 0) ? -v : v);
            if (av > peak) { peak = av; }
        }
        sum_sq += (uint64_t)((int32_t)v * (int32_t)v);

        s_sample_idx++;
    }

    /* 块统计（ISR 写、主循环读：单字段 32bit 原子） */
    s_peak = peak;
    {
        uint32_t rms = (uint32_t)(sqrtf((float)(sum_sq / (uint64_t)frames)) + 0.5f);
        s_rms = (uint16_t)((rms > 65535U) ? 65535U : rms);
    }
    s_cpu_cycles = DWT->CYCCNT - t0;
    s_blocks++;
}

uint32_t AudioEngine_GetCpuCycles(void)
{
    return s_cpu_cycles;
}

void AudioEngine_LogStats(void)
{
    uint32_t cyc   = s_cpu_cycles;
    uint32_t block_cyc = (uint32_t)(((float)AE_BLOCK_FRAMES / (float)AE_FS) * 96000000.0f);
    uint32_t cpu_x10 = (block_cyc == 0U) ? 0U : (cyc * 1000U / block_cyc);

    usb_printf("[AUDIO] engine=1 fs=%lu block=%u rpm=%u load=%u%% peak=%u rms=%u cpu=%lu.%lu%%\r\n",
               (unsigned long)AE_FS,
               (unsigned)AE_BLOCK_FRAMES,
               (unsigned)s_ctrl.rpm,
               (unsigned)s_ctrl.throttle,
               (unsigned)s_peak,
               (unsigned)s_rms,
               (unsigned long)(cpu_x10 / 10U),
               (unsigned long)(cpu_x10 % 10U));
}

#else /* AUDIO_ENGINE == 0：默认构建空实现 */

void AudioEngine_Init(uint32_t fs_hz)
{
    (void)fs_hz;
}

void AudioEngine_Poll(void)
{
}

void AudioEngine_Render(int16_t *dst, uint16_t frames)
{
    uint16_t i;

    for (i = 0U; i < frames; i++)
    {
        dst[2U * i]      = 0;
        dst[2U * i + 1U] = 0;
    }
}

void AudioEngine_PostEvent(uint8_t type, uint16_t amp_q15)
{
    (void)type;
    (void)amp_q15;
}

void AudioEngine_SetInputs(const audio_ctrl_t *in)
{
    (void)in;
}

uint32_t AudioEngine_GetCpuCycles(void)
{
    return 0U;
}

void AudioEngine_LogStats(void)
{
    usb_printf("[AUDIO] engine not built (AUDIO_ENGINE=0)\r\n");
}

#endif /* AUDIO_ENGINE */
