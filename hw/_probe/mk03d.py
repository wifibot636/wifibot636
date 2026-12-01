# -*- coding: utf-8 -*-
"""生成 gen_layout03d.py（v0.3d：SW8 正面装、SW10 移到 case(34,6)、电池回 28）"""
import re

src = open("gen_layout03c.py", encoding="utf-8").read()
s = src

s = s.replace("v0.3c-final", "v0.3d").replace("v0.3c", "v0.3d")

# 1) 电池回中心 28
assert "BAT = (-3.0, 0.0, 40.0, 30.0)" in s
s = s.replace("BAT = (-3.0, 0.0, 40.0, 30.0)", "BAT = (-2.0, 0.0, 40.0, 30.0)")

# 2) 电池结构行
old = [l for l in s.split("\n") if l.lstrip().startswith('("--", "BATTERY 903040 projection"')]
assert len(old) == 1
s = s.replace(old[0],
    '        ("--", "BATTERY 903040 projection", -2.00, 0.00, "B", "v0.3d\uff1a\u7535\u6c60\u4e2d\u5fc3\u56de **case 28**\uff08board x \u22122\uff09\u2192 case x8..48 / board \u221222..+18\uff0cy \u221215..+15 / case y5..35\uff0cz6.6-16.1\uff1b\u6b63\u9762\u88c5 SW8 \u4e0d\u78b0\u7535\u6c60\uff08\u76d8 z20..22 \u5728\u677f\u4e0a\u65b9\uff09"),')

# 3) DIAL 行 -> 正面装
old = [l for l in s.split("\n") if l.lstrip().startswith('("--", "DIAL CENTER (z axis)"')]
assert len(old) == 1
s = s.replace(old[0],
    '        ("--", "DIAL CENTER (front, plan A)", 21.45, -11.75, "F", "\u7528\u6237\u65b9\u6848A\uff1aSW8 \u88c5\u6b63\u9762\u3001\u76d8\u671d\u4e0a\uff1b\u76d8\u5fc3 board(21.45,-11.75)=case(51.45,8.25)\uff0c\u76d8 \u00d814.5 \u2192 case x44.70..59.20 / y1.00..15.50\uff1b\u76d8\u9876 z\u224822.0\uff08\u672c\u4f53 z18..20\u3001\u76d8 z20..22\uff09"),')

# 4) DIAL RIM 行
old = [l for l in s.split("\n") if l.lstrip().startswith('("--", "DIAL RIM x_min (ref)"')]
assert len(old) == 1
s = s.replace(old[0],
    '        ("--", "DIAL RIM (front, plan A)", 14.20, -11.75, "F", "\u76d8\u7f18 board x 14.20..28.70 / case x44.70..59.20\uff1b**\u5f85 mech \u786e\u8ba4**\uff1ax\u7f18 case 59.20 > \u4fa7\u58c1\u5185\u9762 58.5\uff080.70mm \u4fb5\u5165\uff09\u3001y\u7f18 case 1.00 \u8fdb\u5165\u5e95\u6761 0..2.5 \u533a"),')

# 5) 编码器 keepout 行（背面）-> 正面盘体让位
old = [l for l in s.split("\n") if l.lstrip().startswith('("--", "ENCODER KEEPOUT back"')]
assert len(old) == 1
s = s.replace(old[0],
    '        ("--", "SW8 DIAL keepout (front)", 21.45, -11.75, "F", "\u6b63\u9762\u76d8\u6295\u5f71 \u00d814.5\uff08\u76d8\u4e0b\u65b9\u5355\u72ec\u5360\u7528\uff09\uff1b\u6b63\u9762\u8be5\u533a\u57df\u4e0d\u80fd\u518d\u653e\u5668\u4ef6\uff0c\u5df2\u79fb\u8d70 SW10 \u5230 case(34,6)"),')

