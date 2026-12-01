# -*- coding: utf-8 -*-
p = r"E:\6_harness\car-edc\f4-preview\product\render_system_overview.py"
s = open(p, encoding="utf-8").read()

s = s.replace('结构 v0.5 讨论版（60×40×22，半开放甲板 + 拨杆/拨轮预留）· 2026-11-30',
              '结构 v0.6 讨论版（60×40×22，无键帽 + 长柄微动 + 拨杆/拨轮预留）· 2026-11-30')

# 微动长柄缩短，保持在甲板内
s = s.replace('''    my0 = FY + 27 * S
    d.rounded_rectangle((mx - 3 * S, my0, mx + 3 * S, my0 + 6.5 * S), radius=4, fill=(28, 30, 36), outline=(150, 156, 170), width=2)
    lx = mx - 5 * S
    ly = my0 - 5 * S''',
'''    my0 = FY + 29 * S
    d.rounded_rectangle((mx - 3 * S, my0, mx + 3 * S, my0 + 6.0 * S), radius=4, fill=(28, 30, 36), outline=(150, 156, 170), width=2)
    lx = mx - 3.6 * S
    ly = my0 - 2.2 * S''')
s = s.replace('text(mx - 3, my0 + 8 * S, tag, 11, DIM, anchor="ma")',
              'text(mx - 2, my0 + 7.6 * S, tag, 11, DIM, anchor="ma")')

# 编码器标签改到轮下方
s = s.replace('''text(ex - 88, DY0 + 10, "拨轮编码器（V3）", 11, DIM, anchor="la")
d.line([(ex - 68, DY0 + 24), (ex - 2, ey0 + 8)], fill=(150, 156, 168), width=1)''',
'''text(ex - 42, ey1 + 10, "拨轮 V3", 10, GRY, anchor="la")''')

# notes 字号 12 并压缩长行
s = s.replace('("· 3 个 5.1mm 轻触直接露头", TXT)', '("· 3 个 5.1mm 轻触露头", TXT)')
s = s.replace('("· 3 脚 SPST-NO，柄朝上约 10mm", TXT)', '("· 3 脚 SPST-NO，柄朝上", TXT)')
s = s.replace('("· 原视频同款，手指行程 2~3mm", TXT)', '("· 原视频同款，行程 2~3mm", TXT)')
s = s.replace('("· 寿命 ≥10 万次（可换 D2FC）", DIM)', '("· 寿命 ≥10 万次，可换 D2FC", DIM)')
s = s.replace('("· MT-0-123 或 SIQ-02FVS3-360", TXT)', '("· MT-0-123 / SIQ 拨轮", TXT)')
s = s.replace('("· 拨轮 24°/格，赛车 1 格=12°", DIM)', '("· 赛车 1 格 = 12° 直映射", DIM)')
s = s.replace('    text(cx, yy, s_, 13 if s_ else 6, c_, bold=(c_ in (GRN, AMB, PUR)))',
              '    text(cx, yy, s_, 12 if s_ else 6, c_, bold=(c_ in (GRN, AMB, PUR)))')

open(p, "w", encoding="utf-8").write(s)
print("patched v06b")
