# -*- coding: utf-8 -*-
"""gen_layout03h.py = mech v3.3b placement (dial moved right to case 18.25,8.7; micro switches / tacts updated)."""
import io

SRC = r"E:\6_harness\car-edc\hw\_probe\gen_layout03g.py"
DST = r"E:\6_harness\car-edc\hw\_probe\gen_layout03h.py"
s = io.open(SRC, encoding="utf-8").read()


def rep(old, new, cnt=1):
    global s
    n = s.count(old)
    if n != cnt:
        raise SystemExit("COUNT %d != %d: %r" % (n, cnt, old[:90]))
    s = s.replace(old, new)


# 1) device notes
rep('    "SW9": "HX DM1-3P 1A 油门微动（v3.3 最右）：**case(46,9)=board(16,-11)，本体转 90°（6.1x13.1 占位）**；打印长柄沿 +y 到 case y14.9",',
    '    "SW9": "HX DM1-3P 1A 油门微动（v3.3b 最右）：**case(50,9)=board(20,-11)，本体转 90°（5.8x12.8 占位）**；打印长柄沿 +y 到 case y14.9（z25.3..31.3，外凸）",')
rep('    "SW10": "HX DM1-3P 1A 刹车微动（v3.3 内侧）：**case(26,9)=board(-4,-11)，本体转 90°**；与 SW9 中心距 20.0",',
    '    "SW10": "HX DM1-3P 1A 刹车微动（v3.3b 内侧）：**case(30,9)=board(0,-11)，本体转 90°**；与 SW9 中心距 20.0",')
rep('    "SW6": "TS-1187A 启动键（v3.3）：**case(36,12)=board(6,-8)**，Ø5.6 露头",',
    '    "SW6": "TS-1187A 启动键（v3.3b）：**case(36.5,12.5)=board(6.5,-7.5)**，Ø5.6 露头；与刹车本体间隙 1.05",')
rep('    "SW7": "TS-1187A 模式键（v3.3）：**case(53,5.5)=board(23,-14.5)**，距右壁内面 2.95",',
    '    "SW7": "TS-1187A 模式键（v3.3b）：**case(41.5,5.5)=board(11.5,-14.5)**；与油门本体间隙 3.05",')
rep('    "SW8": "SIQ-02FVS3-360 编码器（v3.3 拨轮镜像左侧、正面装）：盘朝上、轴 z、盘 Ø14.5×2.0、盘 z20..22、本体 z18..20；**rot90**（封装原点 board(-18.54,-11.3)=case(11.46,8.7)；盘心=原点+rot90(BODY_OFF(0,2.46))=board(-21.0,-11.3)=case(9.0,8.7)）；信号焊盘 A/S/C/B 落 case x16.72 / y4.70..12.70（板内、盘缘外、SW10 本体 x22.95 之外）",',
    '    "SW8": "SIQ-02FVS3-360 编码器（v3.3b 拨轮左侧、正面装）：盘朝上、轴 z、盘 Ø14.5×2.0、盘 z20..22、本体 z18..20；**rot90**（封装原点 board(-9.29,-11.3)=case(20.71,8.7)；盘心=原点+rot90(BODY_OFF(0,2.46))=board(-11.75,-11.3)=case(18.25,8.7)）；信号焊盘 A/S/C/B 落 case x25.97 / y4.70..12.70（板内、盘缘外、SW10 本体 x27.1 之外 1.1）",')

# 2) RGB back to deck area right of dial (case 33.8 / y 4.5,6.3,8.1)
rep('    "D3": ("KT-0603R", -10.0, -9.5, "F", 0, "RGB-R 正面；v0.3g 移出拨盘 keepout（距盘心 11.2mm>7.55），仍甲板开口内可见"),',
    '    "D3": ("KT-0603R", 3.8, -15.5, "F", 0, "RGB-R 正面；v0.3h 位于 SW10/SW9 之间空档 case(33.8,4.5)，距盘心 15.6mm>7.55"),')
rep('    "D4": ("KT-0805G", -10.0, -12.0, "F", 0, "RGB-G 正面；v0.3g 同 D3"),',
    '    "D4": ("KT-0805G", 3.8, -13.7, "F", 0, "RGB-G 正面；v0.3h 同 D3（case y6.3）"),')
rep('    "D5": ("KT-0603B", -10.0, -14.5, "F", 0, "RGB-B 正面；v0.3g 同 D3"),',
    '    "D5": ("KT-0603B", 3.8, -11.9, "F", 0, "RGB-B 正面；v0.3h 同 D3（case y8.1）"),')

