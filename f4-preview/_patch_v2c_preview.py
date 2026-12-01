# -*- coding: utf-8 -*-
"""v2c 预览脚本补丁：云带视差/夜色调/暗角/指数雾、粒子(火花+胎烟)、
名次横幅、结果页增强、菜单/倒计时底框、速度线加强。"""
import io

P = r'E:\6_harness\car-edc\f4-preview\_sim_race_preview.py'
s = io.open(P, encoding='utf-8').read()
steps = []


def rep(old, new, cnt=1, tag=''):
    global s
    n = s.count(old)
    assert n == cnt, '[%s] count=%d' % (tag, n)
    s = s.replace(old, new)
    steps.append(tag)


# ---------- A) 颜色 ----------
rep(
    """C_SEAM, C_SPEEDLINE = rgb(0x101014), rgb(0xE8E8F0)""",
    """C_SEAM, C_SPEEDLINE = rgb(0x101014), rgb(0xE8E8F0)
# v2c
C_VEIL = rgb(0x14151B)
C_SPARK, C_SPARK2 = rgb(0xFFE08A), rgb(0xFF7030)
C_SMOKE, C_SMOKE2 = rgb(0xA8A8B0), rgb(0x6E6E78)
C_CLOUD = rgb(0xE8A98A)
NIGHT = rgb(0x120E1A)""", tag='colors')

# ---------- B) 云带高度表 + 粒子绘制函数 ----------
rep(
    """def build_sky(img):
    for y in range(HORIZON):""",
    """CLOUD_H = []
for _x in range(512):
    _xx = float(_x)
    _h = 9.0 + 5.0*math.sin(_xx*0.031) + 4.0*math.sin(_xx*0.017+1.7) + 3.0*math.sin(_xx*0.071+0.4)
    CLOUD_H.append(max(0, min(22, int(_h))))

def draw_sparks(img, cx, cy, seed=0x1D2B, n=8):
    \"\"\"火花：起源点周围 120~340ms 寿命的 1~2px 点（离线静态帧）\"\"\"
    for i in range(n):
        seed = ((seed << 7) ^ seed) & 0xFFFF
        seed = (seed ^ (seed >> 9)) & 0xFFFF
        seed = ((seed << 8) ^ seed) & 0xFFFF
        x = cx + seed % 15 - 7
        seed = ((seed << 7) ^ seed) & 0xFFFF
        seed = (seed ^ (seed >> 9)) & 0xFFFF
        y = cy + seed % 7 - 3
        img.span(x, y, 2 if (i & 1) == 0 else 1, C_SPARK2 if (i % 3) == 0 else C_SPARK)

def draw_smoke(img, cx, cy, seed=0x51AB, n=6):
    \"\"\"胎烟：近场 2px 灰斑\"\"\"
    for i in range(n):
        seed = ((seed << 7) ^ seed) & 0xFFFF
        seed = (seed ^ (seed >> 9)) & 0xFFFF
        x = cx + seed % 11 - 5
        y = cy + seed % 7
        img.span(x, y, 2, C_SMOKE2 if (i & 1) else C_SMOKE)

def build_sky(img, cloud_off=0):
    for y in range(HORIZON):""", tag='clouds_particles')

rep(
    """        if i >= 8: i, f = 7, 255
        else: f = int((p-i)*255)
        img.p[y] = [mix(S_SKY[i], S_SKY[i+1], f)]*RW""",
    """        if i >= 8: i, f = 7, 255
        else: f = int((p-i)*255)
        base = mix(S_SKY[i], S_SKY[i+1], f)
        # v2c：夜色调 + 上下暗角
        dx = y - HORIZON//2
        vig = max(0, min(120, (dx*dx*420)//(HORIZON*HORIZON)))
        base = mix(base, NIGHT, 26)
        base = mix(base, (0, 0, 0), vig)
        img.p[y] = [base]*RW""", tag='sky_tint')

