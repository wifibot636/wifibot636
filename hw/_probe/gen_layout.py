# -*- coding: utf-8 -*-
"""Generate PCB board outline DXF (R12) and layout coordinate CSV for car-edc-hw-v1 v0.3.1 draft."""
import os, math

OUT = r'E:\6_harness\car-edc\hw\car-edc-hw-v1\exports'
W, H, R = 55.0, 35.0, 3.0

def dxf_header(layer='0'):
    return ["0", "SECTION", "2", "HEADER", "9", "$ACADVER", "1", "AC1009", "0", "ENDSEC",
            "0", "SECTION", "2", "TABLES", "0", "TABLE", "2", "LAYER", "70", "2",
            "0", "LAYER", "2", "OUTLINE", "70", "0", "62", "1", "6", "CONTINUOUS",
            "0", "LAYER", "2", "HOLES", "70", "0", "62", "3", "6", "CONTINUOUS",
            "0", "ENDTAB", "0", "ENDSEC", "0", "SECTION", "2", "ENTITIES"]

def line(p1, p2, layer):
    return ["0", "LINE", "8", layer, "10", f"{p1[0]:.4f}", "20", f"{p1[1]:.4f}", "30", "0",
            "11", f"{p2[0]:.4f}", "21", f"{p2[1]:.4f}", "31", "0"]

def arc(c, r, a1, a2, layer):
    return ["0", "ARC", "8", layer, "10", f"{c[0]:.4f}", "20", f"{c[1]:.4f}", "30", "0",
            "40", f"{r:.4f}", "50", f"{a1:.4f}", "51", f"{a2:.4f}"]

def circle(c, r, layer):
    return ["0", "CIRCLE", "8", layer, "10", f"{c[0]:.4f}", "20", f"{c[1]:.4f}", "30", "0", "40", f"{r:.4f}"]

ents = []
# straight edges
ents += line((R, 0), (W - R, 0), 'OUTLINE')
ents += line((W, R), (W, H - R), 'OUTLINE')
ents += line((W - R, H), (R, H), 'OUTLINE')
ents += line((0, H - R), (0, R), 'OUTLINE')
# corner arcs (CCW outline)
ents += arc((R, R), R, 180, 270, 'OUTLINE')          # bottom-left
ents += arc((W - R, R), R, 270, 360, 'OUTLINE')      # bottom-right
ents += arc((W - R, H - R), R, 0, 90, 'OUTLINE')     # top-right
ents += arc((R, H - R), R, 90, 180, 'OUTLINE')       # top-left
# mounting holes 4 x D2.2 inset 4mm
for (cx, cy) in [(4, 4), (W - 4, 4), (4, H - 4), (W - 4, H - 4)]:
    ents += circle((cx, cy), 1.1, 'HOLES')

content = dxf_header() + ents + ["0", "ENDSEC", "0", "EOF"]
with open(os.path.join(OUT, 'car-edc-hw-v1_board_outline.dxf'), 'w', encoding='ascii', newline='\r\n') as f:
    f.write('\n'.join(content) + '\n')
print('dxf written')

# ---------------- layout CSV ----------------
# layer: T=top(front), B=bottom(back); rot: degrees CCW
LAY = {
 # --- front: connectors / buttons / LEDs / LCD header ---
 'J3':  (27.5, 14.0, 'T', 0, 'LCD 8P 2.54 排针(正向, 引脚朝上), 模块 40x22 装在前壳, 见 v0.3.1'),
 'J1':  (52.2, 9.0,  'T', 0, 'USB-C 16P 沉板母座, 板边; 开口朝右边缘'),
 'SW1': (51.0, 21.5, 'T', 0, 'SS12D00G3 电源拨动开关, 板边右侧; 拨柄朝右'),
 'SW2': (5.5,  5.5,  'T', 0, '左转 (PB2) TS-1187A 5.1x5.1 + D8.5 帽, 节距 11'),
 'SW4': (16.5, 5.5,  'T', 0, '油门 (PB10)'),
 'SW5': (27.5, 5.5,  'T', 0, '刹车 (PB14)'),
 'SW3': (38.5, 5.5,  'T', 0, '右转 (PB1)'),
 'SW6': (49.5, 5.5,  'T', 0, '点火 (PC13)'),
 'SW7': (4.0, 10.8,  'T', 0, '模式 (PA8) 可选, DNP'),
 'D3':  (1.6, 20.0,  'T', 90, 'RGB 红 (R8 330R) 左侧导光'),
 'D4':  (1.6, 22.5,  'T', 90, 'RGB 绿 (R9)'),
 'D5':  (1.6, 25.0,  'T', 90, 'RGB 蓝 (R10, KT-0603B 极性反)'),
 # --- back: power / MCU / audio, kept in left 12mm strip to avoid battery footprint ---
 'U1':  (6.0, 28.5,  'B', 0, 'STM32F411CEU6 UFQFPN48 7x7; 去耦 C9-C14 与其 3V3/GND 引脚就近'),
 'Y1':  (10.6, 30.5, 'B', 0, '25MHz 5032 晶振, 紧邻 OSC_IN/OUT; C15/C16 20pF 就近'),
 'U4':  (6.0, 20.0,  'B', 0, 'MAX98357A TQFN16 3x3; C19/C20 100nF+1uF 就近 VDD'),
 'U2':  (6.0, 13.5,  'B', 0, 'TP4056 ESOP-8; R3 PROG 2.4k, C1/C2 输入/输出电容就近'),
 'U3':  (6.0, 8.0,   'B', 0, 'AP2112K-3.3 SOT-25; C3/C4/C5 就近'),
 'SW8': (36.0, 6.0,  'B', 0, 'EC11 编码器焊盘 DNP (前壳不开孔)'),
 'JP1': (10.5, 23.5, 'B', 0, 'BOOT0 跳线 2P 2.54 (短接=进 DFU)'),
 'JP2': (10.5, 17.0, 'B', 0, 'GAIN 跳线 2P 2.54'),
 # --- back: bottom-edge connectors ---
 'J5':  (5.0, 2.0,   'B', 0, 'SWD 5P pogo (3V3/SWDIO/SWCLK/NRST/GND), 靠板边'),
 'J2':  (26.0, 2.0,  'B', 0, '电池 JST1.25 2P (903040 1000mAh), 靠下'),
 'J4':  (50.0, 2.0,  'B', 0, '喇叭 2P JST1.25, 背面右下, 靠 D15 喇叭'),
 'BOOT0_PAD': (12.5, 2.2, 'B', 0, 'BOOT0 测试焊盘 + GND 焊盘 (自建, 需核对)'),
}
# passive clusters around ICs (offset in mm from cluster anchor)
clusters = {
 'U1': ['C9', 'C10', 'C11', 'C12', 'C13', 'C14', 'R6', 'R7', 'C7', 'C8', 'C17', 'JP1'],
 'Y1': ['C15', 'C16'],
 'U4': ['C19', 'C20', 'JP2'],
 'U2': ['C1', 'C2', 'R3', 'R4', 'R5', 'D1', 'D2'],
 'U3': ['C3', 'C4', 'C5', 'C18'],
 'SW2': ['C21', 'R8'],
 'SW3': ['C22', 'R9'],
 'SW4': ['C23', 'R10'],
 'SW5': ['C24'],
 'SW6': ['C25'],
 'J5': ['R1', 'R2', 'C6'],
 'SW1': ['R11', 'R12'],
}
pos = {}
for anchor, refs in clusters.items():
    ax, ay, alayer, _, _ = LAY[anchor]
    n = len(refs)
    for i, ref in enumerate(refs):
        col = i % 3
        row = i // 3
        x = round(ax - 2.2 + col * 2.6, 2)
        y = round(ay - 3.0 - row * 2.2, 2)
        # keep inside the free left strip for back parts
        if alayer == 'B':
            x = min(max(x, 1.2), 11.8)
            y = min(max(y, 3.4), 33.6)
        pos[ref] = (x, y, alayer, 0, f'{ref} 就近 {anchor}')