# 3) locked devices
rep('    "SW8": ("SIQ-02FVS3", -18.54, -11.30, "F", 90, SW_NOTES["SW8"]),',
    '    "SW8": ("SIQ-02FVS3", -9.29, -11.30, "F", 90, SW_NOTES["SW8"]),')
rep('    "SW9": ("HX DM1-3P 1A", 16.0, -11.0, "F", 90, SW_NOTES["SW9"]),',
    '    "SW9": ("HX DM1-3P 1A", 20.0, -11.0, "F", 90, SW_NOTES["SW9"]),')
rep('    "SW10": ("HX DM1-3P 1A", -4.0, -11.0, "F", 90, SW_NOTES["SW10"]),',
    '    "SW10": ("HX DM1-3P 1A", 0.0, -11.0, "F", 90, SW_NOTES["SW10"]),')
rep('    "SW6": ("TS-1187A-B-I-B", 6.0, -8.0, "F", 0,',
    '    "SW6": ("TS-1187A-B-I-B", 6.5, -7.5, "F", 0,')
rep('    "SW7": ("TS-1187A-B-I-B", 23.0, -14.5, "F", 0,',
    '    "SW7": ("TS-1187A-B-I-B", 11.5, -14.5, "F", 0,')

# 4) mech reference rows
rep('    "SW8 dial center (v3.3)": (-21.00, -11.30),\n    "Micro switch SW9 throttle": (16.00, -11.00), "Micro switch SW10 brake": (-4.00, -11.00),\n    "Tact SW6 start": (6.00, -8.00), "Tact SW7 mode": (23.00, -14.50),',
    '    "SW8 dial center (v3.3b)": (-11.75, -11.30),\n    "Micro switch SW9 throttle": (20.00, -11.00), "Micro switch SW10 brake": (0.00, -11.00),\n    "Tact SW6 start": (6.50, -7.50), "Tact SW7 mode": (11.50, -14.50),')
rep('("SW8", "SW8 dial center (v3.3)"),', '("SW8", "SW8 dial center (v3.3b)"),')

# 5) structural rows (replace v0.3g versions)
rep('        ("--", "STRUCT: BOARD outline PLAIN", 0, 0, "-", "v0.3g: board 55x35 R2, **no wheel notch** (encoder flat dial on FRONT at LEFT, axis z; dial rim overhangs board left edge)"),',
    '        ("--", "STRUCT: BOARD outline PLAIN", 0, 0, "-", "v0.3h: board 55x35 R2, **no wheel notch** (encoder flat dial on FRONT, left-of-centre at case x18.25; dial does NOT overhang board edge)"),')
rep('        ("--", "DIAL CENTER (front, v3.3 LEFT)", -21.00, -11.30, "F", "v3.3：盘心 board(-21.0,-11.3)=case(9.0,8.7)；盘 Ø14.5 → 盘缘 case x1.75..16.25 / y1.45..15.95（r=7.25）；盘 z20..22、本体 z18..20；盘距左壁内面 1.5 留 0.25、距屏框 y16.5 留 0.55（mech 实测）"),',
    '        ("--", "DIAL CENTER (front, v3.3b)", -11.75, -11.30, "F", "v3.3b：盘心 board(-11.75,-11.3)=case(18.25,8.7)；盘 Ø14.5 → 盘缘 case x11.0..25.5 / y1.45..15.95（r=7.25）；盘 z20..22、本体 z18..20；盘缘距左壁 J1(x<=8.5) 2.5、距 SW1(x<=10.5) 0.5；距屏框 y16.5 留 0.55"),')
rep('        ("--", "SW8 anchor (front, rot90)", -18.54, -11.30, "F", "封装原点 board(-18.54,-11.3)=case(11.46,8.7)；盘心=原点+rot90(BODY_OFF(0,2.46))=board(-21.0,-11.3)；**rot90 使信号焊盘朝 +x 落板内**：A/S/C/B 在 board x -13.28、y -15.30/-12.77/-9.83/-7.30（case x16.72、y4.70..12.70），距盘心 7.72mm>7.25 且在盘缘外；机械脚 1..6 均落 board x -23.80..-15.58 / y -16.70..-5.90（板内）"),',
    '        ("--", "SW8 anchor (front, rot90)", -9.29, -11.30, "F", "封装原点 board(-9.29,-11.3)=case(20.71,8.7)；盘心=原点+rot90(BODY_OFF(0,2.46))=board(-11.75,-11.3)；**rot90 使信号焊盘朝 +x 落板内**：A/S/C/B 在 board x -4.03、y -15.30/-12.77/-9.83/-7.30（case x25.97、y4.70..12.70），距盘心 7.72mm>7.55 keepout 且在盘缘外；机械脚 1..6 落 board x -14.55..-6.19 / y -16.70..-5.90（case x15.45..23.81 / y3.30..14.10，全在板内）"),')
