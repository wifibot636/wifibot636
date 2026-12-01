# -*- coding: utf-8 -*-
"""v2b 预览脚本补丁：MENU/COUNTDOWN/FINISH 叠加层 + RACE HUD + 新 OFF TRACK 小字 + 尘土 y>100"""
import io

P = r'E:\6_harness\car-edc\f4-preview\_sim_race_preview.py'
s = io.open(P, encoding='utf-8').read()


def rep(old, new, cnt=1):
    n = s.count(old)
    assert n == cnt, 'count=%d expected %d for %r' % (n, cnt, old[:60])
    return s.replace(old, new)


# 1) FONT3 增加 O/F/T/C/K（供 OFF TRACK 3x5 小字）
s = rep(
    """FONT3 = {'R':[6,5,6,5,5],'P':[6,5,6,4,4],'M':[5,7,7,5,5],'k':[4,5,6,5,5],
         'm':[5,7,7,5,5],'/':[1,1,2,4,4],'h':[4,4,6,5,5],'G':[6,4,5,5,3],
         'E':[7,4,6,4,7],'A':[2,5,7,5,5],' ':[0,0,0,0,0]}""",
    """FONT3 = {'R':[6,5,6,5,5],'P':[6,5,6,4,4],'M':[5,7,7,5,5],'k':[4,5,6,5,5],
         'm':[5,7,7,5,5],'/':[1,1,2,4,4],'h':[4,4,6,5,5],'G':[6,4,5,5,3],
         'E':[7,4,6,4,7],'A':[2,5,7,5,5],' ':[0,0,0,0,0],
         'O':[7,5,5,5,7],'F':[7,4,6,4,4],'T':[7,2,2,2,2],'C':[7,4,4,4,7],'K':[5,5,6,5,5]}""")

# 2) FONT5X7_UP 扩到 A-Z + ':' '.' '/' + 空格
s = rep(
    """# v2a：HUD 英文 5x7（OFF TRACK）
FONT5X7_UP = {
    'O': (0x0E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    'F': (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x10),
    'T': (0x1F, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04),
    'R': (0x1E, 0x11, 0x11, 0x1E, 0x14, 0x12, 0x11),
    'A': (0x0E, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    'C': (0x0E, 0x11, 0x10, 0x10, 0x10, 0x11, 0x0E),
    'K': (0x11, 0x12, 0x14, 0x18, 0x14, 0x12, 0x11),
    ' ': (0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00),
}""",
    """# v2b：HUD 英文 5x7 全字母表（数字走 FONT）
FONT5X7_UP = {
    'A': (0x0E, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    'B': (0x1E, 0x11, 0x11, 0x1E, 0x11, 0x11, 0x1E),
    'C': (0x0E, 0x11, 0x10, 0x10, 0x10, 0x11, 0x0E),
    'D': (0x1E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x1E),
    'E': (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x1F),
    'F': (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x10),
    'G': (0x0E, 0x11, 0x10, 0x17, 0x11, 0x11, 0x0F),
    'H': (0x11, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    'I': (0x0E, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E),
    'J': (0x01, 0x01, 0x01, 0x01, 0x11, 0x11, 0x0E),
    'K': (0x11, 0x12, 0x14, 0x18, 0x14, 0x12, 0x11),
    'L': (0x10, 0x10, 0x10, 0x10, 0x10, 0x10, 0x1F),
    'M': (0x11, 0x1B, 0x15, 0x15, 0x11, 0x11, 0x11),
    'N': (0x11, 0x19, 0x15, 0x13, 0x11, 0x11, 0x11),
    'O': (0x0E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    'P': (0x1E, 0x11, 0x11, 0x1E, 0x10, 0x10, 0x10),
    'Q': (0x0E, 0x11, 0x11, 0x11, 0x15, 0x12, 0x0D),
    'R': (0x1E, 0x11, 0x11, 0x1E, 0x14, 0x12, 0x11),
    'S': (0x0F, 0x10, 0x10, 0x0E, 0x01, 0x01, 0x1E),
    'T': (0x1F, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04),
    'U': (0x11, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    'V': (0x11, 0x11, 0x11, 0x11, 0x11, 0x0A, 0x04),
    'W': (0x11, 0x11, 0x11, 0x15, 0x15, 0x15, 0x0A),
    'X': (0x11, 0x11, 0x0A, 0x04, 0x0A, 0x11, 0x11),
    'Y': (0x11, 0x11, 0x0A, 0x04, 0x04, 0x04, 0x04),
    'Z': (0x1F, 0x01, 0x02, 0x04, 0x08, 0x10, 0x1F),
    ':': (0x00, 0x04, 0x00, 0x00, 0x04, 0x00, 0x00),
    '.': (0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x04),
    '/': (0x01, 0x02, 0x02, 0x04, 0x08, 0x08, 0x10),
    ' ': (0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00),
}""")