rep(
    """            if (x, y) in STARS and y < 40: c = C_STAR
            img.p[y][x] = c""",
    """            if (x, y) in STARS and y < 40: c = C_STAR
            img.p[y][x] = c
    # v2c：1~2 层云带视差（避开太阳圆盘/山体，y<=38）
    if cloud_off:
        for y in range(10, 39):
            for x in range(RW):
                h1 = CLOUD_H[(x + cloud_off) & 511]
                h2 = CLOUD_H[(x + cloud_off//2 + 200) & 511]
                y1 = 30 - (h1*2)//3
                y2 = 38 - (h2*2)//3
                f = 0
                if y1 <= y <= 30: f = 140
                elif y2 <= y <= 38: f = 85
                if f and ((x-236)*(x-236) + (y-44)*(y-44)) > 700:
                    img.p[y][x] = mix(S_SKY[y*8//(HORIZON-1)] if False else img.p[y][x], C_CLOUD, f)""", tag='cloud_draw')

# ---------- C) 道路指数雾 ----------
rep(
    """    if i < 14:
        fw = int((1.0-i/14.0)*190)
        grass = mix(grass, P_FOG, fw); road = mix(road, P_FOG, fw); sh = mix(sh, P_FOG, fw)""",
    """    # v2c：夜色调 + 指数距离雾
    tint = rgb(0x0E0C14)
    grass = mix(grass, tint, 22); road = mix(road, tint, 22); sh = mix(sh, tint, 20)
    if i < 20:
        k = 1.0 - i/20.0
        fw = int(k*k*235)
        grass = mix(grass, P_FOG, fw); road = mix(road, P_FOG, fw); sh = mix(sh, P_FOG, fw)""", tag='road_fog')

# ---------- D) 速度线加强 ----------
rep(
    """def draw_speed_lines(img, player_dist, speed_kmh):
    if speed_kmh < 120.0: return
    for i in range(6):
        ph = player_dist*6.0 + i*11.7
        y = 88 + int(math.fmod(ph*3.1, 26.0))
        ln = 10 + int(math.fmod(ph*5.3, 12.0))""",
    """def draw_speed_lines(img, player_dist, speed_kmh):
    if speed_kmh < 120.0: return
    n = 10 if speed_kmh > 180.0 else 6
    for i in range(n):
        ph = player_dist*6.0 + i*11.7
        y = 88 + int(math.fmod(ph*3.1, 30.0))
        ln = 10 + int(math.fmod(ph*5.3, 12.0)) + (6 if speed_kmh > 180.0 else 0)""", tag='speedlines')

