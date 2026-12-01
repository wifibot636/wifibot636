# -*- coding: utf-8 -*-
"""car-edc-hw-v1 v0.3 PCB draft: DXF board outline (R12) + layout CSV + preview PNG.
Board 55 x 35 mm, 2-layer, corners R3, 4x D2.2 mounting holes inset 4mm.
Bottom(first) side: controls row + LCD header + right-edge encoder/USB-C/switch + LEDs.
Back side: power/MCU/audio in left 12mm strip, battery 903040 occupies x13..53 / y3..33 on back.
"""
import os, math

OUT = r'E:\6_harness\car-edc\hw\car-edc-hw-v1\exports'
W, H, R = 55.0, 35.0, 3.0


def dxf_header():
    return ["0", "SECTION", "2", "HEADER", "9", "$ACADVER", "1", "AC1009", "0", "ENDSEC",
            "0", "SECTION", "2", "TABLES", "0", "TABLE", "2", "LAYER", "70", "2",
            "0", "LAYER", "2", "OUTLINE", "70", "0", "62", "1", "6", "CONTINUOUS",
            "0", "LAYER", "2", "HOLES", "70", "0", "62", "3", "6", "CONTINUOUS",
            "0", "ENDTAB", "0", "ENDSEC", "0", "SECTION", "2", "ENTITIES"]


def dline(p1, p2):
    return ["0", "LINE", "8", "OUTLINE", "10", f"{p1[0]:.4f}", "20", f"{p1[1]:.4f}", "30", "0",
            "11", f"{p2[0]:.4f}", "21", f"{p2[1]:.4f}", "31", "0"]


def darc(c, r, a1, a2):
    return ["0", "ARC", "8", "OUTLINE", "10", f"{c[0]:.4f}", "20", f"{c[1]:.4f}", "30", "0",
            "40", f"{r:.4f}", "50", f"{a1:.4f}", "51", f"{a2:.4f}"]


def dcircle(c, r):
    return ["0", "CIRCLE", "8", "HOLES", "10", f"{c[0]:.4f}", "20", f"{c[1]:.4f}", "30", "0", "40", f"{r:.4f}"]


ents = []
ents += dline((R, 0), (W - R, 0))
ents += dline((W, R), (W, H - R))
ents += dline((W - R, H), (R, H))
ents += dline((0, H - R), (0, R))
ents += darc((R, R), R, 180, 270)
ents += darc((W - R, R), R, 270, 360)
ents += darc((W - R, H - R), R, 0, 90)
ents += darc((R, H - R), R, 90, 180)
HOLES = [(4, 4), (W - 4, 4), (4, H - 4), (W - 4, H - 4)]
for (cx, cy) in HOLES:
    ents += dcircle((cx, cy), 1.1)
content = dxf_header() + ents + ["0", "ENDSEC", "0", "EOF"]
with open(os.path.join(OUT, 'car-edc-hw-v1_board_outline.dxf'), 'w', encoding='ascii', newline='\r\n') as f:
    f.write('\n'.join(content) + '\n')
print('dxf written')

