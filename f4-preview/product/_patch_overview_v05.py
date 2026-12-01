# -*- coding: utf-8 -*-
p = r"E:\6_harness\car-edc\f4-preview\product\render_system_overview.py"
s = open(p, encoding="utf-8").read()

a_start = s.index("# ================= A 面板：结构 =================")
a_end = s.index("# ================= B 面板：电路 =================")

newA = '''# ================= A 面板：结构 =================
AX, AY, AW, AH = 50, 150, 1210, 1560
rr((AX, AY, AX + AW, AY + AH), 16, (18, 21, 25), (46, 52, 62), 2)
text(AX + 28, AY + 18, "A · 整体结构（半开放甲板 v0.5）", 27, TXT, True)
text(AX + 28, AY + 54, "上壳只包屏幕 + 电池，按键区开放、PCB 直接当甲板；转向拨杆 / 拨轮编码器按版本选装", 17, DIM)

S = 12
FX = AX + 70
FY = AY + 96
FW, FH = 60 * S, 40 * S
rr((FX, FY, FX + FW, FY + FH), 18, (46, 50, 58), (92, 98, 112), 2)
# 上壳（屏幕区）
rr((FX + 6, FY + 6, FX + FW - 6, FY + 23 * S), 14, (58, 62, 72), (112, 118, 132), 2)
sw, sh = 34.5 * S, 18.5 * S
sx = FX + (FW - sw) / 2
sy = FY + 3.5 * S
rr((sx - 5, sy - 5, sx + sw + 5, sy + sh + 5), 6, (26, 29, 36), (120, 126, 140), 2)
d.rounded_rectangle((sx, sy, sx + sw, sy + sh), radius=3, fill=(4, 6, 10))
cx0 = sx + 10
cy0 = sy + sh / 2
d.arc((cx0, cy0 - 30, cx0 + 60, cy0 + 30), 200, 340, fill=(210, 225, 235), width=3)
text(cx0 + 30, cy0 - 2, "132", 20, (235, 240, 245), True, anchor="mm")
text(cx0 + 30, cy0 + 16, "km/h", 8, DIM, anchor="mm")
gx = sx + sw - 64
d.arc((gx, cy0 - 26, gx + 56, cy0 + 26), 200, 340, fill=(210, 225, 235), width=3)
text(gx + 28, cy0 - 2, "4", 22, TXT, True, anchor="mm")
text(gx + 28, cy0 + 16, "GEAR", 7, DIM, anchor="mm")

# 开放甲板（PCB 外露）
DX0, DY0 = FX + 10, FY + 23 * S + 6
DX1, DY1 = FX + FW - 10, FY + FH - 10
d.rounded_rectangle((DX0, DY0, DX1, DY1), radius=6, fill=(22, 44, 32), outline=(64, 150, 104), width=2)
for i in range(16):
    x = DX0 + 14 + i * (DX1 - DX0 - 28) // 16
    d.line([(x, DY0 + 8), (x + 7, DY1 - 8)], fill=(30, 60, 42), width=2)
for i in range(26):
    x = DX0 + 10 + (i * 37) % (DX1 - DX0 - 20)
    y = DY0 + 8 + ((i * 53) % (DY1 - DY0 - 16))
    d.rectangle((x, y, x + 8, y + 5), fill=(52, 96, 68))
# 1.5mm 凸边
d.rounded_rectangle((DX0 - 4, DY0 - 4, DX1 + 4, DY1 + 4), radius=8, outline=(150, 156, 168), width=2)

# 5 键
btn_d = 8.5 * S
by = FY + 30 * S
for i in range(5):
    bx = FX + FW / 2 + (i - 2) * 11 * S
    d.ellipse((bx - btn_d / 2, by - btn_d / 2, bx + btn_d / 2, by + btn_d / 2), fill=(88, 94, 108), outline=(170, 176, 190), width=2)
    d.ellipse((bx - btn_d / 2 + 5, by - btn_d / 2 + 5, bx + btn_d / 2 - 5, by + btn_d / 2 - 5), fill=(110, 116, 130))

# 转向拨杆（3 位自复中，长柄）
tx, ty = FX + 92, FY + 31 * S
d.ellipse((tx - 15, ty - 15, tx + 15, ty + 15), fill=(72, 76, 88), outline=(182, 188, 200), width=2)
d.line([(tx, ty), (tx, ty - 42)], fill=(198, 204, 216), width=5)
d.ellipse((tx - 12, ty - 54, tx + 12, ty - 30), fill=(150, 40, 36), outline=(212, 202, 192), width=2)
dashed_line([(tx - 40, ty - 66), (tx + 40, ty - 66)], (150, 156, 168), 2)
text(tx, ty - 76, "L ↔ R（自复中）", 12, DIM, anchor="mm")

# 拨轮编码器（侧置，14.5mm）
ex = FX + FW - 26
ey0, ey1 = FY + 26 * S, FY + 35 * S
d.rounded_rectangle((ex - 12, ey0, ex + 12, ey1), radius=8, fill=(64, 68, 80), outline=(172, 178, 192), width=2)
for i in range(7):
    yy = ey0 + 6 + i * (ey1 - ey0 - 12) // 6
    d.line([(ex - 8, yy), (ex + 8, yy)], fill=(122, 128, 142), width=2)
text(ex - 4, ey1 + 14, "拨轮编码器", 12, DIM, anchor="ma")
text(ex - 4, ey1 + 30, "V3 赛车版", 12, GRY, anchor="ma")

dim_h(FX, FX + FW, FY - 26, "60.0 mm")
dim_v(FX - 34, FY, FY + FH, "40")
text(FX + FW - 160, FY - 48, "前视（12 px/mm）", 13, GRY)

# 右侧说明
cx = FX + FW + 26
notes = [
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
    yy += 25 if s_ else 8

# 侧视剖面（22mm）
SY = FY + FH + 104
rr((FX, SY, FX + FW, SY + 22 * S), 14, (40, 44, 52), (84, 90, 104), 2)
layers = [("前壳 1.5（仅屏区）", 1.5, (70, 76, 90)), ("屏 2.5", 2.5, (30, 44, 62)),
          ("PCB 1.6", 1.6, (40, 76, 58)), ("电池 9.0", 9.0, (56, 84, 52)),
          ("后壳 1.5", 1.5, (70, 76, 90)), ("喇叭腔 5.9", 5.9, (48, 52, 62))]
y = SY
for name, mm, c in layers:
    hh = mm * S
    d.rectangle((FX + 2, y, FX + FW - 2, y + hh), fill=c)
    d.line([(FX, y), (FX + FW, y)], fill=(120, 126, 140), width=1)
    y += hh
ly = SY - 4
for name, mm, c in layers:
    d.rectangle((FX + FW + 24, ly, FX + FW + 38, ly + 12), fill=c, outline=(120, 126, 140))
    text(FX + FW + 48, ly - 3, name, 14, DIM)
    ly += 25
dim_v(FX - 34, SY, SY + 22 * S, "22")
text(FX + 120, SY + 22 * S + 10, "侧视剖面（前壳只在屏幕区，按键区开放 → PCB 外露）", 14, GRY)

# 三版本控制方案
TL = SY + 22 * S + 46
text(FX, TL, "三版本控制方案（共用同一块 PCB，固件配置区分）", 18, TXT, True)
cols = [
    ("V1 · EDC 自动挡", GRN, ["5 键：左转/油门/刹车/右转/点火", "自动换挡 + 发动机声浪", "口袋日常版，最简结构"]),
    ("V2 · EDC 手动挡", AMB, ["5 键 + MT-0-123 转向拨杆", "升 / 降挡拨片或按键", "保留自动挡，可切手动"]),
    ("V3 · 赛车游戏", PUR, ["拨轮编码器做方向盘 + 油门/刹车", "3 位拨杆仍管转向灯", "MAX98357A 声浪 + 竞速 HUD"]),
]
for i, (title, c, lines) in enumerate(cols):
    bx = FX + i * 300
    d.rounded_rectangle((bx, TL + 30, bx + 284, TL + 150), radius=8, fill=(26, 30, 36), outline=(56, 62, 72), width=1)
    d.rounded_rectangle((bx, TL + 30, bx + 5, TL + 150), radius=2, fill=c)
    text(bx + 16, TL + 40, title, 15, c, True)
    for j, s_ in enumerate(lines):
        text(bx + 16, TL + 64 + j * 24, "· " + s_, 13, DIM)

# 关键件
PL = TL + 176
text(FX, PL, "关键件 / 开孔", 18, TXT, True)
items_l = ["上壳 1.5mm（只包屏幕 + 电池）", "PCB 55×35×1.6 双层（嘉立创 SMT）",
           "5 × SMT 轻触 + Ø8.5 键帽", "MT-0-123 拨杆 / SIQ-02FVS3-360 拨轮（按版本）"]
items_r = ["后壳 1.5mm + Ø20 喇叭腔 / 孔阵", "电池 903040 1000mAh 9×30×40",
           "USB-C 侧置 / 电源开关 / SWD pogo", "RGB 导光柱 + 甲板 1.5mm 凸边"]
for i, s_ in enumerate(items_l):
    text(FX, PL + 30 + i * 25, "· " + s_, 14, DIM)
for i, s_ in enumerate(items_r):
    text(FX + 560, PL + 30 + i * 25, "· " + s_, 14, DIM)
text(FX, PL + 140, "注：v0.5 讨论稿（22mm 厚为 20mm 喇叭留腔）；V1 可回到 18mm + Ø15 喇叭。尺寸待卡尺实测。", 14, GRY)

'''