# ---------- E) 底框/阴影 + 状态叠加层 ----------
rep(
    """def draw_state_overlay(img, state, off, blink, lap, pos, lap_ms, best_ms,
                       total_ms, lap_dist, cd_step, go):
    if state == 'MENU':
        draw_text5(img, 82, 70, 'RACE DEMO', C_TACH_WHITE, 2)
        draw_text5(img, 100, 94, 'HOLD BRAKE', C_LED_AMBER)
        draw_text5(img, 100, 102, 'TO START', C_LED_AMBER)
        draw_text5(img, 88, 110, '3 LAPS 1500M', C_LABEL)
    elif state == 'COUNTDOWN':
        if cd_step <= 2:
            draw_text5(img, 145, 74, str(3 - cd_step), C_LED_RED, 6)
        else:
            draw_text5(img, 142, 74, 'GO', C_LED_GREEN, 6)
        draw_text5(img, 110, 64, 'GET READY', C_LABEL)
    elif state == 'RACE':
        if go:
            draw_text5(img, 142, 74, 'GO', C_LED_GREEN, 6)
        draw_race_hud(img, lap, pos, lap_ms, best_ms, lap_dist)
        if off and blink:
            draw_small_text(img, 141, 70, 'OFF TRACK', C_LED_RED)
    elif state == 'FINISH':
        draw_text5(img, 100, 66, 'FINISH', C_TACH_WHITE, 3)
        draw_text5(img, 70, 92, 'TOTAL ', C_TACH_WHITE)
        draw_text5(img, 70 + 6*6, 92, fmt_time(total_ms), C_TACH_WHITE)
        draw_text5(img, 70, 100, 'BEST  ', C_TACH_WHITE)
        draw_text5(img, 70 + 6*6, 100, fmt_time(best_ms), C_LED_AMBER)
        draw_text5(img, 70, 108, 'POS %d/4' % pos, C_TACH_WHITE)
        if (int(total_ms) // 400) % 2 == 0:
            draw_text5(img, 190, 108, 'PRESS KEY', C_LED_RED)""",
    """def draw_panel(img, x, y, w, h, col=None):
    img.rect(x, y, w, h, col or C_VEIL)

def draw_text_shadow(img, x, y, txt, col, scale=1):
    draw_text5(img, x+1, y+1, txt, C_CAR_SHAD, scale)
    draw_text5(img, x, y, txt, col, scale)

def draw_state_overlay(img, state, off, blink, lap, pos, lap_ms, best_ms,
                       total_ms, lap_dist, cd_step, go,
                       banner_kind=0, banner_pos=0, lap_times=()):
    if state == 'MENU':
        draw_text_shadow(img, 82, 66, 'RACE DEMO', C_TACH_WHITE, 2)
        draw_panel(img, 70, 84, 180, 32)
        draw_text5(img, 100, 88, 'HOLD BRAKE', C_LED_AMBER)
        draw_text5(img, 100, 96, 'TO START', C_LED_AMBER)
        draw_text5(img, 88, 108, '3 LAPS 1500M', C_TACH_WHITE)
    elif state == 'COUNTDOWN':
        draw_panel(img, 100, 64, 120, 10)
        draw_text5(img, 110, 66, 'GET READY', C_TACH_WHITE)
        if cd_step <= 2:
            draw_text_shadow(img, 147, 78, str(3 - cd_step), C_LED_RED, 5)
        else:
            draw_text_shadow(img, 130, 78, 'GO', C_LED_GREEN, 5)
    elif state == 'RACE':
        if go:
            draw_text_shadow(img, 130, 78, 'GO', C_LED_GREEN, 5)
        draw_race_hud(img, lap, pos, lap_ms, best_ms, lap_dist)
        if off and blink:
            draw_small_text(img, 141, 70, 'OFF TRACK', C_LED_RED)
        if banner_kind:
            draw_panel(img, 246, 86, 62, 10)
            draw_text5(img, 250, 88, 'P%d%s' % (banner_pos, '^' if banner_kind == 1 else 'v'),
                       C_LED_GREEN if banner_kind == 1 else C_LED_RED)
    elif state == 'FINISH':
        # v2c：结果页增强（底框 / TOTAL/BEST / POS 大字 / LAP1-3 分段）
        draw_panel(img, 52, 64, 218, 54)
        draw_text_shadow(img, 100, 66, 'FINISH', C_TACH_WHITE, 2)
        draw_text5(img, 62, 82, 'TOTAL ' + fmt_time(total_ms), C_TACH_WHITE)
        draw_text5(img, 62, 90, 'BEST  ', C_TACH_WHITE)
        draw_text5(img, 62 + 6*6, 90, fmt_time(best_ms), C_LED_AMBER)
        for li in range(3):
            t = lap_times[li] if li < len(lap_times) else 0.0
            draw_text5(img, 62, 98 + li*6, 'L%d ' % (li+1) +
                       (fmt_time(t) if t else '---'),
                       C_TACH_WHITE if t else C_LABEL)
        draw_text5(img, 246, 66, 'P%d' % pos,
                   C_LED_AMBER if pos == 1 else C_TACH_WHITE, 2)
        if (int(total_ms) // 400) % 2 == 0:
            draw_text5(img, 200, 110, 'PRESS KEY', C_LED_RED)""", tag='overlay')

