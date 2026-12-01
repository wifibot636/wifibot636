# -*- coding: utf-8 -*-
p = r"E:\6_harness\car-edc\f4-preview\product\render_system_overview.py"
s = open(p, encoding="utf-8").read()
rep = [
('text(AX + 175, AY + 26, "前视 / 侧视剖面", 18, DIM)',
 'text(AX + 28, AY + 52, "前视 / 侧视剖面 · 尺寸为标称值，待卡尺实测", 18, DIM)'),
('text(FX + 150, FY + 88, "1.47\\" 320×172 横屏（屏窗 34.5×18.5）", 15, DIM)',
 'text(FX, FY + FH + 24, "上：1.47\\" 320×172 横屏（屏窗 34.5×18.5，距顶 3.5mm）", 15, DIM)'),
('text(FX + 150, FY + 108, "5 × Ø8.5 键帽（左转/油门/刹车/右转/点火）", 15, DIM)',
 'text(FX, FY + FH + 50, "下：5 × Ø8.5 键帽（左转/油门/刹车/右转/点火）｜左：RGB 导光 ｜ 右：USB-C/电源开关", 15, DIM)'),
('text(FX + 500, FY + 300, "前视（比例 14 px/mm）", 15, GRY)',
 'text(FX + FW - 160, FY + FH + 24, "前视（14 px/mm）", 15, GRY)'),
('SY = FY + FH + 96', 'SY = FY + FH + 92'),
('yy = SY + 6\nfor name, mm, _ in layers:\n    text(FX + FW + 14, yy, name, 13, DIM)\n    yy += mm * S',
 'ly = SY - 4\nfor name, mm, c in layers:\n    d.rectangle((FX + FW + 24, ly, FX + FW + 38, ly + 12), fill=c, outline=(120, 126, 140))\n    text(FX + FW + 48, ly - 3, name, 15, DIM)\n    ly += 26'),
('text(BX + 250, BY + 26, "正式版 PCB v1 规划 · 引脚以 pinmap v0.2 为准", 18, DIM)',
 'text(BX + 28, BY + 54, "正式版 PCB v1 规划 · 引脚以 pinmap v0.2 为准", 18, DIM)'),
('i2c_box = block(BX + 30, BY + 590, 300, 96, "I2C1 预留（虚线）", ["PB8 SCL / PB9 SDA", "AS5600 磁编码器备选"], GRY, dashed=True)',
 ''),
('# I2C 预留\narrow([(i2c_box[2] + 2, 640), (1700, 640), (1700, 900), (MCU[0] - 2, 900)], GRY, 2, dash=True, head=8)\ntext(1620, 620, "I2C1（预留）", 15, GRY)',
 '# I2C1 预留单独注在面板底部'),
('py = BY + 300', 'py = BY + 280'),
('arrow([(btn_box[2] + 2, 1090), (1700, 1090), (1700, 940), (MCU[0] - 2, 940)], GRN, 2, head=8)\ntext(1600, 1072, "GPIO 输入", 15, GRN)',
 'arrow([(btn_box[2] + 2, 1180), (1696, 1180), (1696, 940), (MCU[0] - 2, 940)], GRN, 2, head=8)\ntext(1610, 922, "GPIO 输入", 15, GRN)'),
('text(1495, 282, "SPI3 24Mbit", 15, CYAN)', 'text(1708, 520, "SPI3 24Mbit", 15, CYAN)'),
('arrow([(usb_box[0] - 2, 330), (2082, 330), (2082, 820), (MCU[2] + 2, 820)], PUR, 2, head=8)\ntext(2090, 315, "USB FS", 15, PUR)',
 'arrow([(MCU[2] + 2, 800), (2068, 800), (2068, 340), (usb_box[0] - 2, 340)], PUR, 2, head=8)\ntext(2010, 232, "USB FS", 15, PUR)'),
('arrow([(MCU[2] + 2, 960), (RGB_Y := 0) or (2070, 960), (2070, 500), (rgb_box[0] - 2, 500)], PNK, 2, head=8)\ntext(2078, 480, "RGB", 15, PNK)',
 'arrow([(1990, MCU[1] - 2), (1990, 700), (2074, 700), (2074, 680), (rgb_box[0] - 2, 680)], PNK, 2, head=8)\ntext(2080, 664, "RGB", 15, PNK)'),
('arrow([(swd_box[2] + 2, 260), (1930, 260), (1930, MCU[1] - 2)], GRY, 2, head=8)\ntext(1940, 240, "SWD", 15, GRY)',
 'arrow([(1870, swd_box[3] + 2), (1870, MCU[1] - 2)], GRY, 2, head=8)\ntext(1880, 540, "SWD 调试", 15, GRY)'),
('arrow([(pboxes[3][2] + 2, (pboxes[3][1] + pboxes[3][3]) / 2), (1680, (pboxes[3][1] + pboxes[3][3]) / 2),\n       (1680, 1110), (2100, 1110), (2100, audio_box[3] - 2)], AMB, 2, dash=False, head=8)\ntext(1900, 1092, "VBAT 3.0~4.2V → 功放 VIN", 15, AMB)',
 'arrow([(pboxes[3][2] + 2, (pboxes[3][1] + pboxes[3][3]) / 2), (1660, (pboxes[3][1] + pboxes[3][3]) / 2),\n       (1660, 1080), (audio_box[0] - 2, 1080)], AMB, 2, head=8)\ntext(1780, 1062, "VBAT 3.0~4.2V → 功放 VIN", 15, AMB)'),
('text(lgx, lgy + 96, "电流预算：屏 ~25mA、MCU ~35mA、功放（中音）~120mA、RGB ~6mA；1000mAh 续航约 3~4h。", 16, GRY)',
 'text(lgx, lgy + 96, "电流预算：屏 ~25mA、MCU ~35mA、功放（中音）~120mA、RGB ~6mA；1000mAh 续航约 3~4h。", 16, GRY)\ntext(lgx, lgy + 124, "I2C1 PB8/PB9 预留（AS5600 磁编码器备选）；UART1 PA9/PA10 测试点。", 16, GRY)'),
]
for a, b in rep:
    if a not in s:
        print("MISS:", a.splitlines()[0][:70])
    s = s.replace(a, b)
open(p, "w", encoding="utf-8").write(s)
print("patched")