# ---------------- placement table ----------------
# (ref, x_mm, y_mm, layer T/B, rot_deg, device_desc, note)
P = [
    # ---- front (top) side ----
    ('J3', 27.5, 32.0, 'T', 0, 'Header_2.54-8P', 'LCD 8P 排针 (屏窗正下方, 引脚朝上)'),
    ('SW8', 48.0, 24.0, 'T', 90, 'SIQ-02FVS3_encoder', 'V3 拨轮转向编码器, 轴朝右边缘 (V1/V2 DNP)'),
    ('SW2', 5.5, 5.5, 'T', 0, 'TS-1187A_5.1x5.1', '左转 PB2 (V3 DNP, 保留焊盘)'),
    ('SW9', 16.5, 8.0, 'T', 90, 'HX_DM1-3P_micro', '油门微动 PB10 (长柄由结构件延伸)'),
    ('SW10', 27.5, 8.0, 'T', 90, 'HX_DM1-3P_micro', '刹车微动 PB14 (长柄由结构件延伸)'),
    ('SW6', 38.5, 5.5, 'T', 0, 'TS-1187A_5.1x5.1', '启动 PC13 (无键帽)'),
    ('SW7', 49.5, 5.5, 'T', 0, 'TS-1187A_5.1x5.1', '模式 PA8 (无键帽)'),
    ('SW3', 5.5, 12.5, 'T', 0, 'TS-1187A_5.1x5.1', '右转 PB1 (V3 DNP, 保留焊盘)'),
    ('J1', 50.0, 12.0, 'T', 0, 'USB-C_16P_sink', 'USB-C 母座, 开口朝右侧边'),
    ('SW1', 52.0, 17.5, 'T', 90, 'SS12D00G3_slide', '电源拨动开关 (1A 版本), 拨柄朝右侧边'),
    ('D3', 1.8, 20.0, 'T', 90, 'LED_KT-0603R', 'RGB 红 (PA0/R8) 左侧导光孔'),
    ('D4', 1.8, 23.0, 'T', 90, 'LED_KT-0805G', 'RGB 绿 (PA1/R9)'),
    ('D5', 1.8, 26.0, 'T', 90, 'LED_KT-0603B(反)', 'RGB 蓝 (PA2/R10)'),
    ('SW11', 7.0, 31.0, 'T', 0, 'MT-0-123_toggle(DNP)', '换挡拨杆位 DNP (PA8/PB0)'),
    ('J4', 44.0, 2.0, 'T', 0, 'JST1.25-2P', '20mm 喇叭 2P (背面右下引线)'),
    # ---- back (bottom) side, left 12mm strip ----
    ('Y1', 3.4, 32.0, 'B', 0, 'NX5032GA-25MHz', '25MHz 晶振, 紧邻 OSC_IN/OUT'),
    ('D6', 9.2, 32.0, 'B', 0, 'SS14_SOD-123FL', 'USB 侧肖特基 VBUS->VSYS'),
    ('U1', 7.6, 26.0, 'B', 0, 'STM32F411CEU6_UFQFPN48', 'MCU 背面中部偏左, 去耦 C9-C14 就近'),
    ('U4', 3.6, 20.0, 'B', 0, 'MAX98357A_TQFN-16', 'I2S 功放, VDD=VSYS'),
    ('U5', 9.4, 21.0, 'B', 0, 'DW01A_SOT-23-6', '电池保护控制 (C18164398)'),
    ('Q1', 9.4, 16.0, 'B', 0, 'FS8205A_SOT-23-6', '双 NMOS 负端开关 (C2830320)'),
    ('U6', 3.6, 13.5, 'B', 0, 'LM66100_SC-70-6', '理想二极管 电池侧 OR'),
    ('U2', 8.2, 10.0, 'B', 0, 'TP4056_ESOP-8(C382139)', '充电 IC; R3 PROG=2.4k 就近'),
    ('U3', 3.4, 7.0, 'B', 0, 'AP2112K-3.3_SOT-25', '3.3V LDO 600mA; C4/C5 就近'),
    ('JP1', 3.2, 24.0, 'B', 0, 'XH2.54-2P', 'BOOT0 跳线 (短接=DFU)'),
    ('JP2', 3.2, 10.0, 'B', 0, 'XH2.54-2P', 'GAIN 跳线 (短接=12dB)'),
    ('J5', 4.0, 2.0, 'B', 0, 'Pogo_5P-2.54', 'SWD 5P pogo (3V3/SWDIO/SWCLK/NRST/GND)'),
    ('J2', 27.0, 1.8, 'B', 0, 'JST1.25-2P', '电池 903040 (1000mAh), 正面朝后盖'),
    ('J6', 11.5, 4.6, 'B', 0, 'XH2.54-2P', 'PA4/PA5 霍尔测试盘 (DNP)'),
]
# passive clusters: (ref, anchor_ref, dx, dy, layer)
CL = [
    ('C1', 'U2', -1.6, 2.6, 'B'), ('C2', 'U2', 1.6, 2.6, 'B'), ('R3', 'U2', 0, -2.8, 'B'),
    ('R4', 'U2', -2.6, -1.4, 'B'), ('R5', 'U2', -2.6, 0, 'B'), ('D1', 'U2', -2.8, 1.4, 'B'), ('D2', 'U2', -2.8, 2.8, 'B'),
    ('C3', 'U6', -1.8, -2.2, 'B'), ('C8', 'U6', 1.8, -2.2, 'B'), ('C28', 'U6', 0, -4.2, 'B'),
    ('C21', 'U4', 2.4, -1.2, 'B'), ('C22', 'U4', 2.4, 0.4, 'B'), ('C19', 'U4', 2.4, 2.0, 'B'), ('C20', 'U4', 2.4, 3.4, 'B'),
    ('C4', 'U3', 2.4, 1.4, 'B'), ('C5', 'U3', 2.4, 0, 'B'), ('C17', 'U3', 2.4, -1.4, 'B'), ('C18', 'U3', 2.4, -2.8, 'B'),
    ('C9', 'U1', -4.6, 3.2, 'B'), ('C10', 'U1', -4.6, 1.8, 'B'), ('C11', 'U1', -4.6, 0.4, 'B'),
    ('C12', 'U1', 4.6, 3.2, 'B'), ('C13', 'U1', 4.6, 1.8, 'B'), ('C14', 'U1', 4.6, 0.4, 'B'),
    ('R6', 'U1', 4.6, -1.2, 'B'), ('R7', 'U1', 4.6, -2.6, 'B'), ('C7', 'U1', 2.6, -2.8, 'B'),
    ('C15', 'Y1', -2.4, 1.6, 'B'), ('C16', 'Y1', 2.4, 1.6, 'B'),
    ('C26', 'U5', 2.4, 1.4, 'B'), ('R13', 'U5', 2.4, 0, 'B'), ('R14', 'U5', 2.4, -1.4, 'B'),
    ('C6', 'U6', 2.6, 1.8, 'B'), ('R1', 'U6', 1.4, 3.2, 'B'), ('R2', 'U6', 0, 3.4, 'B'),
    ('R15', 'U6', -1.6, 2.4, 'B'), ('R19', 'U6', -1.6, 3.6, 'B'), ('R17', 'U6', 2.8, -0.6, 'B'),
    ('R18', 'U6', 2.8, -2.0, 'B'), ('C27', 'U6', 2.8, -3.4, 'B'),
    ('R11', 'J1', -2.2, -2.4, 'T'), ('R12', 'J1', 0, -2.4, 'T'),
    ('C23', 'SW9', 0, 2.4, 'T'), ('C24', 'SW10', 0, 2.4, 'T'), ('C25', 'SW6', 0, 2.4, 'T'),
    ('R8', 'D3', 2.2, 0, 'T'), ('R9', 'D4', 2.2, 0, 'T'), ('R10', 'D5', 2.2, 0, 'T'),
    ('R16', 'J3', 0, -2.4, 'T'),
]
rows = []
for (ref, x, y, layer, rot, dev, note) in P:
    rows.append([ref, dev, x, y, layer, rot, note])