# 3) draw_text5 支持数字；新增 3x5 小字
s = rep(
    """def draw_text5(img, x, ytop, txt, col, scale=1):
    for ch in txt:
        rows = FONT5X7_UP.get(ch, FONT5X7_UP[' '])""",
    """def draw_text5(img, x, ytop, txt, col, scale=1):
    for ch in txt:
        if ch.isdigit():
            rows = FONT[int(ch)]
        else:
            rows = FONT5X7_UP.get(ch, FONT5X7_UP[' '])""")

s = rep(
    """        x += 6*scale

def draw_dust""",
    """        x += 6*scale

def draw_small_text(img, x, ytop, txt, col):
    \"\"\"3x5 小字（RPM/km/h/GEAR/OFF TRACK）\"\"\"
    for ch in txt:
        rows = FONT3.get(ch, FONT3[' '])
        for fr, bits in enumerate(rows):
            for bc in range(3):
                if bits & (1 << (2 - bc)):
                    img.px(x + bc, ytop + fr, col)
        x += 4

def draw_dust""")

# 4) 尘土只近场 y>100
s = rep(
    "        y = HORIZON + 34 + seed % (ROAD_BOTTOM - HORIZON - 34)",
    "        y = 101 + seed % (ROAD_BOTTOM - 101)   # v2b：只在近场 y>100")

# 5) 在 frame 前插入 RACE HUD 与状态叠加层
s = rep(
    "def frame(player_dist, speed_ms, cars, hud=True, view_dx=0, off=False,",
    """def fmt_time(ms):
    m = int(ms // 60000); sec = (ms % 60000) / 1000.0
    return '%d:%04.1f' % (m, sec)

def draw_race_hud(img, lap, pos, lap_ms, best_ms, lap_dist):
    draw_text5(img, 4, 66, 'LAP ', C_TACH_WHITE)
    draw_text5(img, 4 + 5*6, 66, '%d/%d' % (lap, 3), C_TACH_WHITE)
    draw_text5(img, 250, 66, 'POS ', C_TACH_WHITE)
    draw_text5(img, 250 + 4*6, 66, '%d/4' % pos, C_TACH_WHITE)
    draw_text5(img, 4, 74, 'T ', C_TACH_WHITE)
    draw_text5(img, 4 + 2*6, 74, fmt_time(lap_ms), C_TACH_WHITE)
    if best_ms:
        draw_text5(img, 224, 74, 'BEST ', C_TACH_WHITE)
        draw_text5(img, 224 + 5*6, 74, fmt_time(best_ms), C_LED_AMBER)
    d = int(lap_dist + 0.5)
    draw_text5(img, 4, 82, 'D %03dM' % min(999, d), C_TACH_WHITE)

def draw_state_overlay(img, state, off, blink, lap, pos, lap_ms, best_ms,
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
            draw_text5(img, 190, 108, 'PRESS KEY', C_LED_RED)

def frame(player_dist, speed_ms, cars, hud=True, view_dx=0, off=False,""")

# 6) frame 增加状态参数并在 cars 后画叠加层；OFF TRACK 用 3x5 小字
s = rep(
    """def frame(player_dist, speed_ms, cars, hud=True, view_dx=0, off=False,
          dust_seed=0xACE1, blink=True):""",
    """def frame(player_dist, speed_ms, cars, hud=True, view_dx=0, off=False,
          dust_seed=0xACE1, blink=True, state='RACE', lap=1, pos=1,
          lap_ms=0, best_ms=0, total_ms=0.0, lap_dist=0.0, cd_step=0, go=False):""")

