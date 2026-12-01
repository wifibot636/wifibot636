# -*- coding: utf-8 -*-
p = r"E:\6_harness\car-edc\f4-preview\product\render_system_overview.py"
s = open(p, encoding="utf-8").read()

# 标题/副标题
s = s.replace('text(AX + 28, AY + 18, "A · 整体结构（半开放甲板 v0.5）", 27, TXT, True)',
              'text(AX + 28, AY + 18, "A · 整体结构（半开放甲板 v0.6）", 27, TXT, True)')
s = s.replace('text(AX + 28, AY + 52, "半开放甲板：上壳只包屏幕 + 电池，按键区开放、PCB 当甲板；拨杆/拨轮按版本选装", 15, DIM)',
              'text(AX + 28, AY + 52, "无键帽：轻触开关直接露头；油门/刹车用长柄微动；拨杆/拨轮按版本选装", 15, DIM)')

# 替换甲板操作件区（从 "# 5 键" 到 "# 尺寸"）
i0 = s.index("# 5 键")
i1 = s.index("dim_h(FX, FX + FW")
deck_ops = '''# 无帽轻触（3 个，直接露头）
tact = 5.1 * S
tow = FY + 31 * S
for i, tag in enumerate(["左转", "右转", "点火"]):
    bx = FX + (28 + i * 6.5) * S
    d.rectangle((bx - tact / 2, tow - tact / 2, bx + tact / 2, tow + tact / 2), fill=(96, 102, 116), outline=(178, 184, 198), width=2)
    d.ellipse((bx - 3, tow - 3, bx + 3, tow + 3), fill=(152, 158, 172))
    text(bx, tow + tact / 2 + 9, tag, 10, DIM, anchor="ma")

# 长柄微动（油门/刹车，3 脚 SPST-NO，柄朝上）
for i, tag in enumerate(["油门", "刹车"]):
    mx = FX + (10 + i * 9) * S
    my0 = FY + 27 * S
    d.rounded_rectangle((mx - 3 * S, my0, mx + 3 * S, my0 + 6.5 * S), radius=4, fill=(28, 30, 36), outline=(150, 156, 170), width=2)
    lx = mx - 5 * S
    ly = my0 - 5 * S
    d.line([(mx, my0 + 5 * S), (lx, ly)], fill=(56, 58, 68), width=9)
    d.line([(mx, my0 + 5 * S), (lx, ly)], fill=(122, 126, 138), width=3)
    d.ellipse((lx - 5, ly - 5, lx + 5, ly + 5), fill=(190, 70, 52))
    text(mx - 3, my0 + 8 * S, tag, 11, DIM, anchor="ma")

# 转向拨杆（V2 选装，虚线示意）
tx = FX + 47 * S
ty = FY + 32 * S
d.ellipse((tx - 13, ty - 13, tx + 13, ty + 13), outline=(150, 156, 168), width=2)
d.line([(tx, ty), (tx, ty - 36)], fill=(150, 156, 168), width=4)
d.ellipse((tx - 9, ty - 48, tx + 9, ty - 30), outline=(200, 170, 60), width=2)
text(tx, ty + 26, "拨杆 V2", 10, GRY, anchor="ma")

# 拨轮编码器（侧置，14.5mm）
ex = FX + FW - 26
ey0, ey1 = FY + 26 * S, FY + 35 * S
d.rounded_rectangle((ex - 12, ey0, ex + 12, ey1), radius=8, fill=(64, 68, 80), outline=(172, 178, 192), width=2)
for i in range(7):
    yy = ey0 + 6 + i * (ey1 - ey0 - 12) // 6
    d.line([(ex - 8, yy), (ex + 8, yy)], fill=(122, 128, 142), width=2)
text(ex - 88, DY0 + 10, "拨轮编码器（V3）", 11, DIM, anchor="la")
d.line([(ex - 68, DY0 + 24), (ex - 2, ey0 + 8)], fill=(150, 156, 168), width=1)

'''
s = s[:i0] + deck_ops + s[i1:]

# notes 替换
n0 = s.index("notes = [")
n1 = s.index("yy += 22 if s_ else 6") + len("yy += 22 if s_ else 6")
new_notes = '''notes = [
    ("半开放甲板 + 无键帽", GRN),
    ("· 上壳只包屏幕 + 电池仓", TXT),
    ("· 按键区开放，PCB 当甲板", TXT),
    ("· 3 个 5.1mm 轻触直接露头", TXT),
    ("· 1.5mm 凸边，SMT 贴背面", TXT),
    ("", TXT),
    ("油门 / 刹车：长柄微动", AMB),
    ("· 3 脚 SPST-NO，柄朝上约 10mm", TXT),
    ("· 原视频同款，手指行程 2~3mm", TXT),
    ("· PB10 油门 / PB14 刹车", TXT),
    ("· 寿命 ≥10 万次（可换 D2FC）", DIM),
    ("", TXT),
    ("转向拨杆 V2 / 拨轮 V3", PUR),
    ("· MT-0-123 或 SIQ-02FVS3-360", TXT),
    ("· 共用 PCB 预留，V1 不贴", TXT),
    ("· 拨轮 24°/格，赛车 1 格=12°", DIM),
]
yy = FY + 2
for s_, c_ in notes:
    text(cx, yy, s_, 13 if s_ else 6, c_, bold=(c_ in (GRN, AMB, PUR)))
    yy += 22 if s_ else 6'''
s = s[:n0] + new_notes + s[n1:]

# 三版本表替换
c0 = s.index("cols = [")
c1 = s.index("for i, (title, c, lines) in enumerate(cols):")
new_cols = '''cols = [
    ("V1 · EDC 自动挡", GRN, ["3 无帽轻触：左转/右转/点火", "2 长柄微动：油门/刹车", "自动换挡 + 发动机声浪"]),
    ("V2 · EDC 手动挡", AMB, ["V1 + MT-0-123 转向拨杆", "左右转按键改由拨杆承担", "手动挡拨片或按键"]),
    ("V3 · 赛车游戏", PUR, ["V2 基础 + 拨轮编码器", "拨轮当方向盘（1 格 12°）", "MAX98357A 声浪 + 竞速 HUD"]),
]
'''
s = s[:c0] + new_cols + s[c1:]

# 关键件列表替换
items_l = '["上壳 1.5mm（只包屏幕 + 电池）", "PCB 55×35×1.6 双层（嘉立创 SMT）",\n           "3 × 5.1mm 轻触（无帽，直接露头）", "2 × 长柄微动（油门 / 刹车）"]'
items_r = '["后壳 1.5mm + Ø20 喇叭腔 / 孔阵", "电池 903040 1000mAh 9×30×40",\n           "USB-C 侧置 / 电源开关 / SWD pogo", "MT-0-123 拨杆 / SIQ 拨轮（按版本）"]'
i2 = s.index("items_l = ")
i3 = s.index("for i, s_ in enumerate(items_l):")
s = s[:i2] + "items_l = " + items_l + "\nitems_r = " + items_r + "\n" + s[i3:]
s = s.replace('text(FX, PL + 140, "注：v0.5 讨论稿（22mm 厚为 20mm 喇叭留腔）；V1 可回到 18mm + Ø15 喇叭。尺寸待卡尺实测。", 14, GRY)',
              'text(FX, PL + 140, "注：v0.6 讨论稿（无键帽 + 长柄微动；22mm 为 20mm 喇叭留腔）；尺寸待卡尺实测。", 14, GRY)')

open(p, "w", encoding="utf-8").write(s)
print("rewrote v0.6 deck ops")