# 6) SW_NOTES
old_sw8 = [l for l in s.split("\n") if l.strip().startswith('"SW8": "SIQ-02FVS3')]
assert len(old_sw8) == 1
s = s.replace(old_sw8[0],
    '    "SW8": "SIQ-02FVS3-360 \u7f16\u7801\u5668\uff0c**\u6b63\u9762\u88c5\uff08\u65b9\u6848A\uff09**\uff1a\u76d8\u671d\u4e0a\u3001\u8f74 z\u3001\u76d8 \u00d814.5\u00d72.0\u3001\u603b\u9ad8 4.0mm\uff08\u76d8\u9876 z\u224822\uff09\uff1brot180\uff08\u5c01\u88c5\u539f\u70b9 board(21.45,-9.29)=case(51.45,10.71)\uff09\u4f7f A/S/C/B \u710a\u76d8\u843d\u5728\u677f\u5185\u3001\u76d8\u5916",')
old_sw10 = [l for l in s.split("\n") if l.strip().startswith('"SW10": "HX DM1-3P')]
assert len(old_sw10) == 1
s = s.replace(old_sw10[0],
    '    "SW10": "HX DM1-3P 1A \u5239\u8f66\u5fae\u52a8\uff08\u65b9\u6848A \u8ba9\u4f4d\uff09\uff1a\u4ece case(46,7) \u79fb\u5230 **case(34,6)=board(4,-14)**",')

# 7) 器件坐标
assert '"SW8": ("SIQ-02FVS3", 24.0, -10.0, "B", 0,' in s
s = s.replace('"SW8": ("SIQ-02FVS3", 24.0, -10.0, "B", 0,',
              '"SW8": ("SIQ-02FVS3", 21.45, -9.29, "F", 180,')
assert '"SW10": ("HX DM1-3P 1A", 16.0, -13.0, "F", 0,' in s
s = s.replace('"SW10": ("HX DM1-3P 1A", 16.0, -13.0, "F", 0,',
              '"SW10": ("HX DM1-3P 1A", 4.0, -14.0, "F", 0,')

# 8) SIZE: SIQ 用盘径 14.5 便于预览
s = s.replace('"SIQ-02FVS3": (14.75, 14.70),', '"SIQ-02FVS3": (14.5, 14.5),')

# 9) part_rect 支持 rot180 偏移翻转
old_pr = """    if rot in (90, 270):
        w, h = h, w
        ox, oy = oy, -ox"""
new_pr = """    if rot in (90, 270):
        w, h = h, w
        ox, oy = oy, -ox
    elif rot == 180:
        ox, oy = -ox, -oy"""
assert old_pr in s
s = s.replace(old_pr, new_pr)

# 10) MECH_ROWS + checks
s = s.replace('"Micro switch SW10 brake": (16.00, -13.00),',
              '"Micro switch SW10 brake": (4.00, -14.00), "SW8 dial center (planA)": (21.45, -11.75),')
s = s.replace('("SW8", "Encoder body"),', '("SW8", "SW8 dial center (planA)"),')

# 11) 预览中的盘/壁示意
s = s.replace('    px, py = P(60, 10)\n    dr.ellipse([px - 7.25 * S, py - 7.25 * S, px + 7.25 * S, py + 7.25 * S], outline=(200, 170, 220), width=1)\n    crect(58.5, 2.5, 60.0, 17.5, (200, 170, 220), 1, label="wheel slot")',
              '    px, py = P(51.45, 8.25)\n    dr.ellipse([px - 7.25 * S, py - 7.25 * S, px + 7.25 * S, py + 7.25 * S], outline=(200, 140, 0), width=2)\n    dr.text((px - 26, py - 4), "dial D14.5 (front)", fill=(200, 140, 0))\n    crect(58.5, 1.5, 60.0, 20.0, (200, 170, 220), 1, label="right wall")')
