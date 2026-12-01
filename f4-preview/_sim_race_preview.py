# _sim_race_preview.py -- 离线镜像 race_demo.c v1e（座舱 A + 跨天空带路边参照物）
# 纯标准库（zlib 手写 PNG）。与 C 侧同一套坐标/配色/绘制顺序：
#   天空/草地 -> 路边物体（可跨越天空带）-> 路面 -> 路面横纹 -> 速度线/AI 车/A 柱
#   -> 座舱 A（车顶/A柱/后视镜/仪表台/仪表屏）-> 圆表静态/方向盘 -> 仪表动态
import zlib, struct, math, sys

RW, RH = 320, 172
HORIZON = 64
ROAD_BOTTOM = 118
PERS = 54.0
DYN_TOP = 16

def rgb(v): return ((v >> 16) & 255, (v >> 8) & 255, v & 255)
def mix(a, b, w):
    if w <= 0: return a
    if w >= 255: return b
    return tuple((a[i]*(255-w) + b[i]*w)//255 for i in range(3))

SKY_STOPS = [0x0E1230,0x1B2150,0x3A2A5E,0x6B3570,0xB04A63,0xE0674F,0xF58A52,0xFFB36B,0xFFD9A0]
S_SKY = [rgb(x) for x in SKY_STOPS]
P_SUN, P_FOG = rgb(0xFFF3D6), rgb(0xE08A6A)
P_GRASS_FAR, P_GRASS_NEAR = rgb(0x2A3320), rgb(0x4A5A3A)
P_ROAD_FAR, P_ROAD_NEAR = rgb(0x33333B), rgb(0x3A3A42)
P_SHOULDER_R, P_SHOULDER_W = rgb(0xC2543E), rgb(0xE4DAC6)
C_MTN_FAR, C_MTN_NEAR = rgb(0x2A1F3E), rgb(0x3A2B4A)
C_LINE = rgb(0xE4DAC6)
C_ROOF, C_ROOF_EDGE = rgb(0x0C0D10), rgb(0x1E1F25)
C_APILLAR, C_APILLAR_H = rgb(0x0A0B0E), rgb(0x2E3039)
C_MIRROR_O, C_MIRROR_G = rgb(0x0E0F13), rgb(0x202830)
C_DASHBOARD = rgb(0x14151A)
C_DASH_TOP1, C_DASH_TOP2 = rgb(0x34363F), rgb(0x1E2027)
C_GLASS_F, C_PANEL = rgb(0x2E313A), rgb(0x0A0B0F)
C_TACH_RING = rgb(0x545866)
C_TACH_WHITE = rgb(0xEEF0F6)
C_TACH_RED = rgb(0xD83A2E)
C_TICK_RED, C_TICK_DIM = rgb(0xE03C30), rgb(0xD8DAE2)
C_LABEL = rgb(0x484C54)
C_STAR = rgb(0xC8CCDA)
C_WHEEL, C_WHEEL_HI = rgb(0x18191F), rgb(0x282A34)
C_TAIL = rgb(0xFF2020)
C_LED_OFF = rgb(0x26262E)
C_LED_GREEN, C_LED_AMBER, C_LED_RED = rgb(0x40E070), rgb(0xFFC030), rgb(0xFF3030)
C_CAR_BODY, C_CAR_WIN, C_CAR_SHAD = rgb(0x191B21), rgb(0x343A46), rgb(0x0C0D10)
# v1e 参照物
C_POLE, C_POLE_ARM = rgb(0x2A2C33), rgb(0x3A3D46)
C_POST, C_POST_RED = rgb(0xF0ECE0), rgb(0xE0483C)
C_BUSH, C_GUARD = rgb(0x2C3626), rgb(0x6A7078)
C_SEAM, C_SPEEDLINE = rgb(0x101014), rgb(0xE8E8F0)
# v2c
C_VEIL = rgb(0x14151B)
C_SPARK, C_SPARK2 = rgb(0xFFE08A), rgb(0xFF7030)
C_SMOKE, C_SMOKE2 = rgb(0xA8A8B0), rgb(0x6E6E78)
C_CLOUD = rgb(0xE8A98A)
C_HILL_FAR = rgb(0x3A2E4A)   # v2d 远山丘（雾化暗紫）
C_HILL_NEAR = rgb(0x4A3A52)  # v2d 近山丘（暗紫褐）
C_DIRT = rgb(0x6A5438)      # v2d 土路/草地裸土
NIGHT = rgb(0x120E1A)

FONT = [
 [0x0E,0x11,0x13,0x15,0x19,0x11,0x0E], [0x04,0x0C,0x04,0x04,0x04,0x04,0x0E],
 [0x0E,0x11,0x01,0x02,0x04,0x08,0x1F], [0x1F,0x02,0x04,0x02,0x01,0x11,0x0E],
 [0x02,0x06,0x0A,0x12,0x1F,0x02,0x02], [0x1F,0x10,0x1E,0x01,0x01,0x11,0x0E],
 [0x06,0x08,0x10,0x1E,0x11,0x11,0x0E], [0x1F,0x01,0x02,0x04,0x08,0x08,0x08],
 [0x0E,0x11,0x11,0x0E,0x11,0x11,0x0E], [0x0E,0x11,0x11,0x0F,0x01,0x02,0x0C]]
FONT3 = {'R':[6,5,6,5,5],'P':[6,5,6,4,4],'M':[5,7,7,5,5],'k':[4,5,6,5,5],
         'm':[5,7,7,5,5],'/':[1,1,2,4,4],'h':[4,4,6,5,5],'G':[6,4,5,5,3],
         'E':[7,4,6,4,7],'A':[2,5,7,5,5],' ':[0,0,0,0,0],
         'O':[7,5,5,5,7],'F':[7,4,6,4,4],'T':[7,2,2,2,2],'C':[7,4,4,4,7],'K':[5,5,6,5,5]}
SHIFT_LED_RPM = [3600,4000,4400,4800,5200,5600]
GEAR_TOP = [30.0,60.0,95.0,135.0,175.0,999.0]
LANES = [-0.62, 0.06, 0.55]

# type, side0, spacing, init_dist（与 C race_objs_init 一致）
OBJS = [('pole',0,32.0,26.0),('pole',1,32.0,29.0),
        ('post',0,15.0,1.0),('post',1,15.0,3.0),('post',0,15.0,6.0),
        ('post',1,15.0,9.0),('post',0,15.0,12.0),('post',1,15.0,14.0),
        ('bush',0,26.0,12.0),('bush',1,26.0,29.0),('bush',1,26.0,18.0),
        ('guard',0,34.0,4.0),('guard',1,34.0,22.0),
        ('seam',0,20.0,2.0),('seam',0,20.0,9.0),('seam',0,20.0,16.0)]

# ==== v2e2：赛道曲率脚本（与 C race_curve_tab_build 同算法） ====
RC_TAB_LEN, RC_OFF_N, RC_MAX_M, RC_PX = 2048, 401, 400.0, 0.023
# v2e3：真实针孔投影常数（F: px·m 焦距，眼高 1.30m，路半宽 5.40m，车高 1.50m）
PROJ_F, EYE_H, ROAD_HALF_M = 200.0, 1.30, 5.40
V2E5_MAX_W, V2E5_MAX_H = 112.0, 52.0
V2E5_NEAR_CULL, V2E5_FADE_M, V2E5_LOD_NEAR = 3.2, 5.5, 8.0
RC_TAB = [0]*RC_TAB_LEN
RC_OFF = [0.0]*RC_OFF_N
PLAYER_DIST = 0.0

def curve_tab_build():
    seed = 0x2F17
    pos = 0
    while pos < RC_TAB_LEN:
        ln = 80 + seed % 81
        for _ in range(ln):
            if pos < RC_TAB_LEN: RC_TAB[pos] = 0; pos += 1
        seed = (seed * 25173 + 13849) & 0xFFFF
        amp = (0.30, 0.55, 0.85)[seed % 3]
        sign = 1 if (seed & 0x0100) else -1
        hold = 80 + ((seed >> 5) % 41)
        for m in range(40):
            if pos < RC_TAB_LEN: RC_TAB[pos] = int(amp*m/40.0*sign*100.0); pos += 1
        for m in range(hold):
            if pos < RC_TAB_LEN: RC_TAB[pos] = int(amp*sign*100.0); pos += 1
        for m in range(40):
            if pos < RC_TAB_LEN: RC_TAB[pos] = int(amp*(1.0-m/40.0)*sign*100.0); pos += 1
        seed = (seed * 25173 + 13849) & 0xFFFF

def prep_curve(player_dist):
    global PLAYER_DIST
    PLAYER_DIST = player_dist
    slope = 0.0
    xo = 0.0
    base = int(player_dist)
    for i in range(RC_OFF_N):
        k = RC_TAB[(base + i) % RC_TAB_LEN] * 0.00005   # v2e3：曲率(1/m)=tab*5e-5
        slope += k
        xo += slope
        RC_OFF[i] = xo          # v2e3：偏移以米计，投影时再乘 F/d

def race_curve_off(d):
    if d <= 0.0: return 0.0
    if d >= RC_OFF_N - 1: return RC_OFF[RC_OFF_N - 1]
    i = int(d); f = d - i
    return RC_OFF[i]*(1.0-f) + RC_OFF[i+1]*f

def pick_curve_dist(sign, minamp=0.5, run=70):
    for base in range(0, RC_TAB_LEN-run, 3):
        ok = True
        for k in range(0, run, 5):
            v = RC_TAB[(base+k) % RC_TAB_LEN] * 0.01
            if abs(v) < minamp or (v > 0) != (sign > 0):
                ok = False; break
        if ok:
            return float(base)
    return 300.0

curve_tab_build()

class Img:
    def __init__(self): self.p = [[(0,0,0)]*RW for _ in range(RH)]
    def px(self, x, y, c):
        if 0 <= x < RW and 0 <= y < RH: self.p[y][x] = c
    def span(self, x, y, w, c):
        if not (0 <= y < RH): return
        for i in range(max(0,x), min(RW,x+max(0,w))): self.p[y][i] = c
    def rect(self, x, y, w, h, c):
        for j in range(y, y+h): self.span(x, j, w, c)

STARS = [(36,12),(58,26),(80,8),(104,20),(128,6),(150,30),(176,14),(200,24),
         (224,9),(248,28),(272,16),(296,22),(66,34),(210,35)]

C_DUST = rgb(0x8A7048)
C_DUST2 = rgb(0xC0A26A)

# v2b：HUD 英文 5x7 全字母表（数字走 FONT）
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
}

