# -*- coding: utf-8 -*-
p = r"E:\6_harness\car-edc\f4-preview\product\render_system_overview.py"
s = open(p, encoding="utf-8").read()

s = s.replace('text(AX + 28, AY + 54, "上壳只包屏幕 + 电池，按键区开放、PCB 直接当甲板；转向拨杆 / 拨轮编码器按版本选装", 17, DIM)',
              'text(AX + 28, AY + 52, "半开放甲板：上壳只包屏幕 + 电池，按键区开放、PCB 当甲板；拨杆/拨轮按版本选装", 15, DIM)')

s = s.replace('dim_h(FX, FX + FW, FY - 26, "60.0 mm")', 'dim_h(FX, FX + FW, FY - 8, "60.0 mm")')
s = s.replace('text(FX + FW - 160, FY - 48, "前视（12 px/mm）", 13, GRY)',
              'text(FX + FW - 160, FY + FH + 26, "前视（12 px/mm）", 13, GRY)')

old_notes = '''notes = [
    ("半开放甲板", GRN),
    ("· 上壳只包屏幕 + 电池仓，按键区开放", TXT),
    ("· PCB 直接作为甲板面，SMT 器件贴背面", TXT),
    ("· 四周 1.5mm 凸边，键帽低于凸边 0.3mm", TXT),
    ("· 少一件前壳，装配 / 返修更简单", DIM),
    ("", TXT),
    ("转向灯：MT-0-123 长柄拨杆（V2+）", AMB),
    ("· 3 位自复中（松手回中）、10 万次", TXT),
    ("· 替代左 / 右转两个按钮（PB2/PB1）", TXT),
    ("· 柄长 17mm，口袋有勾挂风险", DIM),
    ("", TXT),
    ("转向：SIQ-02FVS3-360 拨轮（V3）", PUR),
    ("· 14.5mm 拨轮、24°/格、10mm 薄型", TXT),
    ("· 赛车版 1 格 = 12° 直映射", TXT),
    ("· 共用 PCB 预留焊位，V1/V2 不贴", DIM),
]
yy = FY + 4
for s_, c_ in notes:
    text(cx, yy, s_, 15 if s_ else 8, c_, bold=(c_ in (GRN, AMB, PUR)))
    yy += 25 if s_ else 8'''

new_notes = '''notes = [
    ("半开放甲板", GRN),
    ("· 上壳只包屏幕 + 电池仓", TXT),
    ("· 按键区开放，PCB 当甲板", TXT),
    ("· 1.5mm 凸边，键帽低 0.3mm", TXT),
    ("· SMT 器件贴 PCB 背面", TXT),
    ("· 少一件前壳，易装配/返修", DIM),
    ("", TXT),
    ("转向拨杆（拨码开关）V2+", AMB),
    ("· MT-0-123，3 位自复中", TXT),
    ("· 柄长 17mm，10 万次", TXT),
    ("· 替代左/右转键 PB2/PB1", TXT),
    ("· 口袋有勾挂风险", DIM),
    ("", TXT),
    ("拨轮编码器 V3", PUR),
    ("· SIQ-02FVS3-360，14.5mm", TXT),
    ("· 24°/格，赛车 1 格=12°", TXT),
    ("· 共用 PCB 预留，V1/V2 不贴", DIM),
]
yy = FY + 2
for s_, c_ in notes:
    text(cx, yy, s_, 13 if s_ else 6, c_, bold=(c_ in (GRN, AMB, PUR)))
    yy += 22 if s_ else 6'''
s = s.replace(old_notes, new_notes)
open(p, "w", encoding="utf-8").write(s)
print("patched v05b")