rep('        ("--", "SW8 DIAL keepout (front)", -21.00, -11.30, "F", "正面盘投影 Ø14.5 + keepout r7.55（mech v3.3）：盘心 case(9.0,8.7) → 覆盖 case x1.45..16.55 / y1.15..16.25；该区内正面禁放器件（RGB 已移到 case(20,5.5/8/10.5)）"),',
    '        ("--", "SW8 DIAL keepout (front)", -11.75, -11.30, "F", "正面盘投影 Ø14.5 + keepout r7.55（mech v3.3b）：盘心 case(18.25,8.7) → 覆盖 case x10.70..25.80 / y1.15..16.25；该区内正面禁放器件（RGB 已移到 case(33.8,4.5/6.3/8.1)）"),')
rep('        ("--", "DIAL RIM (front, v3.3 LEFT)", -28.25, -11.30, "F", "盘缘 board x -28.25..-13.75 / case x1.75..16.25、case y1.45..15.95（r7.25）；距左壁内面 1.5 留 **0.25mm** ✓、距屏框 y16.5 留 0.55 ✓；下沿 y1.45 在底条 y0..2.5 平面投影内 → mech 已确认不需月牙（盘 z20..22 悬于凸边 z18..19.5 上方 0.5mm）"),',
    '        ("--", "DIAL RIM (front, v3.3b)", -19.00, -11.30, "F", "盘缘 board x -19.00..-4.50 / case x11.0..25.5、case y1.45..15.95（r7.25）；距 J1 内包络(x<=8.5) **2.5mm**、距 SW1 内包络(x<=10.5) **0.5mm**、距刹车本体(x>=27.1) 1.6mm、距屏框 y16.5 0.55；下沿 y1.45 在底条 y0..2.5 投影内但无需月牙（盘 z20..22 高于凸边 z18..19.5）"),')
rep('        ("--", "DIAL vs LEFT-WALL parts (z check)", -21.00, -11.30, "F", "**待 mech 确认**：J1 USB-C（case(2.5,6.5)，本体向板内 ~8.3）与 SW1 电源开关（case(2.5,14)，本体 8.8x3.8）在盘投影 case x1.75..16.25/y1.45..15.95 内；若两者顶面 z<=19.5（左壁开口 z16..19.5）则盘底 z20 留 0.5 可过；若为正面装（顶面 z~21+）则与编码器本体 z18..20 冲突 -> 需改背面装/移右壁/改壳"),',
    '        ("--", "DIAL vs LEFT-WALL parts (RESOLVED)", -11.75, -11.30, "F", "mech v3.3b 已把盘右移消解冲突：J1 体内包络 x<=8.5（z18..21.5）、SW1 内包络 x<=10.5（z18..23）；编码器本体内包络 x>=12.7（本表 rot90 真本体 x13.25）→ 与 SW1 间隙 2.75；盘缘 x11.0 → 离 SW1 0.5、离 J1 2.5；平面/高度均不冲突"),')
rep('        ("--", "SW8 BODY bbox (rot90, true body)", -21.00, -11.30, "F", "真本体 11.1x10 转 90 度 -> 10(x)x11.1(y)：case x4.0..14.0 / y3.15..14.25（z18..20）；全部在板内、屏框 y16.5 之下；mech 若按未转 bbox(11.1x10) 排版请按此更新"),',
    '        ("--", "SW8 BODY bbox (rot90, true body)", -11.75, -11.30, "F", "真本体 11.1x10 转 90 度 -> 10(x)x11.1(y)：case x13.25..23.25 / y3.15..14.25（z18..20）；mech 给的未转 bbox x12.7..23.8/y3.7..13.7 略宽，按此 rot90 值为准（仍全部避开 SW1 x<=10.5）"),')
rep('        ("--", "J5 pogo window (mech v3.1)", -24.80, 0.00, "B", "pogo board x -27.6..-22.0 / y -6.6..+6.6；后盖探针窗口 case x2.4..8、case y13.4..26.6（5×Ø1.8 + 1mm 凹台）"),',
    '        ("--", "J5 pogo window (mech v3.1)", -24.80, 0.00, "B", "pogo board x -27.6..-22.0 / y -6.6..+6.6；后盖探针窗口 case x2.4..8、case y13.4..26.6（5×Ø1.8 + 1mm 凹台）"),\n'
    '        ("--", "LEVER z 25.3..31.3 (SW9/SW10)", 0.00, 0.00, "-", "mech v3.3b 确认微动打印长柄 z25.3..31.3 为外凸（甲板开放、柄伸出前壳 z22 之上 9.3mm）；PCB 不受影响；结构需保证柄可按下行程"),')