# ---------- F) frame / render 传参 ----------
rep(
    """def frame(player_dist, speed_ms, cars, hud=True, view_dx=0, off=False,
          dust_seed=0xACE1, blink=True, state='RACE', lap=1, pos=1,
          lap_ms=0, best_ms=0, total_ms=0.0, lap_dist=0.0, cd_step=0, go=False):""",
    """def frame(player_dist, speed_ms, cars, hud=True, view_dx=0, off=False,
          dust_seed=0xACE1, blink=True, state='RACE', lap=1, pos=1,
          lap_ms=0, best_ms=0, total_ms=0.0, lap_dist=0.0, cd_step=0, go=False,
          cloud_off=0, banner_kind=0, banner_pos=0, lap_times=(),
          sparks=None, smoke=None):""", tag='frame_sig')

rep(
    """    img = Img()
    build_sky(img)""",
    """    img = Img()
    build_sky(img, cloud_off)""", tag='frame_buildsky')

rep(
    """    draw_speed_lines(img, player_dist, kmh)
    draw_cars(img, curve, cars, view_dx)""",
    """    draw_speed_lines(img, player_dist, kmh)
    draw_cars(img, curve, cars, view_dx)
    if sparks:  draw_sparks(img, *sparks)
    if smoke:   draw_smoke(img, *smoke)""", tag='frame_particles')

rep(
    """    draw_state_overlay(img, state, off, blink, lap, pos, lap_ms, best_ms,
                       total_ms, lap_dist, cd_step, go)""",
    """    draw_state_overlay(img, state, off, blink, lap, pos, lap_ms, best_ms,
                       total_ms, lap_dist, cd_step, go,
                       banner_kind, banner_pos, lap_times)""", tag='frame_overlay')

rep(
    """def render(player_dist, speed_ms, cars, out_png, scale=2, hud=True,
           view_dx=0, off=False, dust_seed=0xACE1, blink=True, state='RACE',
           lap=1, pos=1, lap_ms=0, best_ms=0, total_ms=0.0, lap_dist=0.0,
           cd_step=0, go=False):
    save_png(frame(player_dist, speed_ms, cars, hud, view_dx, off, dust_seed,
                   blink, state, lap, pos, lap_ms, best_ms, total_ms, lap_dist,
                   cd_step, go), out_png, scale)""",
    """def render(player_dist, speed_ms, cars, out_png, scale=2, hud=True,
           view_dx=0, off=False, dust_seed=0xACE1, blink=True, state='RACE',
           lap=1, pos=1, lap_ms=0, best_ms=0, total_ms=0.0, lap_dist=0.0,
           cd_step=0, go=False, cloud_off=0, banner_kind=0, banner_pos=0,
           lap_times=(), sparks=None, smoke=None):
    save_png(frame(player_dist, speed_ms, cars, hud, view_dx, off, dust_seed,
                   blink, state, lap, pos, lap_ms, best_ms, total_ms, lap_dist,
                   cd_step, go, cloud_off, banner_kind, banner_pos, lap_times,
                   sparks, smoke), out_png, scale)""", tag='render_sig')

# ---------- G) 新增 v2c 预览帧与日志样例 ----------
rep(
    """    render(120.0, 44.4, [2.4, 4.2, 6.8], out + '_race_hud.png', scale=2,
           state='RACE', lap=2, pos=1, lap_ms=61400, best_ms=59800,
           lap_dist=820.0)""",
    """    render(120.0, 44.4, [2.4, 4.2, 6.8], out + '_race_hud.png', scale=2,
           state='RACE', lap=2, pos=1, lap_ms=61400, best_ms=59800,
           lap_dist=820.0, cloud_off=96)
    # ==== v2c：云带视差 / 名次横幅 / 火花 / 胎烟 / 结果页增强 ====
    render(120.0, 44.4, [2.4, 4.2, 6.8], out + '_clouds.png', scale=2,
           state='RACE', lap=2, pos=1, lap_ms=61400, best_ms=59800,
           lap_dist=820.0, cloud_off=180)
    render(120.0, 44.4, [2.4, 4.2, 6.8], out + '_banner.png', scale=2,
           state='RACE', lap=2, pos=3, lap_ms=61400, best_ms=59800,
           lap_dist=820.0, banner_kind=1, banner_pos=3, cloud_off=96)
    render(120.0, 30.0, [0.85, 3.2, 6.0], out + '_spark.png', scale=2,
           view_dx=4, sparks=(160, 106, 0x1D2B, 10), cloud_off=96)
    render(118.0, 34.0, [2.4, 4.2, 6.8], out + '_smoke.png', scale=2,
           view_dx=2, smoke=(160, 108, 0x51AB, 8), cloud_off=96)
    render(120.0, 0.0, [2.4, 4.2, 6.8], out + '_finish.png', scale=2,
           state='FINISH', lap=3, pos=2, total_ms=542300.0, best_ms=168500.0,
           lap_times=(168500.0, 186400.0, 187400.0), hud=False)""", tag='frames_v2c')