LAY = {r[0]: r for r in rows}
for (ref, a, dx, dy, layer) in CL:
    ax, ay = LAY[a][2], LAY[a][3]
    x = min(max(round(ax + dx, 2), 1.0), W - 1.0)
    y = min(max(round(ay + dy, 2), 1.0), H - 1.0)
    if layer == 'B':
        x = min(x, 12.0)  # keep back passives inside left strip
    rows.append([ref, 'R/C_0402', x, y, layer, 0, f'就近 {a}'])
# BOOT0 pad (self-made)
rows.append(['BOOT0', 'Pad_1.5mm(自建)', 4.0, 4.0, 'B', 0, 'BOOT0 测试焊盘 (JP1 另一端=3V3)'])
# battery body outline (no part): info row
rows.append(['BAT903040', 'LiPo_30x40x9(无封装)', 33.0, 18.0, 'B', 0, '电池本体投影 x13..53 / y3..33 (背面第二层, 不贴件)'])

order_hint = {r: i for i, r in enumerate(['J1', 'J2', 'J3', 'J4', 'J5', 'JP1', 'JP2', 'SW1', 'SW8', 'SW11',
                                          'U1', 'U2', 'U3', 'U4', 'U5', 'U6', 'Q1', 'Y1', 'D1', 'D2', 'D3', 'D4', 'D5', 'D6',
                                          'R1', 'R2', 'R3', 'R4', 'R5', 'R6', 'R7', 'R8', 'R9', 'R10', 'R11', 'R12', 'R13',
                                          'R14', 'R15', 'R16', 'R17', 'R18', 'R19', 'C1', 'C2', 'C3', 'C4', 'C5', 'C6', 'C7',
                                          'C8', 'C9', 'C10', 'C11', 'C12', 'C13', 'C14', 'C15', 'C16', 'C17', 'C18', 'C19',
                                          'C20', 'C21', 'C22', 'C23', 'C24', 'C25', 'C26', 'C27', 'C28', 'SW2', 'SW3', 'SW6', 'SW7'])}