def draw_text5(img, x, ytop, txt, col, scale=1):
    for ch in txt:
        if ch.isdigit():
            rows = FONT[int(ch)]
        else:
            rows = FONT5X7_UP.get(ch, FONT5X7_UP[' '])
        for fr, bits in enumerate(rows):
            for bc in range(5):
                if bits & (1 << (4 - bc)):
                    img.rect(x + bc*scale, ytop + fr*scale, scale, scale, col)
        x += 6*scale

def draw_small_text(img, x, ytop, txt, col):
    """3x5 小字（RPM/km/h/GEAR/OFF TRACK）"""
    for ch in txt:
        rows = FONT3.get(ch, FONT3[' '])
        for fr, bits in enumerate(rows):
            for bc in range(3):
                if bits & (1 << (2 - bc)):
                    img.px(x + bc, ytop + fr, col)
        x += 4

def draw_dust(img, seed=0xACE1, n=18):
    for i in range(n):
        seed = ((seed << 7) ^ seed) & 0xFFFF
        seed = (seed ^ (seed >> 9)) & 0xFFFF
        seed = ((seed << 8) ^ seed) & 0xFFFF
        if seed == 0: seed = 0xACE1
        x = 20 + seed % 280
        seed = ((seed << 7) ^ seed) & 0xFFFF
        seed = (seed ^ (seed >> 9)) & 0xFFFF
        seed = ((seed << 8) ^ seed) & 0xFFFF
        y = 101 + seed % (ROAD_BOTTOM - 101)   # v2b：只在近场 y>100
        col = C_DUST2 if (i & 1) else C_DUST
        img.span(x, y, 2 if (i % 3 == 0) else 1, col)

CLOUD_H = []
for _x in range(512):
    _xx = float(_x)
    _h = 9.0 + 5.0*math.sin(_xx*0.031) + 4.0*math.sin(_xx*0.017+1.7) + 3.0*math.sin(_xx*0.071+0.4)
    CLOUD_H.append(max(0, min(22, int(_h))))

HILL_TOP = 30
HILL_H_F = []
HILL_H_N = []
for _x in range(512):
    _xx = float(_x)
    _hf = 17.0 + 9.0*math.sin(_xx*0.019) + 6.0*math.sin(_xx*0.0073+1.1) + 3.0*math.sin(_xx*0.041+2.4)
    _hn = 10.0 + 6.0*math.sin(_xx*0.027+0.8) + 4.0*math.sin(_xx*0.011+2.9) + 2.0*math.sin(_xx*0.063+0.3)
    HILL_H_F.append(max(6, min(34, int(_hf))))
    HILL_H_N.append(max(4, min(20, int(_hn))))