rep(
    """    print('wrote serial_log_v2b_sample.txt (%d lines)' % len(v2b))""",
    """    print('wrote serial_log_v2b_sample.txt (%d lines)' % len(v2b))

    # ==== v2c：1Hz 日志样例（AI 性格/粒子不打印；含 cp/lap/finish 与 state 行）====
    v2c = [
        '[RACE] demo init spi=24M presc=2 frame_ms=30 auto=1',
        '[RACE] clk hclk=96000000 pclk1=48000000 pclk2=96000000 cr1=0x0344',
        '[RACE] spitest bytes=4096 us=1560 MBps=2.6 presc=2',
        '[RACE] spitest bytes=640 us=243 MBps=2.6 presc=2',
        '[RACE] spitest bytes=528 us=201 MBps=2.6 presc=2',
        '[RACE] spitest dma bytes=4096 us=1390',
        '[RACE] spitest bytes=4096 us=3110 MBps=1.3 presc=4',
        '[RACE] init presc=2 spi_ok=1 ram=1052 batch=1 dma=1 cl15fps=1',
        '[RACE] state=COUNTDOWN',
        '[RACE] state=RACE laps=3',
        '[RACE] cp lap=1 cp=1 t=7100ms total=7100ms',
        '[RACE] cp lap=1 cp=2 t=14300ms total=14300ms',
        '[RACE] cp lap=1 cp=3 t=21500ms total=21500ms',
        '[RACE] lap n=1 time=65200ms best=65200ms total=65200ms',
        '[RACE] cp lap=2 cp=1 t=72300ms total=72300ms',
        '[RACE] cp lap=2 cp=2 t=79600ms total=79600ms',
        '[RACE] cp lap=2 cp=3 t=86900ms total=86900ms',
        '[RACE] lap n=2 time=64800ms best=64800ms total=130000ms',
        '[RACE] hit car=0 gap=113 lane=-18 spd=132',
        '[RACE] wall side=1 spd=121 n=1',
        '[RACE] offpen t=2120ms spd=88 offn=1',
        '[RACE] cp lap=3 cp=1 t=194700ms total=194700ms',
        '[RACE] lap n=3 time=66100ms best=64800ms total=261200ms',
        '[RACE] finish total=261200ms best=64800ms pos=1 pass=2',
        '[RACE] state=MENU',
        '[RACE] fps=29 min=26 draw_us=10600 spi_us=16400 wait_us=9800 '
        'bands=18 px=23880 spi_err=0 dma=1 presc=2 spd=146 gear=5 thr=1 '
        'brk=0 enc=0 steer=-12 auto=0 col=1 off=0 lap=2 cp=3 state=2',
        '[RACE] race rt=130000ms lap_ms=64800ms best=64800ms pos=1 pass=2 dist=820m',
    ]
    with open(r'E:\\6_harness\\car-edc\\f4-preview\\serial_log_v2c_sample.txt',
              'w', encoding='utf-8', newline='') as f:
        f.write('\\r\\n'.join(v2c) + '\\r\\n')
    print('wrote serial_log_v2c_sample.txt (%d lines)' % len(v2c))""", tag='log_v2c')

io.open(P, 'w', encoding='utf-8', newline='').write(s)
print('v2c preview patch applied, steps=%d' % len(steps))