rows.sort(key=lambda r: order_hint.get(r[0], 999))
csv_path = os.path.join(OUT, 'car-edc-hw-v1_layout-v0.3.csv')
with open(csv_path, 'w', encoding='utf-8-sig', newline='') as f:
    f.write('Ref,Device,X(mm),Y(mm),Layer,Rotation(deg),Note\n')
    for r in rows:
        f.write(f'{r[0]},{r[1]},{r[2]:.2f},{r[3]:.2f},{"TOP" if r[4]=="T" else "BOTTOM"},{r[5]},"{r[6]}"\n')
print('layout csv rows:', len(rows))

# ---------------- preview PNG ----------------
try:
    from PIL import Image, ImageDraw, ImageFont
    S = 16  # px per mm
    iw, ih = int(W * S) + 60, int(H * S) + 60
    img = Image.new('RGB', (iw, ih), (245, 247, 250))
    d = ImageDraw.Draw(img)
    ox, oy = 30, 30

    def X(x): return ox + x * S
    def Y(y): return ih - oy - y * S
    # board outline
    d.rounded_rectangle([X(0), Y(H), X(W), Y(0)], radius=int(R * S), outline=(30, 90, 160), width=3)
    for (cx, cy) in HOLES:
        d.ellipse([X(cx - 1.1), Y(cy + 1.1), X(cx + 1.1), Y(cy - 1.1)], outline=(200, 60, 60), width=2)
    # battery footprint (back)
    d.rectangle([X(13), Y(33), X(53), Y(3)], outline=(180, 180, 180), width=1)
    d.text((X(13) + 4, Y(33) + 4), 'BAT 903040 (back layer)', fill=(150, 150, 150))
    try:
        font = ImageFont.truetype('arial.ttf', 11)
        small = ImageFont.truetype('arial.ttf', 9)
    except Exception:
        font = ImageFont.load_default()
        small = font
    # approximate body sizes (mm): ref -> (w,h)
    BODY = {
        'U1': (7, 7), 'U2': (5, 4), 'U3': (3, 3), 'U4': (3, 3), 'U5': (2.9, 2.9), 'U6': (2.0, 2.1),
        'Q1': (2.9, 2.9), 'Y1': (5, 3.2), 'J1': (9, 7.5), 'J2': (5, 4), 'J3': (20.3, 2.5), 'J4': (5, 4),
        'J5': (13, 2.5), 'JP1': (5, 2.5), 'JP2': (5, 2.5), 'SW1': (8, 4), 'SW8': (12, 12),
        'SW9': (12.8, 5.8), 'SW10': (12.8, 5.8), 'SW11': (13.1, 8),
    }
    for r in rows:
        ref, dev, x, y, layer, rot, note = r
        if ref in ('BAT903040',):
            continue
        if ref == 'C3':
            w, h = 3.2, 1.6
        elif ref.startswith('C') or ref.startswith('R'):
            w, h = 1.0, 0.5
        elif ref.startswith('SW2') or ref.startswith('SW3') or ref.startswith('SW6') or ref.startswith('SW7'):
            w, h = 5.1, 5.1
        elif ref.startswith('D'):
            w, h = 1.6, 0.8
        elif ref == 'BOOT0':
            w, h = 1.5, 1.5
        else:
            w, h = BODY.get(ref, (2, 2))
        if rot == 90:
            w, h = h, w
        x0, x1 = X(x) - w * S / 2, X(x) + w * S / 2
        y0, y1 = Y(y) - h * S / 2, Y(y) + h * S / 2
        color = (40, 120, 200) if layer == 'T' else (60, 160, 90)
        if ref in ('SW2', 'SW3', 'SW11'):
            color = (170, 170, 170)
        d.rectangle([x0, y0, x1, y1], outline=color, width=2 if dev.startswith(('STM', 'TP', 'MAX', 'AP2', 'USB', 'HX', 'SIQ', 'JST')) else 1)
        d.text((x0 + 1, y0 - 11), ref, fill=color, font=small)
    d.text((X(0), 8), 'car-edc-hw-v1 v0.3 PCB layout draft  (blue=TOP, green=BOTTOM, grey=DNP)  55x35x1.0mm  2-layer', fill=(40, 40, 40), font=font)
    png = os.path.join(OUT, 'car-edc-hw-v1_pcb-layout-v0.3.png')
    img.save(png)
    print('png written', png, img.size)
except Exception as e:
    print('png failed:', e)
