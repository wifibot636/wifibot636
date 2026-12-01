# -*- coding: utf-8 -*-
"""v2e5：AI 近场大车块 clamp + LOD + 近剔除 + <5.5m 淡出"""
import io

P = r'E:\6_harness\car-edc\f4_vcp_dash\Src\race_demo.c'
s = io.open(P, encoding='utf-8', newline='').read()
orig_len = len(s)
steps = []


def rep(old, new, tag):
    global s
    cnt = s.count(old)
    assert cnt == 1, '[%s] count=%d' % (tag, cnt)
    s = s.replace(old, new)
    steps.append(tag)


# 1) 新宏
rep('#define RACE_OBJ_NEAR_M        4.4f       /* 物件近裁剪 m */',
    '#define RACE_OBJ_NEAR_M        4.4f       /* 物件近裁剪 m */\n'
    '/* v2e5：AI 近场尺寸上限 / LOD / 近剔除 / 淡出 */\n'
    '#define RACE_CAR_MAX_W_PX      112.0f     /* 屏幕车宽上限（约 1/3 屏宽） */\n'
    '#define RACE_CAR_MAX_H_PX      52.0f      /* 屏幕车高上限 */\n'
    '#define RACE_AI_NEAR_CULL_M    3.2f       /* <3.2m 直接不画（防贴脸占屏） */\n'
    '#define RACE_CAR_FADE_M        5.5f       /* <5.5m 开始与路面淡出 */\n'
    '#define RACE_CAR_LOD_NEAR_M    8.0f       /* <8m 加细节 */\n'
    '#define RACE_CAR_LOD_FAR_M     25.0f      /* >25m 保持简化块 */',
    'macros')

# 2) 投影近剔除
rep('''            if (d > RACE_AI_CULL_M) {
                s_car_x0[i] = s_car_x1[i] = -2;
                s_car_ytop[i] = s_car_ybot[i] = (int16_t)HORIZON;
                continue;
            }
            if (d < 0.60f) d = 0.60f;''',
    '''            if ((d > RACE_AI_CULL_M) || (d < RACE_AI_NEAR_CULL_M)) {
                s_car_x0[i] = s_car_x1[i] = -2;
                s_car_ytop[i] = s_car_ybot[i] = (int16_t)HORIZON;
                continue;
            }
            if (d < 0.60f) d = 0.60f;''',
    'proj-near-cull')

# 3) 投影尺寸 clamp（车宽/车高/车顶车底）
rep('''            w = RACE_PROJ_F * ((s_cars[i].kind == RACE_AI_KIND_TRUCK) ?
                               RACE_CAR_W_TRUCK_M : RACE_CAR_W_SEDAN_M) / d;
            xc = 160.0f + offpx + s_cars[i].lane * hw +
                 ((float)s_view_dx * (1.0f - t) * (1.0f - t)) - cam;
            x0 = (int)(xc - w * 0.5f);
            x1 = (int)(xc + w * 0.5f);
            ybot = (int)yc;
            h = (int)(RACE_PROJ_F * ((s_cars[i].kind == RACE_AI_KIND_TRUCK) ?
                                     RACE_CAR_H_TRUCK_M : RACE_CAR_H_SEDAN_M) / d);
            if (h < 3) h = 3;
            ytop = ybot - h;
            if (ybot > ROAD_BOTTOM - 1) ybot = ROAD_BOTTOM - 1;
            if (ytop < HORIZON) ytop = HORIZON;''',
    '''            w = RACE_PROJ_F * ((s_cars[i].kind == RACE_AI_KIND_TRUCK) ?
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
            if (ytop < HORIZON) ytop = HORIZON;''',
    'proj-clamp')

# 4) overlay：淡出 + 近场细节 + 保底剔除
rep('''        if ((x1 < x0) || (h < 3) || (w < 4)) continue;
''',
    '''        if ((x1 < x0) || (h < 3) || (w < 4)) continue;
        if (s_cars[i].dist < RACE_AI_NEAR_CULL_M) continue;   /* v2e5 */
''',
    'overlay-cull')

rep('''        {
            int fade = (int)((s_cars[i].dist - 40.0f) * 3.6f);
            if (fade < 0) fade = 0;
            if (fade > 235) fade = 235;
            c_body = CSW16(mix565(P_CAR_BODY, P_FOG, (uint16_t)fade));
            c_win  = CSW16(mix565(P_CAR_WIN, P_FOG, (uint16_t)fade));
            c_shad = CSW16(mix565(RGB565(0x0C0D10), P_FOG, (uint16_t)(fade / 2)));
            c_tail = CSW16(mix565(P_TAIL, P_FOG, (uint16_t)(fade / 3)));
            c_blink = CSW16(mix565(RGB565(0xE0A030), P_FOG, (uint16_t)fade));
        }
''',
    '''        {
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
''',
    'overlay-fade')

# 5) overlay：近场加保险杠 + 车顶高光（1~2 个细节）
rep('''        /* 2 颗红尾灯：底部往上 2 行，左右各 1 颗 */''',
    '''        /* v2e5：<8m 加车顶高光与保险杠，避免纯色块 */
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

        /* 2 颗红尾灯：底部往上 2 行，左右各 1 颗 */''',
    'overlay-detail')

io.open(P, 'w', encoding='utf-8', newline='').write(s)
print('v2e5 C patch ok: steps=%d, %d -> %d bytes' % (len(steps), orig_len, len(s)))