s = s[:a_start] + newA + s[a_end:]

# 标题副行更新
s = s.replace('结构 v0.4 讨论版（60×40×22，20mm 喇叭）· 2026-11-30',
              '结构 v0.5 讨论版（60×40×22，半开放甲板 + 拨杆/拨轮预留）· 2026-11-30')

# 编码器块更新
s = s.replace('enc_box = block(BX + 410, BY + 1000, 300, 170, "EC11 编码器（DNP）", [\n    "PA6 A / PA7 B（TIM3）", "PB0 按下", "贴片位保留，正式版不贴"], GRY, dashed=True)',
              'enc_box = block(BX + 410, BY + 1000, 300, 170, "拨轮编码器（V3 预留）", [\n    "SIQ-02FVS3-360 · 14.5mm 拨轮", "A PA6 / B PA7 正交（24°/格）", "按下 PB0 · 焊位预留，V1/V2 不贴"], GRY, dashed=True)')

# 按键块更新
s = s.replace('btn_box = block(BX + 30, BY + 1000, 330, 230, "5 键 + 模式（输入上拉）", [\n    "左转 PB2   右转 PB1", "油门 PB10  刹车 PB14", "点火 PC13  模式 PA8（可选）",\n    "按下 = 低电平"], GRN)',
              'btn_box = block(BX + 30, BY + 1000, 330, 230, "5 键 + 模式 / 拨杆（V1/V2）", [\n    "左转 PB2   右转 PB1", "油门 PB10  刹车 PB14", "点火 PC13  模式 PA8（可选）",\n    "V2 拨杆 MT-0-123 替代左/右转（DNP 二选一）"], GRN, title_sz=18)')

open(p, "w", encoding="utf-8").write(s)
print("rewrote A panel")