s = rep(
    """    if off:
        draw_dust(img, dust_seed)
        if blink:
            draw_text5(img, 133, 68, 'OFF TRACK', C_LED_RED)
    draw_cockpit(img)""",
    """    if off:
        draw_dust(img, dust_seed)
    draw_state_overlay(img, state, off, blink, lap, pos, lap_ms, best_ms,
                       total_ms, lap_dist, cd_step, go)
    draw_cockpit(img)""")

# 7) render 透传状态参数
s = rep(
    """def render(player_dist, speed_ms, cars, out_png, scale=2, hud=True,
           view_dx=0, off=False, dust_seed=0xACE1, blink=True):
    save_png(frame(player_dist, speed_ms, cars, hud, view_dx, off, dust_seed, blink),
             out_png, scale)""",
    """def render(player_dist, speed_ms, cars, out_png, scale=2, hud=True,
           view_dx=0, off=False, dust_seed=0xACE1, blink=True, state='RACE',
           lap=1, pos=1, lap_ms=0, best_ms=0, total_ms=0.0, lap_dist=0.0,
           cd_step=0, go=False):
    save_png(frame(player_dist, speed_ms, cars, hud, view_dx, off, dust_seed,
                   blink, state, lap, pos, lap_ms, best_ms, total_ms, lap_dist,
                   cd_step, go), out_png, scale)""")

# 8) __main__ 末尾追加 v2b 状态帧 + v2b 日志样例
s = s.rstrip('\r\n') + """

    # ==== v2b：MENU / COUNTDOWN(2) / FINISH 状态帧 ====
    render(120.0, 0.0, [2.4, 4.2, 6.8], out + '_menu.png', scale=2, state='MENU')
    render(120.0, 0.0, [2.4, 4.2, 6.8], out + '_countdown.png', scale=2,
           state='COUNTDOWN', cd_step=1, hud=False)
    render(120.0, 0.0, [2.4, 4.2, 6.8], out + '_finish.png', scale=2,
           state='FINISH', lap=3, pos=2, total_ms=542300.0, best_ms=168500.0,
           hud=False)
    render(120.0, 44.4, [2.4, 4.2, 6.8], out + '_race_hud.png', scale=2,
           state='RACE', lap=2, pos=1, lap_ms=61400, best_ms=59800,
           lap_dist=820.0)

    # ==== v2b：1Hz 日志样例（含 state/cp/lap/finish 与 race 行）====
    v2b = []
    v2b.append('[RACE] demo init spi=race24M presc=2 frame_ms=30 auto=1')
    v2b.append('[RACE] state=COUNTDOWN')
    v2b.append('[RACE] state=RACE laps=3')
    for k in range(3):
        v2b.append('[RACE] cp lap=%d cp=%d t=%lums total=%lums'
                    % (k+1, 1, 7400+k*1000, 7400+k*1000))
    v2b.append('[RACE] cp lap=1 cp=2 t=14800ms total=14800ms')
    v2b.append('[RACE] cp lap=1 cp=3 t=22300ms total=22300ms')
    v2b.append('[RACE] lap n=1 time=67400ms best=67400ms total=67400ms')
    v2b.append('[RACE] cp lap=2 cp=1 t=74100ms total=74100ms')
    v2b.append('[RACE] lap n=2 time=66200ms best=66200ms total=133600ms')
    v2b.append('[RACE] lap n=3 time=67900ms best=66200ms total=201500ms')
    v2b.append('[RACE] finish total=201500ms best=66200ms pos=2 pass=1')
    v2b.append('[RACE] fps=31 min=28 draw_us=7100 spi_us=14900 wait_us=9600 '
               'bands=20 px=24150 spi_err=0 dma=1 presc=2 spd=147 gear=5 thr=1 '
               'brk=0 enc=0 steer=12 auto=0 col=1 off=0 lap=1 cp=2 state=2')
    v2b.append('[RACE] race rt=133600ms lap_ms=66200ms best=66200ms pos=2 pass=1 dist=820m')
    with open(r'E:\\6_harness\\car-edc\\f4-preview\\serial_log_v2b_sample.txt',
              'w', encoding='utf-8', newline='') as f:
        f.write('\\r\\n'.join(v2b) + '\\r\\n')
    print('wrote serial_log_v2b_sample.txt (%d lines)' % len(v2b))
"""

io.open(P, 'w', encoding='utf-8', newline='').write(s)
print('v2b preview patch applied')