rows = []
DEV = {
 'U1': 'STM32F411CEU6_UFQFPN48', 'U2': 'TP4056_ESOP-8', 'U3': 'AP2112K-3.3_SOT-25',
 'U4': 'MAX98357AETE+T_TQFN-16', 'Y1': 'NX5032GA-25MHz_SMD5032',
 'J1': 'USB-C_16P_sink-board', 'J2': 'JST1.25-2P', 'J3': 'Header_2.54-8P',
 'J4': 'JST1.25-2P', 'J5': 'Pogo_5P-2.54', 'JP1': 'XH2.54-2P', 'JP2': 'XH2.54-2P',
 'SW1': 'SS12D00G3_SMD', 'SW7': 'TS-1187A(DNP)', 'SW8': 'EC11(DNP)',
 'D1': 'LED_KT-0603R', 'D3': 'LED_KT-0603R', 'D2': 'LED_KT-0805G', 'D4': 'LED_KT-0805G',
 'D5': 'LED_KT-0603B(极性反)', 'BOOT0': 'Pad_1.5mm(自建)',
}
for w in ['SW2', 'SW3', 'SW4', 'SW5', 'SW6']:
    DEV[w] = 'TS-1187A_5.1x5.1'
for i in range(1, 13):
    DEV[f'R{i}'] = 'R_0402'
for i in range(1, 26):
    DEV[f'C{i}'] = 'C_0402' if i not in (1, 2, 3, 4, 8) else 'C_0603'

for ref, v in LAY.items():
    if ref == 'BOOT0_PAD':
        rows.append(('BOOT0', v[0], v[1], v[2], v[3], v[4]))
    else:
        rows.append((ref, v[0], v[1], v[2], v[3], v[4]))
for ref, v in pos.items():
    if ref in LAY:
        continue
    rows.append((ref, v[0], v[1], v[2], v[3], v[4]))
order = {r: i for i, r in enumerate(['J1', 'J2', 'J3', 'J4', 'J5', 'JP1', 'JP2', 'SW1', 'SW8',
                                    'U1', 'U2', 'U3', 'U4', 'Y1', 'D1', 'D2', 'D3', 'D4', 'D5',
                                    'R1', 'R2', 'R3', 'R4', 'R5', 'R6', 'R7', 'R8', 'R9', 'R10', 'R11', 'R12',
                                    'C1', 'C2', 'C3', 'C4', 'C5', 'C6', 'C7', 'C8', 'C9', 'C10', 'C11', 'C12',
                                    'C13', 'C14', 'C15', 'C16', 'C17', 'C18', 'C19', 'C20', 'C21', 'C22', 'C23',
                                    'C24', 'C25', 'SW2', 'SW3', 'SW4', 'SW5', 'SW6', 'SW7', 'BOOT0'])}
rows.sort(key=lambda r: order.get(r[0], 999))
with open(os.path.join(OUT, 'car-edc-hw-v1_layout-v0.1.csv'), 'w', encoding='utf-8-sig', newline='') as f:
    f.write('Ref,Device,X(mm),Y(mm),Layer,Rotation(deg),Note\n')
    for ref, x, y, layer, rot, note in rows:
        dev = DEV.get(ref, '')
        f.write(f'{ref},{dev},{x:.2f},{y:.2f},{"TOP" if layer=="T" else "BOTTOM"},{rot},"{note}"\n')
print('layout csv rows:', len(rows))