s = s.replace('    crect(46 - 3.2, 7 - 2.9, 46 + 3.2, 7 + 2.9, (120, 120, 120), 1, label="SW10 hole")',
              '    crect(34 - 3.2, 6 - 2.9, 34 + 3.2, 6 + 2.9, (120, 120, 120), 1, label="SW10 hole (moved)")')

# 12) 图注
s = s.replace('"V3 PCB layout v0.3d  CASE 60x40 / BOARD 55x35 R2 (plain, no notch) - flat-dial encoder, battery case x7..47"',
              '"V3 PCB layout v0.3d  CASE 60x40 / BOARD 55x35 R2 (plain) - SW8 FRONT flat dial case(51.45,8.25), SW10 moved to case(34,6)"')

# 13) coord-check 风险段整体替换
start = s.index('    lines.append("\\n## \u9700\u786e\u8ba4/\u98ce\u9669\\n")')
end = s.index('    open(mdp, "w", encoding="utf-8")')
risk = '''    lines.append("\\n## 需确认/风险\\n")
    lines.append("- **v0.3d（用户方案 A）**：SW8 改正面（side F、rot180、盘心 case(51.45,8.25)）；电池回中心 28（case x8..48）；SW10 从 case(46,7) 移到 case(34,6)；右壁槽/63mm 加宽/缺口板框全作废；板框普通 55x35 R2。\\n")
    lines.append("- SW8 焊盘：盘心 board(21.45,-11.75)、盘 r7.25；rot180 后信号焊盘 A/S/C/B 位于 board x 17.45/19.98/22.92/25.45、y −4.03，距盘心 7.86~8.70mm（>7.25，**盘外 0.47mm 以上，可焊不被挡**）；机械脚 1/2/3/4/5/6 全部在盘投影内（正常贴装，返修需拆盘）。\\n")
    lines.append("- SW10 让位检查（无重叠/最小间隙）：SW9 case(14,7) 本体 x 7.45..20.55 与 SW10 x 30.45..43.55 → 间隙 9.9mm ✓；SW6 case(24,12.5) 本体 x 21.32..26.68、y 9.6..15.4 与 SW10 y 3.05..8.95 → 无重叠 ✓；SW7 case(36,12.5) 本体 x 33.32..38.68、y 9.6..15.4 与 SW10 本体 y 3.05..8.95 → **0.65mm 间隙 ✓**（机械扫描另由 mech 确认）；SW10 本体下沿 case y 3.05 距板边 2.5 → 0.55mm ✓；盘体（盘心 case 51.45,8.25、r7.25）距 SW10 本体右缘 case 43.55 → 间隙 0.65mm ✓。\\n")
    lines.append("- **待 mech v3.2-A 顶视图确认**：①盘缘 case x 59.20 > 侧壁内面 58.5（0.70mm 侵入右壁，z20..22 段）→ 需壁让位或把盘心 x 收到 ≤51.25；②盘缘 case y 1.00 进入底条 case y0..2.5 区（底条前壳 z20.5..22 与盘 z20..22 会相撞 1.5mm）→ 需确认底条在此处是否避让/开槽；③键帽顶面标高（要「和开关同一平面」）。\\n")
    lines.append("- 硬件/固件：SIQ-02FVS3 机械定位是 **15 detent/圈 = 24°/格**，没有 8°/格 档位；8°/格 = 固件把每个 detent 拆 3 步（24/3=8），出固件时按此处理。\\n")
    lines.append("- SW8 6 个机械脚当前悬空（原理图只接 A/S/C/B）；如需屏蔽并入 GND 待评估。\\n")
'''
s = s[:start] + risk + s[end:]

# 14) 头部 docstring
s = s.replace('"""v0.3d 置位草案生成器', '"""v0.3d 置位草案生成器（用户方案A：SW8 正面装 case(51.45,8.25)、SW10 移到 case(34,6)、电池中心 28）')

open("gen_layout03d.py", "w", encoding="utf-8", newline="\n").write(s)
print("gen_layout03d.py written", len(s))
