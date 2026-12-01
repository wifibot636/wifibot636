# -*- coding: utf-8 -*-
p = r"E:\6_harness\car-edc\f4-preview\product\render_system_overview.py"
s = open(p, encoding="utf-8").read()
rep = [
('text(AX + 28, AY + 52, "前视 / 侧视剖面 · 尺寸为标称值，待卡尺实测", 18, DIM)',
 'text(AX + 236, AY + 26, "前视 / 侧视剖面 · 尺寸为标称值，待卡尺实测", 18, DIM)'),
('dim_v(FX - 34, FY, FY + FH, "40.0 mm")', 'dim_v(FX - 34, FY, FY + FH, "40")'),
('dim_v(FX - 34, SY, SY + 22 * S, "22.0 mm")', 'dim_v(FX - 34, SY, SY + 22 * S, "22")'),
('text(1590, 842, "3V3", 15, AMB)', 'text(1666, 902, "3V3", 15, AMB)'),
]
for a, b in rep:
    if a not in s:
        print("MISS:", a[:60])
    s = s.replace(a, b)
# display 块标题字号小一点，避免与第一行挤在一起
s = s.replace('display_box = block(BX + 30, BY + 110, 320, 150, "1.47\\" ST7789 320×172", [',
              'display_box = block(BX + 30, BY + 110, 320, 150, "1.47\\" ST7789 320×172", [')
s = s.replace('"PB6 RST / PB7 BL"], CYAN)', '"PB6 RST / PB7 BL"], CYAN, title_sz=18)')
open(p, "w", encoding="utf-8").write(s)
print("patched2")