def draw_sparks(img, cx, cy, seed=0x1D2B, n=8):
    """火花：起源点周围 120~340ms 寿命的 1~2px 点（离线静态帧）"""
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
    """胎烟：近场 2px 灰斑"""
    for i in range(n):
        seed = ((seed << 7) ^ seed) & 0xFFFF
        seed = (seed ^ (seed >> 9)) & 0xFFFF
        x = cx + seed % 11 - 5
        y = cy + seed % 7
        img.span(x, y, 2, C_SMOKE2 if (i & 1) else C_SMOKE)

def build_sky(img, cloud_off=0, hill_off=0):
    for y in range(HORIZON):
        p = y * (8.0/(HORIZON-1)); i = int(p)
        if i >= 8: i, f = 7, 255
        else: f = int((p-i)*255)
        base = mix(S_SKY[i], S_SKY[i+1], f)
        # v2c：夜色调 + 上下暗角
        dx = y - HORIZON//2
        vig = max(0, min(120, (dx*dx*420)//(HORIZON*HORIZON)))
        base = mix(base, NIGHT, 26)
        base = mix(base, (0, 0, 0), vig)
        img.p[y] = [base]*RW
    for y in range(HORIZON):
        for x in range(RW):
            xx = float(x)
            hf = 9.0 + 6.0*math.sin(xx*0.045) + 4.0*math.sin(xx*0.017+1.3) + 2.0*math.sin(xx*0.110+0.7)
            hn = 5.0 + 4.0*math.sin(xx*0.032+2.2) + 2.5*math.sin(xx*0.009+0.9) + 1.5*math.sin(xx*0.083+2.8)
            dx, dy = x-236, y-44; d2 = dx*dx+dy*dy
            c = img.p[y][x]
            if d2 <= 100: c = P_SUN
            elif d2 <= 484:
                w = (484-d2)*255//(484-100); c = mix(c, P_SUN, w)
            # v2d：两层山丘（远层偏移 1/2，近层全偏移），视差随车/弯移动
            if y >= HILL_TOP:
                if HORIZON - HILL_H_F[(x + hill_off//2) & 511] <= y: c = C_HILL_FAR
                if HORIZON - HILL_H_N[(x + hill_off) & 511] <= y: c = C_HILL_NEAR
            if y >= HORIZON-int(max(3,min(24,hf))): c = C_MTN_FAR
            if y >= HORIZON-int(max(2,min(18,hn))): c = C_MTN_NEAR
            if (x, y) in STARS and y < 40: c = C_STAR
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
                    img.p[y][x] = mix(S_SKY[y*8//(HORIZON-1)] if False else img.p[y][x], C_CLOUD, f)

def row_params(i, curve=None, view_dx=0, car_x=0.0, track_w=1.0):
    t = i / PERS
    dy = max(1.0, i)
    # v2e3：真实针孔——行距离 d = F*eye/dy；路面半宽 = F*half/d
    drow = PROJ_F * EYE_H / dy
    if drow > RC_MAX_M: drow = RC_MAX_M
    hw = PROJ_F * ROAD_HALF_M / drow * track_w
    off_px = PROJ_F * race_curve_off(drow) / drow
    cam_px = PROJ_F * (car_x * ROAD_HALF_M) / drow
    center = 160 + int(off_px) + int(view_dx*(1.0-t)*(1.0-t)) - int(cam_px)
    pos = PLAYER_DIST + drow
    # v2e2：条纹按世界距离（路肩 5m 周期、中线 4m 周期 2m 划）
    dash = (int(pos) % 4) < 2
    tw = int(t*255)
    grass = mix(P_GRASS_FAR, P_GRASS_NEAR, tw)
    road = mix(P_ROAD_FAR, P_ROAD_NEAR, tw)
    sh = P_SHOULDER_W if (int(pos/5.0) & 1) else P_SHOULDER_R
    # v2c：夜色调 + 指数距离雾
    tint = rgb(0x0E0C14)
    grass = mix(grass, tint, 22); road = mix(road, tint, 22); sh = mix(sh, tint, 20)
    if i < 20:
        k = 1.0 - i/20.0
        fw = int(k*k*235)
        grass = mix(grass, P_FOG, fw); road = mix(road, P_FOG, fw); sh = mix(sh, P_FOG, fw)
    return t, hw, center, dash, grass, road, sh

def draw_ground(img, curve, view_dx=0, car_x=0.0, track_w=1.0):
    for i in range(ROAD_BOTTOM-HORIZON):
        y = HORIZON + i
        _, _, _, _, grass, _, _ = row_params(i, curve, view_dx, car_x, track_w)
        img.span(0, y, RW, grass)

def draw_grass_tex(img, curve, car_x=0.0, view_dx=0, off=False, track_w=1.0):
    """v2d 出界体感：草地暗纹 + 近场裸土/土路色（只画路面外侧）"""
    dark = mix(P_GRASS_NEAR, rgb(0x1A2414), 110)
    for i in range(ROAD_BOTTOM-HORIZON):
        y = HORIZON + i
        t, hw, center, dash, grass, road, sh = row_params(i, curve, view_dx, car_x, track_w)
        halfw = int(hw + 0.5)
        step = 5 if i > 30 else 9
        xo = (i * 7 + (int(car_x*30) & 15)) % step
        x = xo
        while x < center - halfw - 6:
            img.px(x, y, dark); x += step
        x = center + halfw + 6 + xo
        while x < RW:
            img.px(x, y, dark); x += step
        if off and i >= 26:
            # 近场两侧裸土（抖动感靠相位偏移）
            span = 6 + (i - 26)
            for sd in (-1, 1):
                x0 = center + sd*int(hw + 4 + (i % 3) * 2) - (span if sd < 0 else 0)
                if x0 < 0 or x0 >= RW: continue
                img.span(x0, y, min(span, RW - x0), C_DIRT)


def draw_road(img, curve, view_dx=0, car_x=0.0, track_w=1.0):
    for i in range(ROAD_BOTTOM-HORIZON):
        y = HORIZON + i
        t, hw, center, dash, _, road, sh = row_params(i, curve, view_dx, car_x, track_w)
        halfw = int(hw+0.5)
        img.span(center-halfw-4, y, 4, sh)
        img.span(center+halfw+1, y, 4, sh)
        img.span(center-halfw, y, 2, C_LINE)
        img.span(center+halfw-1, y, 2, C_LINE)
        img.span(center-halfw+2, y, max(0, 2*halfw-3), road)
        if dash: img.span(center-1, y, 3, C_LINE)

def obj_geom(player_dist, o):
    typ, side0, spacing, init_dist = o
    k = math.ceil((0.4 - init_dist + player_dist) / spacing)
    rel = init_dist - player_dist + k*spacing
    side = side0
    if typ != 'seam':
        side = side0 ^ (k & 1)
    return rel, side

def draw_objects(img, curve, player_dist, want_seam, view_dx=0, car_x=0.0, track_w=1.0):
    for o in OBJS:
        if (o[0] == 'seam') != want_seam: continue
        rel, side = obj_geom(player_dist, o)
        if rel < 4.4 or rel > 120.0: continue
        # v2e3：针孔投影，尺寸按真实米数
        yb = HORIZON + int(PROJ_F * EYE_H / rel + 0.5)
        yb = max(HORIZON, min(ROAD_BOTTOM-1, yb))
        t = (yb - HORIZON) / PERS
        hw = PROJ_F * ROAD_HALF_M / rel * track_w
        off_px = PROJ_F * race_curve_off(rel) / rel
        center = 160 + int(off_px) + int(view_dx*(1.0-t)*(1.0-t)) - int(car_x*hw)
        sgn = 1 if side else -1
        typ = o[0]
        if typ == 'pole':
            xb = center + sgn*int(hw + PROJ_F*0.6/rel)
            h = max(4, int(PROJ_F*7.5/rel + 0.5))
            top = max(yb-h, DYN_TOP)
            w = max(1, int(PROJ_F*0.22/rel + 0.5))
            img.rect(xb, top, w, yb-top+1, C_POLE)
            arm_w = max(2, int(PROJ_F*1.2/rel + 0.5))
            img.span(xb-arm_w//2, top+max(2, int(PROJ_F*0.9/rel)), arm_w, C_POLE_ARM)
        elif typ == 'post':
            xb = center + sgn*int(hw + PROJ_F*0.35/rel)
            h = max(2, int(PROJ_F*0.9/rel + 0.5))
            w = max(1, int(PROJ_F*0.12/rel + 0.5))
            img.rect(xb, yb-h, w, h+1, C_POST)
            rh = max(2, min(4, int(PROJ_F*0.10/rel + 2)))
            img.rect(xb, yb-h, w, min(rh, h), C_POST_RED)
        elif typ == 'bush':
            xb = center + sgn*int(hw*1.06)
            h = max(2, int(PROJ_F*1.2/rel + 0.5))
            w = max(2, int(PROJ_F*1.7/rel + 0.5))
            for k in range(h):
                yy = yb-h+1+k
                ww = w - (k % 3)*(w//4)
                img.span(xb-ww//2, yy, max(1,ww), C_BUSH)
        elif typ == 'guard':
            h = max(2, int(PROJ_F*0.75/rel + 0.5))
            w = int(PROJ_F*7.0/rel + 4.0)
            if side: gx0 = center + int(hw*1.02); gx1 = gx0 + w
            else:    gx1 = center - int(hw*1.02); gx0 = gx1 - w
            rh = max(1, int(PROJ_F*0.15/rel + 0.5))
            for k in range(rh): img.span(gx0, yb-h+k, gx1-gx0, C_GUARD)
            posth = h + 4
            img.rect(gx0+1, yb-posth, 2, posth-h+1, C_GUARD)
            img.rect(gx1-3, yb-posth, 2, posth-h+1, C_GUARD)
        else:  # seam
            i = max(0, min(ROAD_BOTTOM-HORIZON-1, yb-HORIZON))
            halfw = int(row_params(i, curve, view_dx, car_x, track_w)[1] + 0.5)
            th = max(1, int(PROJ_F*0.10/rel + 0.5))
            x0, x1 = center-halfw+2, center+halfw-2
            for k in range(th):
                if yb-k < HORIZON: break
                img.span(x0, yb-k, x1-x0, C_SEAM)

def draw_speed_lines(img, player_dist, speed_kmh, gear=6):
    # v2e：只有高档位高速才出速度线
    if gear < 5 or speed_kmh < 140.0: return
    n = 8 if speed_kmh > 180.0 else 4
    for i in range(n):
        ph = player_dist*6.0 + i*11.7
        y = 88 + int(math.fmod(ph*3.1, 30.0))
        ln = 10 + int(math.fmod(ph*5.3, 12.0)) + (6 if speed_kmh > 180.0 else 0)
        if (i & 1) == 0:
            x = 2 + int(math.fmod(ph*7.0, 30.0))
        else:
            x = RW - 2 - int(math.fmod(ph*7.0, 30.0)) - ln
        img.span(x, y, ln, C_SPEEDLINE)

def draw_cars(img, curve, cars, view_dx=0, car_x=0.0, track_w=1.0):
    """cars 元素可为相对距离 float，或 dict {dist,lane,kind}（v2e 自然车流）"""
    for idx, car in enumerate(cars):
        if isinstance(car, dict):
            d = car.get('dist', 10.0)
            lane = car.get('lane', LANES[idx % 3])
            kind = car.get('kind', 0)
        else:
            d, lane, kind = car, LANES[idx % 3], 0
        d = max(0.6, d)
        if d > 100.0: continue         # v2e2：可见距离 100m（配合雾色混入，避免凭空出现）
        if d < V2E5_NEAR_CULL: continue  # v2e5：贴脸不画
        # v2e3：真实针孔——车高 1.5m/卡车 2.6m，车宽 1.8m/卡车 2.5m
        yc = HORIZON + PROJ_F * EYE_H / d
        t = max(0.0, min(1.0, (yc-HORIZON)/PERS))
        hw = PROJ_F * ROAD_HALF_M / d * track_w
        off_px = PROJ_F * race_curve_off(d) / d
        w = min(V2E5_MAX_W, PROJ_F * (2.5 if kind == 1 else 1.8) / d)   # v2e5 上限
        xc = 160.0 + off_px + lane*hw + int(view_dx*(1.0-t)*(1.0-t)) - car_x*hw
        x0, x1 = int(xc-w*0.5), int(xc+w*0.5)
        h = max(3, min(int(V2E5_MAX_H), int(PROJ_F * (2.60 if kind == 1 else 1.50) / d)))
        ybot = int(yc)
        if ybot > ROAD_BOTTOM - 1:
            ybot = ROAD_BOTTOM - 1
        ytop = max(HORIZON, ybot-h)
        if x1 < x0 or (x1-x0+1) < 4: continue
        wh = h//3 if h >= 6 else 2
        # v2e2：距离雾；v2e5：<5.5m 与路面色淡出
        fade = int(max(0.0, min(235.0, (d-40.0)*3.6)))
        nf = int(max(0.0, min(200.0, (V2E5_FADE_M-d)*120.0)))
        road_c = (0x33, 0x33, 0x3B)  # asphalt
        c_shad = mix(mix(C_CAR_SHAD, P_FOG, fade), road_c, nf)
        c_win = mix(mix(C_CAR_WIN, P_FOG, fade), road_c, nf)
        c_body = mix(mix(C_CAR_BODY, P_FOG, fade), road_c, nf)
        c_tail = mix(mix(C_TAIL, P_FOG, fade), road_c, nf//2)
        if d < V2E5_LOD_NEAR: c_tail = C_TAIL
        for y in range(max(HORIZON,ytop), min(ROAD_BOTTOM, ybot+1)):
            for x in range(max(0,x0), min(RW,x1+1)):
                c = c_shad if y == ybot else (c_win if y <= ytop+wh else c_body)
                img.p[y][x] = c
        # v2e5：<8m 车顶高光 + 保险杠
        if d < V2E5_LOD_NEAR and h >= 14 and (x1-x0) >= 15:
            hi = mix(C_CAR_WIN, (255, 255, 255), 70)
            bmp = mix((0x0C, 0x0D, 0x10), (0x55, 0x5B, 0x66), 60)
            for x in range(max(0,x0+1), min(RW,x1)):
                img.p[ytop][x] = hi
            yy = ybot-1
            if yy > ytop:
                for x in range(max(0,x0), min(RW,x1+1)):
                    img.p[yy][x] = bmp
        ty0 = max(ytop+wh+1, ybot-3); ty1 = max(ty0, ybot-2)
        tlw = 3 if (x1-x0+1) >= 12 else 2
        xl, xr = x0+1, x1-tlw
        if xr <= xl+1: xl, xr, tlw = x0, x1-1, 2
        for y in range(ty0, ty1+1):
            if y < HORIZON or y >= ROAD_BOTTOM: continue
            for x in range(xl, xl+tlw):
                if 0 <= x < RW: img.p[y][x] = c_tail
            for x in range(xr, xr+tlw):
                if 0 <= x < RW: img.p[y][x] = c_tail
        if kind == 1:   # 卡车双联尾灯（C 侧 v2e 同款）
            ty0 = max(ytop+1, ybot-7); ty1 = max(ty0, ybot-6)
            tlw = 3 if (x1-x0+1) >= 14 else 2
            xl2, xr2 = x0+2, x1-tlw-1
            for y in range(ty0, ty1+1):
                if y < HORIZON or y >= ROAD_BOTTOM: continue
                for x in range(xl2, xl2+tlw):
                    if 0 <= x < RW: img.p[y][x] = c_tail
                for x in range(xr2, xr2+tlw):
                    if 0 <= x < RW: img.p[y][x] = c_tail

def rr_inside(x, y, x0, y0, x1, y1, r):
    if x < x0 or x > x1 or y < y0 or y > y1: return False
    if x0+r <= x <= x1-r or y0+r <= y <= y1-r: return True
    dx = (x0+r)-x if x < x0+r else x-(x1-r)
    dy = (y0+r)-y if y < y0+r else y-(y1-r)
    return dx*dx+dy*dy <= r*r

def draw_cockpit(img):
    img.rect(0, 0, RW, 7, C_ROOF)
    img.rect(0, 7, RW, 1, C_ROOF_EDGE)
    for y in range(ROAD_BOTTOM):
        e = 26 - (13*y)//ROAD_BOTTOM
        img.span(0, y, e, C_APILLAR); img.px(e, y, C_APILLAR_H)
        img.span(RW-e, y, e, C_APILLAR); img.px(RW-1-e, y, C_APILLAR_H)
    img.rect(138, 2, 45, 9, C_MIRROR_O)
    img.rect(141, 3, 39, 7, C_MIRROR_G)
    for (x,y) in ((138,2),(182,2),(138,10),(182,10)): img.px(x,y,C_ROOF)
    img.rect(0, ROAD_BOTTOM, RW, RH-ROAD_BOTTOM, C_DASHBOARD)
    img.rect(0, ROAD_BOTTOM, RW, 1, C_DASH_TOP1)
    img.rect(0, ROAD_BOTTOM+3, RW, 1, C_DASH_TOP2)
    for y in range(122, 171):
        for x in range(28, 293):
            if not rr_inside(x, y, 28, 122, 292, 170, 10): continue
            c = C_PANEL if rr_inside(x, y, 30, 124, 290, 168, 8) else C_GLASS_F
            img.px(x, y, c)

class Clip:
    def __init__(self, img, x0=30, x1=291, y0=124, y1=168):
        self.img, self.x0, self.x1, self.y0, self.y1 = img, x0, x1, y0, y1
    def span(self, x, y, w, c):
        if y < self.y0 or y > self.y1: return
        x1 = x + w
        if x < self.x0: w -= (self.x0-x); x = self.x0
        if x1 > self.x1: x1 = self.x1
        if x1 > x: self.img.span(x, y, x1-x, c)
    def rect(self, x, y, w, h, c):
        for j in range(y, y+h): self.span(x, j, w, c)
    def digit(self, x, ytop, scale, d, c):
        for fr in range(7):
            bits = FONT[d][fr]
            for sc in range(scale):
                for bc in range(5):
                    if bits & (1 << (4-bc)):
                        self.span(x+bc*scale, ytop+fr*scale+sc, scale, c)
    def digits3(self, x, ytop, scale, v, c, lead_blank):
        d0, d1, d2 = (v//100)%10, (v//10)%10, v%10
        adv = 6*scale
        if not lead_blank or d0: self.digit(x, ytop, scale, d0, c)
        if not lead_blank or d0 or d1: self.digit(x+adv, ytop, scale, d1, c)
        self.digit(x+2*adv, ytop, scale, d2, c)
    def small(self, x, y, text, c):
        for ch in text:
            bits = FONT3.get(ch, FONT3[' '])
            for fr in range(5):
                for bc in range(3):
                    if bits[fr] & (4 >> bc): self.span(x+bc, y+fr, 1, c)
            x += 4

def cluster_static(img):
    ck = Clip(img)
    cx, cy = 86, 144
    for a in range(0, 360):
        is_white = (a >= 237) or (a <= 120)
        is_red = 177 <= a <= 210
        if not (is_white or is_red): continue
        rad = math.radians(a)
        col = C_TACH_WHITE if is_white else C_TACH_RED
        for rr in (21, 22):
            ck.span(cx+int(rr*math.sin(rad)), cy-int(rr*math.cos(rad)), 2, col)
    for i in range(13):
        a = math.radians(237+20*i); sx, sy = math.sin(a), -math.cos(a)
        col = C_TICK_RED if i >= 9 else C_TICK_DIM
        for rr in range(14, 21):
            ck.span(cx+int(rr*sx), cy+int(rr*sy), 1, col)
    ck.digit(cx-8, cy-10, 2, 7, C_TACH_WHITE)
    ck.small(cx-6, cy+4, "RPM", C_LABEL)
    ck.small(124, 150, "km/h", C_LABEL)
    ck.small(248, 150, "GEAR", C_LABEL)

def cluster_dynamic(img, speed, rpm, gear):
    ck = Clip(img)
    ck2 = Clip(img, y0=119)
    for i in range(6):
        col = C_LED_OFF
        if rpm >= SHIFT_LED_RPM[i]: col = C_LED_GREEN if i < 2 else (C_LED_AMBER if i < 4 else C_LED_RED)
        ck.rect(186+i*9, 124, 4, 3, col)
    cx, cy = 86, 144
    a = math.radians(237 + 240*rpm/7000.0); sx, sy = math.sin(a), -math.cos(a)
    for rr in range(5, 16):
        ck.span(cx+int(rr*sx), cy+int(rr*sy), 1, C_TACH_WHITE)
    ck.rect(cx-1, cy-1, 3, 3, C_TACH_RING)
    ck.digits3(120, 124, 3, speed, C_TACH_WHITE, True)
    ck2.digit(250, 119, 3, gear, C_TACH_WHITE)

def draw_wheel(img):
    cx, cy = 160, 315
    r_in2, r_hi2, r_out2 = 153*153, 166*166, 169*169
    for y in range(146, 172):
        dy = cy - y; dy2 = dy*dy
        for x in range(60, 261):
            dx = x - cx; d2 = dx*dx + dy2
            if d2 < r_in2 or d2 > r_out2: continue
            img.px(x, y, C_WHEEL_HI if d2 >= r_hi2 else C_WHEEL)
    img.rect(154, 155, 13, 21, C_WHEEL)
    img.rect(154, 155, 2, 21, C_WHEEL_HI)

def save_png(img, path, scale=3):
    sh = len(img.p); sw = len(img.p[0])
    W, H = sw*scale, sh*scale
    raw = bytearray()
    for y in range(sh):
        line = bytearray()
        for x in range(sw):
            line += bytes(img.p[y][x]) * scale
        for _ in range(scale):
            raw.append(0); raw += line
    def chunk(tag, data):
        return struct.pack('>I', len(data)) + tag + data + struct.pack('>I', zlib.crc32(tag+data) & 0xFFFFFFFF)
    png = b'\x89PNG\r\n\x1a\n'
    png += chunk(b'IHDR', struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0))
    png += chunk(b'IDAT', zlib.compress(bytes(raw), 9))
    png += chunk(b'IEND', b'')
    with open(path, 'wb') as f: f.write(png)
    print('wrote %s %dx%d' % (path, W, H))

def fmt_time(ms):
    m = int(ms // 60000); sec = (ms % 60000) / 1000.0
    return '%d:%04.1f' % (m, sec)

def draw_race_hud(img, lap, pos, lap_ms, best_ms, lap_dist, pos_flash=False):
    draw_text5(img, 4, 66, 'LAP ', C_TACH_WHITE)
    draw_text5(img, 4 + 5*6, 66, '%d/%d' % (lap, 3), C_TACH_WHITE)
    draw_text5(img, 250, 66, 'POS ', C_TACH_WHITE)
    draw_text5(img, 250 + 4*6, 66, '%d/4' % pos, C_LED_AMBER if pos_flash else C_TACH_WHITE)
    draw_text5(img, 4, 74, 'T ', C_TACH_WHITE)
    draw_text5(img, 4 + 2*6, 74, fmt_time(lap_ms), C_TACH_WHITE)
    if best_ms:
        draw_text5(img, 224, 74, 'BEST ', C_TACH_WHITE)
        draw_text5(img, 224 + 5*6, 74, fmt_time(best_ms), C_LED_AMBER)
    d = int(lap_dist + 0.5)
    draw_text5(img, 4, 82, 'D %03dM' % min(999, d), C_TACH_WHITE)

def draw_panel(img, x, y, w, h, col=None):
    img.rect(x, y, w, h, col or C_VEIL)

def draw_text_shadow(img, x, y, txt, col, scale=1):
    draw_text5(img, x+1, y+1, txt, C_CAR_SHAD, scale)
    draw_text5(img, x, y, txt, col, scale)

def draw_arrow(img, cx, ytop, up, col):
    # v2e4：4 行高三角箭头（上/下）
    for r in range(4):
        w = (1 + 2*r) if up else (7 - 2*r)
        img.span(cx - (w-1)//2, ytop + r, w, col)

def draw_state_overlay(img, state, off, blink, lap, pos, lap_ms, best_ms,
                       total_ms, lap_dist, cd_step, go,
                       banner_kind=0, banner_pos=0, lap_times=(), banner_el=999999):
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
        flash = bool(banner_kind) and ((banner_el // 120) % 2 == 0)
        draw_race_hud(img, lap, pos, lap_ms, best_ms, lap_dist, flash)
        if off and blink:
            draw_text_shadow(img, 100, 74, 'OFF TRACK', C_LED_RED, 2)
        if banner_kind:
            IN_MS, HOLD_MS, OUT_MS = 150, 900, 200
            el = banner_el
            if el < IN_MS:
                dx = int((IN_MS - el) * 64 / IN_MS)
            elif el >= IN_MS + HOLD_MS:
                dx = int((el - IN_MS - HOLD_MS) * 64 / OUT_MS)
            else:
                dx = 0
            if dx < 64:
                bc = C_LED_GREEN if banner_kind == 1 else C_LED_RED
                bx = 246 + dx
                draw_panel(img, bx, 86, 62, 12)
                draw_arrow(img, bx + 6, 88, banner_kind == 1, bc)
                draw_text5(img, bx + 12, 88, 'P%d' % banner_pos, bc)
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
            draw_text5(img, 200, 110, 'PRESS KEY', C_LED_RED)

def frame(player_dist, speed_ms, cars, hud=True, view_dx=0, off=False,
          dust_seed=0xACE1, blink=True, state='RACE', lap=1, pos=1,
          lap_ms=0, best_ms=0, total_ms=0.0, lap_dist=0.0, cd_step=0, go=False,
          cloud_off=0, banner_kind=0, banner_pos=0, lap_times=(), banner_el=999999,
          sparks=None, smoke=None, car_x=0.0, hill_off=0,
          curve=None, track_w=1.0):
    # v2e：可显式指定弯道曲率/路宽（弯道预览帧）；默认沿用确定性缓变
    if curve is None:
        curve = 0.60*math.sin(player_dist*0.012) + 0.30*math.sin(player_dist*0.0047+1.9)
    prep_curve(player_dist)
    kmh = min(999.0, speed_ms*3.6)
    gear = 1
    while gear < 6 and kmh > GEAR_TOP[gear-1]: gear += 1
    lo = 0.0 if gear == 1 else GEAR_TOP[gear-2]; hi = GEAR_TOP[gear-1]
    r = max(0.0, min(1.0, (kmh-lo)/(hi-lo)))
    rpm = min(7000, int(900 + 5200*r + (150 if speed_ms > 0.1 else 0)))
    img = Img()
    build_sky(img, cloud_off, hill_off)
    draw_ground(img, curve, view_dx, car_x, track_w)
    draw_objects(img, curve, player_dist, False, view_dx, car_x, track_w)  # 杆/柱/灌木/护栏（路面之前）
    draw_road(img, curve, view_dx, car_x, track_w)                         # 路面在物体之上
    draw_objects(img, curve, player_dist, True, view_dx, car_x, track_w)   # 路面横纹（路面之上）
    draw_grass_tex(img, curve, car_x, view_dx, off, track_w)
    draw_speed_lines(img, player_dist, kmh, gear)
    draw_cars(img, curve, cars, view_dx, car_x, track_w)
    if sparks:  draw_sparks(img, *sparks)
    if smoke:   draw_smoke(img, *smoke)
    # 与 C 侧顺序一致：A 柱/座舱先画，尘土与状态叠加层在其上
    draw_cockpit(img)
    cluster_static(img)
    draw_wheel(img)
    if off:
        draw_dust(img, dust_seed, 30)
        if blink:
            # v2d：屏幕左右红色边缘警示（出界体感）
            for yy in range(HORIZON, ROAD_BOTTOM):
                img.span(0, yy, 3, C_LED_RED)
                img.span(RW-3, yy, 3, C_LED_RED)
    draw_state_overlay(img, state, off, blink, lap, pos, lap_ms, best_ms,
                       total_ms, lap_dist, cd_step, go,
                       banner_kind, banner_pos, lap_times, banner_el)
    if hud: cluster_dynamic(img, int(kmh+0.5), rpm, gear)
    return img

def render(player_dist, speed_ms, cars, out_png, scale=2, hud=True,
           view_dx=0, off=False, dust_seed=0xACE1, blink=True, state='RACE',
           lap=1, pos=1, lap_ms=0, best_ms=0, total_ms=0.0, lap_dist=0.0,
           cd_step=0, go=False, cloud_off=0, banner_kind=0, banner_pos=0,
           lap_times=(), banner_el=999999, sparks=None, smoke=None, car_x=0.0, hill_off=0,
           curve=None, track_w=1.0):
    save_png(frame(player_dist, speed_ms, cars, hud, view_dx, off, dust_seed,
                   blink, state, lap, pos, lap_ms, best_ms, total_ms, lap_dist,
                   cd_step, go, cloud_off, banner_kind, banner_pos, lap_times, banner_el,
                   sparks, smoke, car_x, hill_off, curve, track_w), out_png, scale)

if __name__ == '__main__':
    out = r'E:\6_harness\car-edc\f4-preview\race_preview'
    # ==== v2e：AI 自然化预览 3 帧（远/中/近 + 变道中 + 卡车） ====
    ai_a = [{'dist': 92.0, 'lane': 0.06, 'kind': 0}, {'dist': 30.0, 'lane': -0.58, 'kind': 0}, {'dist': 55.0, 'lane': 0.58, 'kind': 1}]
    ai_b = [{'dist': 46.0, 'lane': 0.06, 'kind': 0}, {'dist': 18.0, 'lane': -0.58, 'kind': 0}, {'dist': 30.0, 'lane': 0.58, 'kind': 1}]
    ai_c = [{'dist': 7.5, 'lane': 0.55, 'kind': 1}, {'dist': 11.0, 'lane': -0.58, 'kind': 0}, {'dist': 16.0, 'lane': 0.06, 'kind': 0}]
    render(200.0, 40.0, ai_a, out + '_ai_1.png', scale=2, track_w=1.02, hill_off=54, cloud_off=96)
    render(200.0, 40.0, ai_b, out + '_ai_2.png', scale=2, track_w=1.02, hill_off=60, cloud_off=96)
    render(200.0, 40.0, ai_c, out + '_ai_3.png', scale=2, track_w=1.02, hill_off=66, cloud_off=96)

    # ==== v2e：弯道预览 2 帧（左弯宽路 / 右弯窄路） ====
    dl = pick_curve_dist(+1, 0.5, 70)
    dr = pick_curve_dist(-1, 0.5, 70)
    render(dl, 42.0, [{'dist': 12.0, 'lane': 0.06, 'kind': 0}, {'dist': 30.0, 'lane': -0.55, 'kind': 1}, {'dist': 58.0, 'lane': 0.45, 'kind': 0}],
           out + '_curve_left.png', scale=2, track_w=1.05, hill_off=84, cloud_off=140)
    render(dr, 42.0, [{'dist': 16.0, 'lane': -0.20, 'kind': 0}, {'dist': 35.0, 'lane': 0.52, 'kind': 0}, {'dist': 60.0, 'lane': -0.45, 'kind': 1}],
           out + '_curve_right.png', scale=2, track_w=0.93, hill_off=90, cloud_off=140)

    # 标题帧（无路边物体；HUD 0/1/900）
    render(0.0, 0.0, [1.6, 2.6, 4.2], out + '_title.png', scale=3)
    # 行驶帧 A / B：世界位置 D=120.0 / 121.5（差 1.5m），证明参照物视差
    a2 = frame(120.0, 44.4, [10.0, 16.0, 24.0], car_x=0.0, hill_off=48)
    b2 = frame(121.5, 44.4, [10.0, 16.0, 24.0], car_x=0.0, hill_off=54)
    save_png(a2, out + '_drive.png', 2)
    save_png(a2, out + '_drive_1x.png', 1)
    save_png(b2, out + '_drive_b.png', 2)
    save_png(b2, out + '_drive_b_1x.png', 1)
    # 路边区域差分（y=38..117，排除座舱/仪表台）
    diff = 0
    for y in range(16, 118):
        for x in range(RW):
            if a2.p[y][x] != b2.p[y][x]: diff += 1
    diff38 = 0
    for y in range(38, 118):
        for x in range(RW):
            if a2.p[y][x] != b2.p[y][x]: diff38 += 1
    print('roadside diff px (y16..117):', diff)
    print('roadside diff px (y38..117):', diff38)
    # 右侧近场 1:1 放大图（源 x=200..320, y=55..120）
    zoom = Img()
    zoom.p = [[a2.p[y][x] for x in range(200, 320)] for y in range(55, 120)]
    save_png(zoom, out + '_drive_zoom_right.png', 6)
    if diff <= 2000:
        print('WARN: diff <= 2000')

    # ---- v2a：出界帧（草地 + 尘土 + OFF TRACK HUD；世界抖动 2px）----
    render(120.0, 28.0, [2.4, 4.2, 6.8], out + '_offtrack.png', scale=2,
           view_dx=2, off=True, dust_seed=0x1BAD, car_x=1.12, hill_off=96)
    render(120.0, 28.0, [2.4, 4.2, 6.8], out + '_offtrack_1x.png', scale=1,
           view_dx=2, off=True, dust_seed=0x1BAD, car_x=1.12, hill_off=96)
    # v2d：山丘视差两帧（左/右打方向时山丘反向移动）
    render(120.0, 44.4, [2.4, 4.2, 6.8], out + '_hills_a.png', scale=2,
           car_x=-0.85, hill_off=18, cloud_off=120)
    render(120.0, 44.4, [2.4, 4.2, 6.8], out + '_hills_b.png', scale=2,
           car_x=0.85, hill_off=120, cloud_off=120)

    # ---- v2a：碰撞帧（AI 车贴近 + 屏幕抖动；HUD 减速后）----
    render(120.0, 30.0, [0.85, 3.2, 6.0], out + '_hit.png', scale=2, view_dx=4)

    # ---- v2a：1Hz 日志样例（离线推演，与 C 侧字段/阈值一致）----
    # 事件脚本：t=0.5s 撞 AI 车；t=1.0~3.4s 出界（2s 后触发 offpen）；t=4.5s 撞护栏
    lines = []
    t, dt = 0.0, 1.0/33.0
    spd = 44.4
    hit_n = wall_n = off_n = 0
    hit_last = -10.0
    off_start = None
    off_pen = False
    next_sec = 1
    while t < 5.2:
        t += dt
        if (t >= 0.5) and (t - hit_last) > 0.6 and hit_n == 0:
            hit_last = t
            hit_n += 1
            spd *= 0.68
            lines.append('[RACE] hit car=1 gap=115 lane=6 spd=%u' % int(spd*3.6+0.5))
        if 1.0 <= t < 3.4:
            if off_start is None:
                off_start = t
                off_n += 1
            spd -= 4.5*dt
            if spd > 30.0: spd -= 8.0*dt
            if spd < 0: spd = 0.0
            if (t - off_start) > 2.0 and not off_pen:
                off_pen = True
                spd *= 0.85
                lines.append('[RACE] offpen t=2000ms spd=%u' % int(spd*3.6+0.5))
        elif off_start is not None and t >= 3.4:
            off_start, off_pen = None, False
        if (t >= 4.5) and wall_n == 0:
            wall_n += 1
            spd *= 0.72
            lines.append('[RACE] wall side=1 spd=%u' % int(spd*3.6+0.5))
        if t >= next_sec:
            kmh = int(spd*3.6 + 0.5)
            gear = 1
            for k in range(6):
                if kmh > (30, 60, 95, 135, 175, 999)[k]: gear = k + 2
            if gear > 6: gear = 6
            lines.append('[RACE] fps=31 min=28 draw_us=7200 spi_us=15000 wait_us=9700 '
                         'bands=18 px=24100 spi_err=0 dma=1 presc=2 spd=%u gear=%u thr=0 brk=0 '
                         'enc=0 steer=0 auto=1 col=%d off=%d lap=0 cp=0 state=2'
                         % (kmh, gear, hit_n, off_n))
            next_sec += 1
    with open(r'E:\\6_harness\\car-edc\\f4-preview\\serial_log_v2a_sample.txt',
              'w', encoding='utf-8', newline='') as f:
        f.write('\r\n'.join(lines) + '\r\n')
    print('wrote serial_log_v2a_sample.txt (%d lines)' % len(lines))

    # ==== v2b：MENU / COUNTDOWN(2) / FINISH 状态帧 ====
    render(120.0, 0.0, [2.4, 4.2, 6.8], out + '_menu.png', scale=2, state='MENU')
    render(120.0, 0.0, [2.4, 4.2, 6.8], out + '_countdown.png', scale=2,
           state='COUNTDOWN', cd_step=1, hud=False)
    render(120.0, 0.0, [2.4, 4.2, 6.8], out + '_finish.png', scale=2,
           state='FINISH', lap=3, pos=2, total_ms=542400.0, best_ms=168500.0,
           hud=False)
    render(120.0, 44.4, [2.4, 4.2, 6.8], out + '_race_hud.png', scale=2,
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
           state='FINISH', lap=3, pos=2, total_ms=542400.0, best_ms=168500.0,
           lap_times=(168500.0, 186400.0, 187400.0), hud=False)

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
    with open(r'E:\6_harness\car-edc\f4-preview\serial_log_v2b_sample.txt',
              'w', encoding='utf-8', newline='') as f:
        f.write('\r\n'.join(v2b) + '\r\n')
    print('wrote serial_log_v2b_sample.txt (%d lines)' % len(v2b))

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
    with open(r'E:\6_harness\car-edc\f4-preview\serial_log_v2c_sample.txt',
              'w', encoding='utf-8', newline='') as f:
        f.write('\r\n'.join(v2c) + '\r\n')
    print('wrote serial_log_v2c_sample.txt (%d lines)' % len(v2c))

    # ==== v2d：日志样例（keymap=DEV、DEV 按键映射：thr=PC13 brk=PB0）====
    v2d = [x.replace('demo init spi=24M presc=2 frame_ms=30 auto=1',
                     'demo init spi=24M presc=2 frame_ms=30 auto=1 keymap=DEV')
              .replace('thr=1 brk=0', 'thr=1 brk=0') for x in v2c]
    v2d.append('[RACE] keymap=DEV thr=PC13 brk=PB0 steer=ENCA/B mode=PA8')
    with open(r'E:\6_harness\car-edc\f4-preview\serial_log_v2d_sample.txt',
              'w', encoding='utf-8', newline='') as f:
        f.write('\r\n'.join(v2d) + '\r\n')
    print('wrote serial_log_v2d_sample.txt (%d lines)' % len(v2d))