# 6) preview fixtures
rep('    crect(26 - 3.2, 9 - 2.9, 26 + 3.2, 9 + 2.9, (120, 120, 120), 1, label="SW10 hole")\n    crect(46 - 3.2, 9 - 2.9, 46 + 3.2, 9 + 2.9, (120, 120, 120), 1, label="SW9 hole")\n    for hx, hy in ((36, 12), (53, 5.5)):',
    '    crect(30 - 3.2, 9 - 2.9, 30 + 3.2, 9 + 2.9, (120, 120, 120), 1, label="SW10 hole")\n    crect(50 - 3.2, 9 - 2.9, 50 + 3.2, 9 + 2.9, (120, 120, 120), 1, label="SW9 hole")\n    for hx, hy in ((36.5, 12.5), (41.5, 5.5)):')
rep('    px, py = P(9.0, 8.7)', '    px, py = P(18.25, 8.7)')
rep('"V3 PCB layout v0.3g (mech v3.3)  CASE 60x40 / BOARD 55x35 R2 (plain) - SW8 FRONT dial case(9.0,8.7) LEFT, SW10 case(26,9), SW9 case(46,9), battery center 28"',
    '"V3 PCB layout v0.3h (mech v3.3b)  CASE 60x40 / BOARD 55x35 R2 (plain) - SW8 FRONT dial case(18.25,8.7), SW10 case(30,9), SW9 case(50,9), battery center 28"')

# 7) risk section
i = s.index('    lines.append("- **v3.3 置位（mech m02037')
j = s.index('    open(mdp, "w", encoding="utf-8").write("".join(lines))')
new_risk = '''    lines.append("- **v3.3b 置位（mech `v3_3b_case_coords_for_hw.csv`）**：盘心右移到 case(18.25,8.7)，消解了 v3.3 中拨盘/编码器与左壁 J1(x<=8.5)、SW1(x<=10.5) 的冲突（壳几何不变）；SW10/W9 移到 case(30,9)/(50,9)，SW6/SW7 移到 case(36.5,12.5)/(41.5,5.5)；电池 28 不变。\\n")
    lines.append("- 平面间距（mech）：编码器本体内包络 x12.7（本表 rot90 真本体 13.25）vs SW1 x<=10.5 → **2.75mm** ✓；盘缘 x11.0 → 距 SW1 0.5、距 J1 2.5 ✓；盘缘距刹车本体 1.6 ✓；点火距刹车本体 1.05 / 柄扫掠 1.45；模式距油门本体 3.05。\\n")
    lines.append("- SW8 焊盘（rot90）：锚点 board(-9.29,-11.3)=case(20.71,8.7)；A/S/C/B 在 **board x -4.03、y -15.30/-12.77/-9.83/-7.30（case x25.97 / y4.70..12.70）**，距盘心 7.72>7.55 keepout、盘缘外，且距 SW10 本体 x27.1 **1.1mm** ✓；机械脚 1..6 落 case x15.45..23.81 / y3.30..14.10，全在板内。\\n")
    lines.append("- **rot90 仍是唯一可行方向**：rot0 焊盘 case y0.98 出板；rot180 焊盘 case y16.42 顶屏框/屏模块；rot270 焊盘进左壁。\\n")
    lines.append("- 微动长柄 z25.3..31.3：mech v3.3b 明确为**外凸**（甲板开放，柄伸出前壳 z22 之上 9.3mm，超出部分由打印柄实现）→ PCB 不受影响，结构保证按下行程。\\n")
    lines.append("- mech 要求编码器 bbox 按其未转值 x12.7..23.8/y3.7..13.7 预留；本表按 rot90 真本体 10x11.1 → case x13.25..23.25 / y3.15..14.25（更保守，仍全避开 SW1）。\\n")
    lines.append("- RGB D3/D4/D5 放 case(33.8,4.5/6.3/8.1)（SW10 与 SW9 之间空档）：距盘心 15.6>keepout、距 SW10 本体 0.9、与 SW6 bbox(y>=9.95) 不重叠，甲板开口内可见。\\n")
    lines.append("- SW8 6 个机械脚当前悬空（原理图只接 A/S/C/B）；如需屏蔽并入 GND 待评估。\\n")
    lines.append("- 固件：SIQ-02FVS3 = 15 detent/圈 = 24°/格；8°/格 = 每 detent 拆 3 步（24/3）。\\n")
'''
s = s[:i] + new_risk + s[j:]

# 8) version bump
s = s.replace("v0.3g", "v0.3h")

io.open(DST, "w", encoding="utf-8", newline="\n").write(s)
print("written", DST, len(s))
