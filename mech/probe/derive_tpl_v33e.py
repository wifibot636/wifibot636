# -*- coding: utf-8 -*-
"""derive_tpl_v33e.py - make_template_v3_3e.py from the v3.3d template."""
import io
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = os.path.join(HERE, "make_template_v3_3d.py")
dst = os.path.join(HERE, "make_template_v3_3e.py")
s = io.open(src, encoding="utf-8").read()

pairs = [
    ('"c a r - e d c    V 3 . 3 d 左盘竖踏（SW1 待定 z · 仅评审）"',
     '"c a r - e d c    V 3 . 3 e 左盘竖踏（SW1 开口已切 · 最终评审）"'),
    ('"壳体沿用 v3.2-A（几何未改）；本页核对左盘 + 竖踏 + 新 SW1 包络 / 开口。", size=5.0, col=C_TXT)',
     '"壳体沿用 v3.2-A（仅左壁开关开口重切）；本页核对左盘 + 竖踏 + 开口 + 滑块帽。", size=5.0, col=C_TXT)'),
    ('"SW1 定 2a：K3-1203S-E1（H0.7 贴片）+ P-MOS AO3401A 走 1A；开口待定 6.0×3.5；盘缘净 1.8；两柄转 90°、心 y9.0、朝 +y；刹车 x30、油门 x50。",',
     '"SW1 定 2a：MSK12C02（H1.4 卧贴）+ P-MOS AO3401A 走 1A；开口 6.0×3.5 @ y12.2-18.2 / z17.8-21.3 已切；滑块帽 5×3×2.5 单出；盘缘净 2.92；两柄转 90°、心 y9.0、朝 +y；刹车 x30、油门 x50。",'),
    ('("9", "左壁 USB-C + 电源开关 2a（K3-1203S-E1 + P-MOS）：开口待定 6.0(y)x3.5(z) @ y≈14 / z≈18.35"),',
     '("9", "左壁 USB-C + 电源开关 MSK12C02：开口 6.0(y)x3.5(z) @ y12.2-18.2 / z17.8-21.3（已切）"),'),
    ('        "SW1\' 2a 本体 7.89×5.04×0.7 贴 PCB 面 z18-18.7（x 内伸待 hw）；盘缘净 1.8",\n'
     '        "开关开口 待定 6.0(y)x3.5(z) @ y≈14.0 / z≈18.35：本版只记录，STL 未切（等 hw 柄 z/方向/行程）",',
     '        "SW1\' MSK12C02 本体 8.07×5.58×1.4 @ x2.50-8.08 / y11.14-19.20，z18-19.4；盘缘净 2.92",\n'
     '        "左壁开口 6.0(y)x3.5(z) @ y12.2-18.2 / z17.8-21.3 已切；距 J1 开口 y 净 1.2；上留壁 0.7",\n'
     '        "滑块帽 5×3×2.5（圆角、出壁 1.0、帽顶 z21.9）：独立 STL 已出",'),
    ('        pg.text(kx, ky + 5.2 + i * 4.5, s, size=3.9, col=C_TXT)',
     '        pg.text(kx, ky + 5.2 + i * 4.2, s, size=3.8, col=C_TXT)'),
    # left-wall opening drawing in the top view
    ('    # v3.3d: switch opening extents on the left wall (13.0 along y, z pending)\n'
     '    _dash(pg, fx(1.5), fy(11.0), fx(1.5), fy(24.0), C_HOLE, 0.45)\n'
     '    _dash(pg, fx(0.0), fy(11.0), fx(1.5), fy(11.0), C_HOLE, 0.4)\n'
     '    _dash(pg, fx(0.0), fy(24.0), fx(1.5), fy(24.0), C_HOLE, 0.4)',
     '    # v3.3e: final left-wall opening (6.0 along y) + slider-cap outline\n'
     '    _dash(pg, fx(1.5), fy(12.2), fx(1.5), fy(18.2), C_HOLE, 0.5)\n'
     '    _dash(pg, fx(0.0), fy(12.2), fx(1.5), fy(12.2), C_HOLE, 0.45)\n'
     '    _dash(pg, fx(0.0), fy(18.2), fx(1.5), fy(18.2), C_HOLE, 0.45)\n'
     '    rect(pg, fx(-1.0), fy(17.7), fx(2.0), fy(12.7), C_GRN, 0.45, True)\n'
     '    pg.text(fx(2.6), fy(15.2), "滑块帽 5x3x2.5（单出 STL）", size=3.4, col=C_GRN)'),
]
for old, new in pairs:
    if old not in s:
        print("WARN missing:", old.splitlines()[0][:74])
        continue
    s = s.replace(old, new, 1)

# notes block
i0 = s.index('    notes = [')
i1 = s.index('    ]', i0) + len('    ]')
notes_new = '''    notes = [
        "1. 本页为 v3.3e 最终评审：SW1 = MSK12C02（H1.4 卧贴）+ AO3401A 走 1A；壳体仅重切左壁开关开口。",
        "2. 开口 6.0(y)×3.5(z) @ y12.2-18.2 / z17.8-21.3 已切；距 J1 开口 y 净 1.2，上方留壁 0.7。",
        "3. SW1 本体 bbox x2.50-8.08 / y11.14-19.20，z18-19.4；盘缘距本体净 2.92。",
        "4. 拨柄中心 (5.3,15.2)、沿 y 行程 ~2.0（实物核）；滑块帽 5×3×2.5 单出 STL，扣柄、出壁 1.0、帽顶 z21.9。",
        "5. 踏板本体心 y=9.0 使本体落在 PCB 上（y≥2.5），柄尖离屏框下沿 1.6。",
        "6. 长柄为打印件：柄长/支点/行程（2-3mm）需实物确认后再定最终板位。",
        "7. Q2 (6,28) / R20 (8.5,30) 正面 z18-19.1：均在屏模块投影（x≥10）之外，距屏框下沿 ≥1.4，不顶壳。",
        "8. 壳体（前/后壳）除左壁开口外与 v3.2-A 几何相同；两件 STL 水密复核通过。",
        "9. 滑块帽/开口等实物件确认后再定稿（本页仅评审，不打印壳体、不下单）。",
    ]'''
s = s[:i0] + notes_new + s[i1:]
io.open(dst, "w", encoding="utf-8", newline="\n").write(s)
print("written", dst)
